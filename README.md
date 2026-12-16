# Delivery delays and customer complaints: real e-commerce orders

Why do customers complain, and which team has to fix it? I took 99,092 real orders from Olist, a Brazilian
online marketplace, treated 1-2 star reviews as complaints, sorted every complaint into a driver, traced late
orders back to the seller or the carrier, and built two early-warning checks.
**[Read the report →](reports/report.md)** · **[Product spec for the fix →](docs/prd_proactive_delay_alerts.md)**

## What I found

- **14.5 complaints per 100 orders.** Delivery problems cause 42%; seller-side errors (wrong, missing, damaged, never shipped) 23%.
- **Late is what customers punish:** 12% of orders delivered on the promised day get a 1-2 star review; 1-3 days late, 32%; 8+ days late, 79%.
- **72% of late orders were handed to the carrier on time**, so most delay happens in transit. But an order the seller hands over late
  is late 21% of the time vs 5% otherwise, and 50 of 2,940 sellers cause 41% of late handovers.
- **Early warning:** an order still not delivered 2 days before the promised date is late 70% of the time. Messaging those customers
  touches 9.6% of orders and covers every late one.

![Complaint drivers](reports/charts/2_complaint_drivers.png)

## What broke, and how I fixed it

| Problem | What broke | Fix |
| --- | --- | --- |
| "Late" was overcounted | Comparing delivery timestamps with the promised date marked 1,291 orders late that arrived **on** the promised day: the promise is a date stored as midnight | Compare dates, not timestamps. Late rate 8.1% → 6.8% |
| Keyword rules on Portuguese reviews | "prazo" (deadline) tagged "chegou antes do prazo" (*arrived before the deadline*) as a late complaint; "cade" (*where is it?*) matched inside "cadeira" (*chair*); "falta" (*missing*) matched "falta de respeito" (*lack of respect*) | Matched phrases, not single words; classified only 1-2 star reviews; read samples of every driver; each trap is now a test |
| Double-counted reviews | 551 orders had more than one review and 814 review IDs were copied onto several orders, so a plain join inflated complaints | One review per order: the customer's latest answer |
| Impossible timestamps | 185 orders were handed to the carrier before they were bought, or delivered before handover | Kept for the late flag, left out of the seller vs carrier split |
| Thin months | Sep-Dec 2016 and Sep-Oct 2018 have only a handful of orders | Analysis window Jan 2017 - Aug 2018 |

Full log: [reports/data_quality.md](reports/data_quality.md)

## Run it

```bash
pip install -r requirements.txt
python run_all.py
pytest -q
```

```
src/download_data.py   fetch the Olist tables, check row counts
src/clean.py           one row per order, delivery flags, data quality log
src/drivers.py         sort a 1-2 star review into a complaint driver
src/load_db.py         load into data/cx.db (SQLite)
sql/                   monthly CX, timing vs rating, drivers, root cause, state + seller scorecards
src/analysis.py        early-warning checks, charts, report.md
docs/                  PRD for proactive delay alerts
```

## Limits

There is no support-ticket data, so 1-2 star reviews stand in for complaints. Carriers aren't named, so the customer's
state is used as a route-level view. The driver rules are keyword based: checked by reading samples, not a trained model.

## Data

Olist, *Brazilian E-Commerce Public Dataset by Olist* (real, anonymised orders 2016-2018), published by Olist at
https://github.com/olist/work-at-olist-data and on Kaggle under CC BY-NC-SA 4.0. Downloaded by the script, not committed here.
