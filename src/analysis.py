"""Run the SQL, add the early-warning checks in pandas, draw charts, write reports/report.md.
Every number in the report is computed here.

    python src/analysis.py
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DB, SQL, REPORTS = ROOT / "data" / "cx.db", ROOT / "sql", ROOT / "reports"
CHARTS = REPORTS / "charts"

BLUE, ORANGE, GREY = "#257de0", "#f47230", "#9c9c9c"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRID, "axes.labelcolor": TEXT2, "xtick.color": TEXT2,
    "ytick.color": TEXT2, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.grid.axis": "y", "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.titlesize": 12, "axes.titleweight": "bold", "axes.titlelocation": "left",
    "savefig.dpi": 200, "savefig.bbox": "tight",
})

OWNER = {  # who has to fix it
    "Late delivery": "Delivery", "Says not received, but marked delivered": "Delivery",
    "Missing item": "Seller / warehouse", "Wrong item / not as described": "Seller / warehouse",
    "Damaged": "Seller / warehouse", "Cancelled / never shipped": "Seller / warehouse",
    "Product quality": "Product", "Other": "Product", "No comment": "Product",
}
COLOR = {"Delivery": BLUE, "Seller / warehouse": ORANGE, "Product": GREY}


def q(con, name):
    return pd.read_sql((SQL / f"{name}.sql").read_text(), con)


def main() -> None:
    CHARTS.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB)
    f = {}
    o = pd.read_csv(ROOT / "data" / "clean" / "orders.csv",
                    parse_dates=["order_purchase_timestamp", "order_delivered_carrier_date",
                                 "order_estimated_delivery_date", "order_delivered_customer_date"])
    d = o[o.delivered_ok]
    f["orders"] = len(o)
    f["complaints"] = int(o.complaint.sum())
    f["per100"] = o.complaint.mean() * 100
    f["late_pct"] = d.late.mean() * 100

    # ---------- 1. timing vs rating
    t = q(con, "02_timing_vs_rating")
    t["label"] = t.timing.str[3:]
    f["c_early"] = t.complaint_pct.iloc[0]
    f["c_onday"] = t.complaint_pct.iloc[2]
    f["c_late13"] = t.complaint_pct.iloc[3]
    f["c_late8"] = t.complaint_pct.iloc[5]

    fig, ax = plt.subplots(figsize=(8, 3.6))
    cols = [GREY] * 3 + [BLUE] * 3
    ax.bar(range(len(t)), t.complaint_pct, color=cols, width=0.65)
    for i, v in enumerate(t.complaint_pct):
        ax.text(i, v + 1.2, f"{v:.0f}%", ha="center", fontsize=9, color=TEXT)
    ax.set_xticks(range(len(t)), t.label)
    ax.axvline(2.5, color=TEXT2, lw=0.8, ls=":")
    ax.text(2.6, 88, "promised date", fontsize=8.5, color=TEXT2)
    ax.set_ylim(0, 95)
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.set_ylabel("Orders with a 1-2 star review")
    ax.set_title(f"Complaints jump from {f['c_onday']:.0f}% to {f['c_late13']:.0f}% within 3 days "
                 f"of missing the promised date")
    fig.savefig(CHARTS / "1_complaints_by_delivery_timing.png")
    plt.close(fig)

    # ---------- 2. drivers
    dr = q(con, "03_drivers")
    dr["owner"] = dr.driver.map(OWNER)
    dr = dr.sort_values("complaints")
    share = dr.groupby("owner").complaints.sum() / dr.complaints.sum()
    f["share_delivery"], f["share_seller"] = share["Delivery"], share["Seller / warehouse"]
    get = dr.set_index("driver")
    f["late_complaints"] = int(get.loc["Late delivery", "complaints"])
    f["not_recv"] = int(get.loc["Says not received, but marked delivered", "complaints"])
    f["pick_pack"] = int(get.loc[["Missing item", "Wrong item / not as described", "Damaged"], "complaints"].sum())

    fig, ax = plt.subplots(figsize=(8, 3.9))
    ax.barh(range(len(dr)), dr.per_100_orders, color=dr.owner.map(COLOR), height=0.65)
    for i, (v, n) in enumerate(zip(dr.per_100_orders, dr.complaints)):
        ax.text(v + 0.06, i, f"{v:.1f}  ({n:,})", va="center", fontsize=8.5, color=TEXT)
    ax.set_yticks(range(len(dr)), dr.driver)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True, color=GRID)
    ax.set_xlabel("Complaints per 100 orders")
    ax.set_xlim(0, dr.per_100_orders.max() * 1.25)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=c, label=f"Fix owner: {k}") for k, c in COLOR.items()],
              frameon=False, loc="lower right", fontsize=8.5)
    ax.set_title(f"Delivery problems cause {f['share_delivery']:.0%} of complaints; "
                 f"seller-side errors {f['share_seller']:.0%}")
    fig.savefig(CHARTS / "2_complaint_drivers.png")
    plt.close(fig)

    # ---------- 3. monthly late %
    m = q(con, "01_monthly_cx")
    nov = m[m.month == "2017-11"].iloc[0]
    f["nov_late"], f["nov_c"] = nov.late_pct, nov.complaints_per_100
    f["typ_late"] = m[m.month.between("2017-05", "2017-10")].late_pct.median()
    f["mar18"] = m[m.month == "2018-03"].late_pct.iloc[0]
    f["mar18_c"] = m[m.month == "2018-03"].complaints_per_100.iloc[0]
    f["m_corr"] = m.late_pct.corr(m.complaints_per_100)

    fig, ax = plt.subplots(figsize=(8, 3.6))
    x = range(len(m))
    ax.plot(x, m.late_pct, color=BLUE, lw=2)
    i = int(m.index[m.month == "2017-11"][0])
    ax.plot([i], [nov.late_pct], "o", color=BLUE, ms=5)
    ax.annotate(f"Nov 2017 (Black Friday): {nov.late_pct:.0f}% late", (i, nov.late_pct),
                xytext=(-190, 2), textcoords="offset points", fontsize=9, color=TEXT)
    j = int(m.index[m.month == "2018-03"][0])
    ax.plot([j], [f["mar18"]], "o", color=BLUE, ms=5)
    ax.annotate(f"Mar 2018: {f['mar18']:.0f}% late", (j, f["mar18"]), xytext=(8, 0),
                textcoords="offset points", fontsize=9, color=TEXT, va="center")
    ax.set_xticks(list(x)[::2], [pd.Period(p).strftime("%b %y") for p in m.month[::2]])
    ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
    ax.set_ylim(0, m.late_pct.max() * 1.25)
    ax.set_ylabel("Delivered after promised date")
    ax.set_title(f"Normally about {f['typ_late']:.0f}% of orders arrive late; twice it went past 12%")
    fig.savefig(CHARTS / "3_late_deliveries_by_month.png")
    plt.close(fig)

    # ---------- 4. where late orders go wrong
    rc = q(con, "04_late_root_cause").set_index("cause").late_orders
    f["late_transit_share"] = rc["handed over on time, late in transit"] / rc.sum()
    dd = d[d.dates_ok]
    hl = dd.dispatch_late.astype(bool)
    f["late_if_handover_late"] = dd[hl].late.mean() * 100
    f["late_if_handover_ok"] = dd[~hl].late.mean() * 100

    st = q(con, "05_state_scorecard")
    sel = q(con, "06_seller_scorecard")
    os_ = pd.read_sql("""select s.seller_id, o.order_delivered_carrier_date > s.shipping_limit_date as hl
                         from order_sellers s join orders o on o.order_id = s.order_id
                         where o.delivered_ok = 1 and o.dates_ok = 1""", con)
    g = os_.groupby("seller_id").hl.sum().sort_values(ascending=False)
    f["sellers"] = len(g)
    f["top50_share"] = g.head(50).sum() / g.sum()

    # ---------- 5. early warning checks
    flag1 = dd.dispatch_late.astype(bool)
    f["w1_flag"], f["w1_prec"] = flag1.mean() * 100, dd[flag1].late.mean() * 100
    f["w1_recall"] = dd[flag1].late.sum() / dd.late.sum() * 100
    f["base_late"] = dd.late.mean() * 100
    flag2 = d.order_delivered_customer_date.dt.normalize() > d.order_estimated_delivery_date - pd.Timedelta(days=2)
    f["w2_flag"], f["w2_prec"] = flag2.mean() * 100, d[flag2].late.mean() * 100

    write_report(f, dr, st, sel)
    for k, v in f.items():
        print(f"{k:22} {v:,.3f}" if isinstance(v, float) else f"{k:22} {v}")


def write_report(f, dr, st, sel) -> None:
    dq = (REPORTS / "data_quality.md").read_text().split("\n", 2)[2]
    drivers = "\n".join(f"| {r.driver} | {r.owner} | {r.complaints:,} | {r.per_100_orders:.2f} |"
                        for r in dr.sort_values("complaints", ascending=False).itertuples())
    states = "\n".join(f"| {r.customer_state} | {r.orders:,} | {r.avg_transit_days} | {r.late_pct}% | {r.complaint_pct}% |"
                       for r in st.head(6).itertuples())
    sellers = "\n".join(f"| `{r.seller_id[:8]}` | {r.seller_state} | {r.orders} | {r.handover_late_pct}% | {r.complaint_pct}% |"
                        for r in sel.head(6).itertuples())
    text = f"""# Delivery and customer complaints: Olist, Jan 2017 - Aug 2018

*{f['orders']:,} real orders from Olist, a Brazilian online marketplace. There is no support-ticket data, so a
1-2 star review stands in for a complaint. Reviews are read and sorted into drivers by keyword rules.*

## Summary

1. **{f['per100']:.1f} complaints per 100 orders.** Delivery problems cause {f['share_delivery']:.0%} of them;
   seller-side errors (wrong, missing, damaged, never shipped) cause {f['share_seller']:.0%}.
2. **Being late is what customers punish.** {f['c_early']:.0f}% of early orders get a 1-2 star review; 1-3 days late it is
   {f['c_late13']:.0f}%, and 8+ days late {f['c_late8']:.0f}%.
3. **Most late orders go wrong in transit, but slow sellers are the warning sign.** {f['late_transit_share']:.0%} of late
   orders were handed to the carrier on time. Yet an order handed over late ends up late {f['late_if_handover_late']:.0f}% of the
   time, against {f['late_if_handover_ok']:.0f}% otherwise, and 50 of {f['sellers']:,} sellers cause {f['top50_share']:.0%} of late handovers.
4. **Bad months are very bad.** Late deliveries run at about {f['typ_late']:.0f}% in a normal month, but hit {f['nov_late']:.0f}% in
   Black Friday month (Nov 2017) and {f['mar18']:.0f}% in March 2018, when complaints reached {f['mar18_c']:.0f} per 100 orders.
   Month by month, late % and complaints move together (correlation {f['m_corr']:.2f}).
5. **{f['not_recv']:,} customers said they never got an order marked "delivered"** - a proof-of-delivery problem for the carrier.

## Recommendations

| # | Action | Owner | Why |
| --- | --- | --- | --- |
| 1 | Each morning, message customers whose order is still not delivered 2 days before the promised date | CX | {f['w2_flag']:.1f}% of orders; {f['w2_prec']:.0f}% of them end up late, and it covers every late order. Customer hears first, not after |
| 2 | Flag orders not handed to the carrier by the seller's deadline | Seller ops | {f['w1_flag']:.1f}% of orders; {f['w1_prec']:.0f}% end late (vs {f['base_late']:.1f}% overall) |
| 3 | Weekly scorecard + improvement plan for the 50 sellers behind {f['top50_share']:.0%} of late handovers | Seller ops | A small list fixes a large share |
| 4 | Add buffer to promised dates for the slowest states and for peak weeks | Logistics | A date the carrier can't meet becomes a complaint |
| 5 | Ask the carrier for photo/OTP proof on "delivered" | Logistics | {f['not_recv']:,} "never received" complaints on delivered orders |
| 6 | Pick/pack checks for sellers with repeat wrong/missing/damaged complaints | Seller ops | {f['pick_pack']:,} complaints, all preventable before dispatch |

## 1. Late deliveries drive complaints

![Complaints by delivery timing](charts/1_complaints_by_delivery_timing.png)

## 2. What customers complain about

![Complaint drivers](charts/2_complaint_drivers.png)

| Driver | Fix owner | Complaints | Per 100 orders |
| --- | --- | --- | --- |
{drivers}

"Other" and "No comment" are low ratings where the text gave no clear reason (or there was no text).

## 3. When it goes wrong

![Late deliveries by month](charts/3_late_deliveries_by_month.png)

## 4. Scorecards

States with the most late deliveries (300+ orders). The carrier isn't named in the data, so the customer's state
is the closest view of carrier performance by route.

| State | Orders | Avg days in transit | Late | Complaints |
| --- | --- | --- | --- | --- |
{states}

Sellers (100+ orders) who most often hand over after their deadline:

| Seller | State | Orders | Late handover | Complaints |
| --- | --- | --- | --- | --- |
{sellers}

## Data quality log

{dq}
**Source:** Olist, Brazilian E-Commerce Public Dataset, https://github.com/olist/work-at-olist-data (CC BY-NC-SA 4.0).
"""
    (REPORTS / "report.md").write_text(text)


if __name__ == "__main__":
    main()
