CREATE VIEW dbo.fact_downtime
AS
SELECT
    d.downtime_id,
    d.machine_id,
    m.work_center_id,
    d.start_ts,
    d.end_ts,
    d.reason,
    CAST(d.start_ts AS DATE) AS downtime_date,
    DATEDIFF(MINUTE, d.start_ts, d.end_ts) AS duration_min
FROM lh_silver.dbo.silver_downtime AS d
INNER JOIN lh_silver.dbo.silver_machine AS m
    ON d.machine_id = m.machine_id;
