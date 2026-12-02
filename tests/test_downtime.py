from boma_mfg import io
from boma_mfg.downtime import build_silver_downtime

DOWNTIME = "downtime_id string, machine_id string, start_ts string, end_ts string, reason string"


def test_build_silver_downtime(spark, tmp_path, monkeypatch):
    monkeypatch.setattr(io, "ROOT", str(tmp_path))
    spark.createDataFrame([("M-01", "WC-COOK")], "machine_id string, work_center_id string").write.format(
        "delta"
    ).save(io.table_path("silver", "silver_machine"))
    downtime = spark.createDataFrame(
        [
            ("D1", "M-01", "2026-04-06T09:00:00", "2026-04-06T10:15:00", "onderhoud"),
            ("D2", "M-01", "2026-05-20T14:30:00", "2026-05-20T13:50:00", "storing"),
            ("D3", "M-99", "2026-04-07T09:00:00", "2026-04-07T09:30:00", "storing"),
        ],
        DOWNTIME,
    )
    io.write_bronze(downtime, "mes_downtime_event", "run-1", "mes", "mes_downtime_event.jsonl")

    build_silver_downtime(spark, "run-1")
    build_silver_downtime(spark, "run-2")

    rows = (
        io.read_silver(spark, "silver_downtime")
        .selectExpr("downtime_id", "cast(start_ts as string) as start_ts", "cast(end_ts as string) as end_ts")
        .collect()
    )
    assert [(r.downtime_id, r.start_ts, r.end_ts) for r in rows] == [
        ("D1", "2026-04-06 07:00:00", "2026-04-06 08:15:00")
    ]
    exceptions = io.read_silver(spark, "silver_dq_exception").orderBy("rule_id").collect()
    assert [(r.rule_id, r.category, r.source_table, r.record_key) for r in exceptions] == [
        (3, "unknown_machine", "mes_downtime_event", "D3"),
        (4, "invalid_interval", "mes_downtime_event", "D2"),
    ]
