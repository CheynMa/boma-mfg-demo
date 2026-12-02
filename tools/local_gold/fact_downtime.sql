select
    downtime_id,
    machine_id,
    work_center_id,
    cast(start_ts as date) as downtime_date,
    start_ts,
    end_ts,
    (unix_micros(end_ts) - unix_micros(start_ts)) / 60000000.0 as duration_min,
    reason
from silver_downtime
