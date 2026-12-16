-- orders, late deliveries and complaints (1-2 star reviews) per month
select substr(order_purchase_timestamp, 1, 7) as month,
       count(*) as orders,
       round(100.0 * sum(case when delivered_ok = 1 and late = 1 then 1 else 0 end) / sum(delivered_ok), 1) as late_pct,
       round(100.0 * sum(complaint) / count(*), 1) as complaints_per_100
from orders
group by month
order by month;
