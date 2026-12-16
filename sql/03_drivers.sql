-- complaint drivers, per 100 orders
select driver,
       count(*) as complaints,
       round(100.0 * count(*) / (select count(*) from orders), 2) as per_100_orders
from orders
where complaint = 1
group by driver
order by complaints desc;
