-- late orders: did the seller hand over late, or was it slow in transit?
select case when dispatch_late = 1 then 'seller handed to carrier late'
            else 'handed over on time, late in transit' end as cause,
       count(*) as late_orders
from orders
where delivered_ok = 1 and late = 1 and dates_ok = 1
group by cause;
