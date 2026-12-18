# Delivery delays and customer complaints (Olist)

Looking at why customers complain on Olist (Brazilian marketplace) and which team would have to fix it. 99,092 real orders, 1-2 star reviews counted as complaints, each complaint sorted into a driver, late orders traced back to seller or carrier.

[report](reports/report.md) · [PRD for the fix](docs/prd_proactive_delay_alerts.md)

## Findings

- 14.5 complaints per 100 orders. Delivery problems cause 42% of them, seller mistakes (wrong / missing / damaged / never shipped) 23%
- being late is what gets punished. On the promised day 12% of orders get 1-2 stars, 1-3 days late 32%, 8+ days late 79%
- 72% of late orders were handed to the carrier on time, so most of the delay is in transit. But if the seller hands over late the order is late 21% of the time vs 5% otherwise, and 50 of 2,940 sellers cause 41% of late handovers
- an order that still isn't delivered 2 days before the promised date ends up late 70% of the time. Messaging those customers covers every late order and only touches 9.6% of orders

![Complaint drivers](reports/charts/2_complaint_drivers.png)

## Things that went wrong on the way

- late was overcounted at first. The promised date is stored as midnight so comparing timestamps marked 1,291 orders late that arrived on the day. Comparing dates instead: late rate 8.1% -> 6.8%
- keyword rules on Portuguese reviews: "prazo" (deadline) tagged "chegou antes do prazo" (arrived before the deadline) as a late complaint, "cade" (where is it) matched inside "cadeira" (chair), "falta" (missing) matched "falta de respeito". Now it matches phrases, only looks at 1-2 star reviews, and each of these is a test
- 551 orders had more than one review and 814 review IDs were copied onto several orders, so a plain join inflated complaints. Kept one review per order (the latest)
- 185 orders were handed to the carrier before they were bought, or delivered before handover. Kept for the late flag, left out of the seller vs carrier split
- Sep-Dec 2016 and Sep-Oct 2018 have very few orders so the window is Jan 2017 - Aug 2018

Full list in [reports/data_quality.md](reports/data_quality.md).

## Limits

No support ticket data so bad reviews stand in for complaints. Carriers aren't named, customer state is used as a rough route view. Driver rules are keyword based and checked by reading samples, not a trained model.

## Run

```bash
pip install -r requirements.txt
python run_all.py
pytest -q
```

Data: Olist, Brazilian E-Commerce Public Dataset (2016-2018), https://github.com/olist/work-at-olist-data, CC BY-NC-SA 4.0. Downloaded by the script, not committed.
