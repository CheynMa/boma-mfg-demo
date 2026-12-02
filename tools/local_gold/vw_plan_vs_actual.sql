select
    date_trunc('week', o.planned_start) as week_start,
    count(distinct o.order_number) as orders,
    sum(o.planned_qty) as planned_qty,
    coalesce(sum(e.actual_qty), 0) as actual_qty
from silver_production_order o
left join (
    select mes_key, sum(qty_good) as actual_qty
    from silver_production_event
    group by mes_key
) e on e.mes_key = o.order_key
group by date_trunc('week', o.planned_start)
order by week_start
