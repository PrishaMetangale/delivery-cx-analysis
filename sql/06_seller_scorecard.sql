-- sellers with 100+ orders: how often they hand over late, and complaint rate on their orders
select s.seller_id, s.seller_state,
       count(*) as orders,
       round(100.0 * sum(case when o.order_delivered_carrier_date > s.shipping_limit_date then 1 else 0 end) / count(*), 1) as handover_late_pct,
       round(100.0 * sum(o.complaint) / count(*), 1) as complaint_pct
from order_sellers s
join orders o on o.order_id = s.order_id
where o.delivered_ok = 1 and o.dates_ok = 1
group by s.seller_id, s.seller_state
having count(*) >= 100
order by handover_late_pct desc;
