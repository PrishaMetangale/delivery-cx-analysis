# Delivery and customer complaints: Olist, Jan 2017 - Aug 2018

*99,092 real orders from Olist, a Brazilian online marketplace. There is no support-ticket data, so a
1-2 star review stands in for a complaint. Reviews are read and sorted into drivers by keyword rules.*

## Summary

1. **14.5 complaints per 100 orders.** Delivery problems cause 42% of them;
   seller-side errors (wrong, missing, damaged, never shipped) cause 23%.
2. **Being late is what customers punish.** 9% of early orders get a 1-2 star review; 1-3 days late it is
   32%, and 8+ days late 79%.
3. **Most late orders go wrong in transit, but slow sellers are the warning sign.** 72% of late
   orders were handed to the carrier on time. Yet an order handed over late ends up late 21% of the
   time, against 5% otherwise, and 50 of 2,940 sellers cause 41% of late handovers.
4. **Bad months are very bad.** Late deliveries run at about 3% in a normal month, but hit 12% in
   Black Friday month (Nov 2017) and 19% in March 2018, when complaints reached 23 per 100 orders.
   Month by month, late % and complaints move together (correlation 0.86).
5. **696 customers said they never got an order marked "delivered"** - a proof-of-delivery problem for the carrier.

## Recommendations

| # | Action | Owner | Why |
| --- | --- | --- | --- |
| 1 | Each morning, message customers whose order is still not delivered 2 days before the promised date | CX | 9.6% of orders; 70% of them end up late, and it covers every late order. Customer hears first, not after |
| 2 | Flag orders not handed to the carrier by the seller's deadline | Seller ops | 8.9% of orders; 21% end late (vs 6.8% overall) |
| 3 | Weekly scorecard + improvement plan for the 50 sellers behind 41% of late handovers | Seller ops | A small list fixes a large share |
| 4 | Add buffer to promised dates for the slowest states and for peak weeks | Logistics | A date the carrier can't meet becomes a complaint |
| 5 | Ask the carrier for photo/OTP proof on "delivered" | Logistics | 696 "never received" complaints on delivered orders |
| 6 | Pick/pack checks for sellers with repeat wrong/missing/damaged complaints | Seller ops | 2,411 complaints, all preventable before dispatch |

## 1. Late deliveries drive complaints

![Complaints by delivery timing](charts/1_complaints_by_delivery_timing.png)

## 2. What customers complain about

![Complaint drivers](charts/2_complaint_drivers.png)

| Driver | Fix owner | Complaints | Per 100 orders |
| --- | --- | --- | --- |
| Late delivery | Delivery | 5,295 | 5.34 |
| Other | Product | 2,645 | 2.67 |
| No comment | Product | 1,798 | 1.81 |
| Missing item | Seller / warehouse | 1,142 | 1.15 |
| Wrong item / not as described | Seller / warehouse | 968 | 0.98 |
| Cancelled / never shipped | Seller / warehouse | 926 | 0.93 |
| Says not received, but marked delivered | Delivery | 696 | 0.70 |
| Product quality | Product | 611 | 0.62 |
| Damaged | Seller / warehouse | 301 | 0.30 |

"Other" and "No comment" are low ratings where the text gave no clear reason (or there was no text).

## 3. When it goes wrong

![Late deliveries by month](charts/3_late_deliveries_by_month.png)

## 4. Scorecards

States with the most late deliveries (300+ orders). The carrier isn't named in the data, so the customer's state
is the closest view of carrier performance by route.

| State | Orders | Avg days in transit | Late | Complaints |
| --- | --- | --- | --- | --- |
| AL | 396 | 21.1 | 21.5% | 21.2% |
| MA | 713 | 18.0 | 17.5% | 19.9% |
| SE | 332 | 18.0 | 15.4% | 19.0% |
| PI | 475 | 16.3 | 13.9% | 16.0% |
| CE | 1,273 | 18.0 | 13.8% | 17.1% |
| BA | 3,253 | 16.0 | 12.2% | 16.9% |

Sellers (100+ orders) who most often hand over after their deadline:

| Seller | State | Orders | Late handover | Complaints |
| --- | --- | --- | --- | --- |
| `1ca7077d` | SP | 108 | 50.9% | 59.3% |
| `88460e8e` | PR | 244 | 48.0% | 30.7% |
| `f4aba7c0` | SP | 107 | 44.9% | 15.9% |
| `b1fc4f64` | RJ | 107 | 38.3% | 20.6% |
| `8e6cc767` | MG | 100 | 37.0% | 15.0% |
| `dd7ddc04` | SP | 120 | 36.7% | 17.5% |

## Data quality log

| Rule | Rows | Action |
| --- | --- | --- |
| Orders in the raw file | 99,441 |  |
| Bought outside 2017-01 to 2018-08 (sparse months) | 349 | removed |
| Review IDs copied onto more than one order | 814 | kept, one per order |
| Extra reviews on the same order | 551 | kept the latest answer only |
| Marked delivered but no delivery date | 8 | left out of delivery metrics |
| Counted late by timestamp, but delivered ON the estimated day | 1,291 | not late: the estimate has no time, so any delivery that day looked late |
| Handed to carrier before purchase, or delivered before handover | 185 | timestamps kept for 'late', left out of dispatch/transit splits |
| Orders with a 1-2 star review (used as complaints) | 14,382 | classified into drivers |
| Clean orders | 99,092 |  |

**Source:** Olist, Brazilian E-Commerce Public Dataset, https://github.com/olist/work-at-olist-data (CC BY-NC-SA 4.0).
