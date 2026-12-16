"""Build one clean row per order, with delivery flags and the review joined on.
Every rule is logged in reports/data_quality.md.

    python src/clean.py   -> data/clean/orders.csv, data/clean/order_sellers.csv
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from drivers import classify

ROOT = Path(__file__).resolve().parent.parent
RAW, CLEAN, REPORTS = ROOT / "data" / "raw", ROOT / "data" / "clean", ROOT / "reports"
WINDOW = ("2017-01-01", "2018-09-01")   # months before/after have only a handful of orders
DATES = ["order_purchase_timestamp", "order_approved_at", "order_delivered_carrier_date",
         "order_delivered_customer_date", "order_estimated_delivery_date"]


def read(name, **kw):
    return pd.read_csv(RAW / f"olist_{name}_dataset.csv", **kw)


def one_review_per_order(reviews: pd.DataFrame) -> pd.DataFrame:
    """Some orders have 2-3 reviews and some reviews are copied onto several orders.
    Keep the customer's latest answer per order."""
    return (reviews.sort_values("review_answer_timestamp")
            .drop_duplicates("order_id", keep="last")
            .set_index("order_id"))


def add_delivery_flags(o: pd.DataFrame) -> pd.DataFrame:
    o = o.copy()
    delivered_day = o.order_delivered_customer_date.dt.normalize()
    # the estimate is a date (midnight); compare dates, not timestamps
    o["late"] = delivered_day > o.order_estimated_delivery_date
    o["days_vs_estimate"] = (delivered_day - o.order_estimated_delivery_date).dt.days
    o["dispatch_late"] = (o.order_delivered_carrier_date > o.shipping_limit_date).astype("boolean")
    o.loc[o.order_delivered_carrier_date.isna(), "dispatch_late"] = pd.NA
    o["transit_days"] = (o.order_delivered_customer_date - o.order_delivered_carrier_date).dt.total_seconds() / 86400
    return o


def build(raw_orders, items, reviews, customers, sellers):
    log = []
    o = raw_orders.copy()

    def add(rule, n, action):
        log.append(dict(rule=rule, rows=int(n), action=action))

    add("Orders in the raw file", len(o), "")
    outside = ~o.order_purchase_timestamp.between(*WINDOW, inclusive="left")
    add(f"Bought outside {WINDOW[0][:7]} to 2018-08 (sparse months)", outside.sum(), "removed")
    o = o[~outside]

    dup_review_ids = reviews.review_id.duplicated().sum()
    multi = reviews.order_id.duplicated().sum()
    add("Review IDs copied onto more than one order", dup_review_ids, "kept, one per order")
    add("Extra reviews on the same order", multi, "kept the latest answer only")
    o = o.join(one_review_per_order(reviews)[["review_score", "review_comment_message", "review_creation_date"]],
               on="order_id")

    lim = items.groupby("order_id").agg(shipping_limit_date=("shipping_limit_date", "max"),
                                        n_items=("order_item_id", "size"), n_sellers=("seller_id", "nunique"),
                                        order_value=("price", "sum"), freight=("freight_value", "sum"))
    o = o.join(lim, on="order_id").join(customers.set_index("customer_id")[["customer_unique_id", "customer_state"]],
                                        on="customer_id")

    delivered = o.order_status == "delivered"
    no_date = delivered & o.order_delivered_customer_date.isna()
    add("Marked delivered but no delivery date", no_date.sum(), "left out of delivery metrics")
    o["delivered_ok"] = delivered & ~no_date

    ts_late = o.delivered_ok & (o.order_delivered_customer_date > o.order_estimated_delivery_date)
    o = add_delivery_flags(o)
    add("Counted late by timestamp, but delivered ON the estimated day", (ts_late & ~o.late).sum(),
        "not late: the estimate has no time, so any delivery that day looked late")

    bad_carrier = (o.order_delivered_carrier_date < o.order_purchase_timestamp) | (
        o.order_delivered_customer_date < o.order_delivered_carrier_date)
    add("Handed to carrier before purchase, or delivered before handover", bad_carrier.sum(),
        "timestamps kept for 'late', left out of dispatch/transit splits")
    o.loc[bad_carrier, "dispatch_late"] = pd.NA
    o.loc[bad_carrier, "transit_days"] = float("nan")
    o["dates_ok"] = ~bad_carrier

    o["complaint"] = o.review_score <= 2
    before = o.review_creation_date >= o.order_delivered_customer_date.dt.normalize()
    o["driver"] = [classify(t, s, bool(l), bool(b)) if c else None
                   for t, s, l, b, c in zip(o.review_comment_message, o.order_status, o.late & o.delivered_ok,
                                            before, o.complaint)]
    add("Orders with a 1-2 star review (used as complaints)", o.complaint.sum(), "classified into drivers")
    add("Clean orders", len(o), "")

    os_ = items.merge(sellers, on="seller_id").groupby(["order_id", "seller_id", "seller_state"], as_index=False) \
        .shipping_limit_date.max()
    os_ = os_[os_.order_id.isin(o.order_id)]
    return o, os_, pd.DataFrame(log)


def main() -> None:
    orders = read("orders", parse_dates=DATES)
    items = read("order_items", parse_dates=["shipping_limit_date"])
    reviews = read("order_reviews", parse_dates=["review_creation_date", "review_answer_timestamp"])
    o, os_, log = build(orders, items, reviews, read("customers"), read("sellers"))
    CLEAN.mkdir(parents=True, exist_ok=True)
    REPORTS.mkdir(exist_ok=True)
    o.drop(columns=["review_comment_message"]).to_csv(CLEAN / "orders.csv", index=False)
    os_.to_csv(CLEAN / "order_sellers.csv", index=False)
    lines = ["# Data quality log", "", "| Rule | Rows | Action |", "| --- | --- | --- |"]
    lines += [f"| {r.rule} | {r.rows:,} | {r.action} |" for r in log.itertuples()]
    (REPORTS / "data_quality.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
