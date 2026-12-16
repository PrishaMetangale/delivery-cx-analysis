-- delivery scorecard by customer state (the route the carrier has to cover)
select customer_state,
       count(*) as orders,
       round(avg(transit_days), 1) as avg_transit_days,
       round(100.0 * sum(late) / count(*), 1) as late_pct,
       round(100.0 * sum(complaint) / count(*), 1) as complaint_pct
from orders
where delivered_ok = 1
group by customer_state
having count(*) >= 300
order by late_pct desc;
