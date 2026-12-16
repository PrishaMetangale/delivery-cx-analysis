-- how the review score moves with days early / late vs the promised date
select case when days_vs_estimate <= -8 then '1. 8+ days early'
            when days_vs_estimate <= -1 then '2. 1-7 days early'
            when days_vs_estimate = 0 then '3. on the day'
            when days_vs_estimate <= 3 then '4. 1-3 days late'
            when days_vs_estimate <= 7 then '5. 4-7 days late'
            else '6. 8+ days late' end as timing,
       count(*) as orders,
       round(avg(review_score), 2) as avg_score,
       round(100.0 * sum(complaint) / count(*), 1) as complaint_pct
from orders
where delivered_ok = 1 and review_score is not null
group by timing
order by timing;
