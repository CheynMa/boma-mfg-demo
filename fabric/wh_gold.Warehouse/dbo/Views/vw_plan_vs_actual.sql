CREATE VIEW dbo.vw_plan_vs_actual
AS
WITH actual AS (
    SELECT
        mes_key,
        SUM(qty_good) AS actual_qty
    from lh_silver.dbo.silver_production_event
    GROUP BY mes_key
)

SELECT
    DATETRUNC(ISO_WEEK, o.planned_start) AS week_start,
    COUNT(DISTINCT o.order_number) AS orders,
    SUM(o.planned_qty) AS planned_qty,
    COALESCE(SUM(a.actual_qty), 0) AS actual_qty
FROM lh_silver.dbo.silver_production_order AS o
LEFT JOIN actual AS a
    ON o.order_key = a.mes_key
GROUP BY DATETRUNC(ISO_WEEK, o.planned_start);
