# Data quality log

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
