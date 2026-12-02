from pathlib import Path

from boma_mfg import io
from boma_mfg.downtime import build_silver_downtime

DOWNTIME = "downtime_id string, machine_id string, start_ts string, end_ts string, reason string"


def test_build_silver_downtime(spark, tmp_path, monkeypatch):
    monkeypatch.setattr(io, "ROOT", str(tmp_path))
    spark.createDataFrame([("M-01", "WC-01")], "machine_id string, work_center_id string").write.format("delta").save(
        io.table_path("silver", "silver_machine")
    )
    events = spark.createDataFrame(
        [
            ("D1", "M-01", "2026-04-06T00:30:00", "2026-04-06T01:45:30", "maintenance"),
            ("D1", "M-01", "2026-04-06T00:30:00", "2026-04-06T01:45:30", "maintenance"),
            ("D2", "unknown", "2026-04-06T09:00:00", "2026-04-06T10:00:00", "failure"),
            ("D3", "M-01", "2026-04-06T10:00:00", "2026-04-06T09:00:00", "failure"),
            ("D4", "unknown", "2026-04-06T10:00:00", "2026-04-06T09:00:00", "failure"),
            ("D5", "M-01", None, "2026-04-06T09:00:00", "failure"),
            ("D6", "M-01", "2026-04-06T09:00:00", "2026-04-06T09:00:00", "other"),
            ("D7", "M-01", "not-a-timestamp", "2026-04-06T09:00:00", "failure"),
        ],
        DOWNTIME,
    )
    io.write_bronze(events, "mes_downtime_event", "run-1", "mes", "mes_downtime_event.jsonl")

    build_silver_downtime(spark, "run-1")
    build_silver_downtime(spark, "run-2")

    rows = (
        io.read_silver(spark, "silver_downtime")
        .selectExpr(
            "downtime_id", "machine_id", "work_center_id", "cast(start_ts as string) as start_ts",
            "cast(end_ts as string) as end_ts", "reason", "_source_system", "_run_id",
        )
        .orderBy("downtime_id")
        .collect()
    )
    assert [tuple(row) for row in rows] == [
        ("D1", "M-01", "WC-01", "2026-04-05 22:30:00", "2026-04-05 23:45:30", "maintenance", "mes", "run-2"),
        ("D6", "M-01", "WC-01", "2026-04-06 07:00:00", "2026-04-06 07:00:00", "other", "mes", "run-2"),
    ]
    exceptions = io.read_silver(spark, "silver_dq_exception").select(
        "rule_id", "category", "source_table", "record_key"
    ).orderBy("rule_id", "record_key").collect()
    assert [tuple(row) for row in exceptions] == [
        (3, "unknown_machine", "mes_downtime_event", "D2"),
        (3, "unknown_machine", "mes_downtime_event", "D4"),
        (4, "invalid_interval", "mes_downtime_event", "D3"),
        (4, "invalid_interval", "mes_downtime_event", "D4"),
        (4, "invalid_interval", "mes_downtime_event", "D5"),
        (4, "invalid_interval", "mes_downtime_event", "D7"),
    ]

    io.read_silver(spark, "silver_downtime").createOrReplaceTempView("silver_downtime")
    sql = (Path(__file__).resolve().parents[1] / "tools/local_gold/fact_downtime.sql").read_text()
    facts = spark.sql(sql).selectExpr(
        "downtime_id", "machine_id", "work_center_id", "cast(downtime_date as string) as downtime_date",
        "cast(start_ts as string) as start_ts", "cast(end_ts as string) as end_ts", "duration_min", "reason",
    ).orderBy("downtime_id").collect()
    assert [tuple(row) for row in facts] == [
        ("D1", "M-01", "WC-01", "2026-04-05", "2026-04-05 22:30:00", "2026-04-05 23:45:30", 75.5, "maintenance"),
        ("D6", "M-01", "WC-01", "2026-04-06", "2026-04-06 07:00:00", "2026-04-06 07:00:00", 0.0, "other"),
    ]
