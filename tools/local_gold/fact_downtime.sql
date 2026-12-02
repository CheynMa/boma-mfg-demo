select
    d.downtime_id,
    d.machine_id,
    m.work_center_id,
    d.start_ts,
    d.end_ts,
    d.reason,
    cast(d.start_ts as date) as downtime_date,
    timestampdiff(MINUTE, d.start_ts, d.end_ts) as duration_min
from silver_downtime d
join silver_machine m on m.machine_id = d.machine_id
order by d.start_ts
