# PRD: Proactive delay alerts

*Draft written from the analysis in [reports/report.md](../reports/report.md). Numbers are from Olist orders, Jan 2017 - Aug 2018.*

## Problem

Customers find out an order is late when it doesn't arrive, then leave a bad review or contact support.
Late delivery is the single biggest complaint driver: 5,295 complaints, 5.3 per 100 orders.
Even 1-3 days late, 32% of orders get a 1-2 star review, against 12% for orders delivered on the promised day.

## Who it's for

- **Customer** waiting on an order that is running late
- **CX team** that today answers "where is my order?" after the fact
- **Seller ops** who need to know which sellers keep handing over late

## Evidence it can work

- An order still not delivered **2 days before the promised date** ends up late 70% of the time.
  Checking that one condition flags 9.6% of orders and catches every late order.
- An order **not handed to the carrier by the seller's deadline** ends up late 21% of the time (vs 6.8% overall).
  This is earlier, but catches only about a quarter of late orders.

## User stories and acceptance criteria

1. As a customer, I want to hear about a delay before the promised date, so I'm not left guessing.
   - Given an order not delivered by 09:00 two days before its promised date, the customer gets a message that day
   - The message shows the latest tracking status and a new expected date (or "we're checking with the carrier")
   - A customer gets at most one delay alert per order per day
2. As a CX agent, I want a daily list of at-risk orders, so I can act before the customer calls.
   - List shows order, seller, customer state, promised date, last tracking event, days at that event
   - Sorted by promised date, soonest first; exported by 09:30
3. As seller ops, I want orders not handed over by the shipping deadline flagged the same day.
   - Flag appears within 1 hour of the deadline passing; seller is notified automatically
   - Weekly view: late handover % per seller, worst first

## Out of scope (v1)

Predicting delays with a model, changing the promised-date calculation, carrier integrations beyond the current tracking feed.

## Success metrics

| Metric | Today | Target (to test) |
| --- | --- | --- |
| Complaints on late orders | 61% of late orders | lower in the alert group than in a no-alert control group |
| Complaints per 100 orders | 14.5 | down, with no rise in other drivers |
| Alerts sent that turned out unnecessary | - | under 30% (orders that arrived on time anyway) |

**How to test:** send alerts to half of at-risk orders for 4 weeks, compare 1-2 star rate and support contacts with the other half.

## Prioritisation of the other fixes

| Fix | Reach (complaints/yr) | Effort | Why this order |
| --- | --- | --- | --- |
| 1. Proactive delay alerts | 5,295 late-delivery complaints | Low: rule on data we already have | Biggest driver, no new data needed |
| 2. Seller handover flag + scorecard | 50 sellers cause 41% of late handovers | Low | Small list, clear owner |
| 3. Proof of delivery (photo/OTP) | 696 "never received" complaints | High: carrier change | Needs carrier agreement |
| 4. Pick/pack checks for repeat sellers | 2,411 wrong/missing/damaged | Medium | Needs seller process changes |
