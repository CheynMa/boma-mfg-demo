CREATE VIEW dbo.fact_downtime
AS
SELECT
    downtime_id,
    machine_id,
    work_center_id,
    CAST(start_ts AS date) AS downtime_date,
    start_ts,
    end_ts,
    DATEDIFF_BIG(microsecond, start_ts, end_ts) / 60000000.0 AS duration_min,
    reason
FROM lh_silver.dbo.silver_downtime;
