from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from boma_mfg.dq import exceptions_from
from boma_mfg.io import read_bronze, read_silver, to_utc, write_silver


def build_silver_downtime(spark: SparkSession, run_id: str) -> None:
    events = read_bronze(spark, "mes_downtime_event")
    total = events.count()
    events = events.dropDuplicates(["downtime_id"])
    print(f"duplicate downtime events removed: {total - events.count()}")
    events = (
        events.withColumn("start_ts", to_utc(F.expr("try_cast(start_ts as timestamp)")))
        .withColumn("end_ts", to_utc(F.expr("try_cast(end_ts as timestamp)")))
        .select("downtime_id", "machine_id", "start_ts", "end_ts", "reason", "_source_system")
    )
    machines = read_silver(spark, "silver_machine").select(
        F.col("machine_id").alias("_known_machine_id"), "work_center_id"
    )
    joined = events.join(machines, events["machine_id"] == machines["_known_machine_id"], "left")
    unknown_machine = F.col("_known_machine_id").isNull()
    invalid_interval = F.col("start_ts").isNull() | F.col("end_ts").isNull() | (F.col("start_ts") > F.col("end_ts"))
    valid = joined.filter(~unknown_machine & ~invalid_interval).drop("_known_machine_id")
    write_silver(spark, valid, "silver_downtime", ["downtime_id"], run_id)
    exceptions = exceptions_from(
        joined.filter(unknown_machine), 3, "unknown_machine", "mes_downtime_event", "downtime_id",
        "machine not in master",
    ).unionByName(
        exceptions_from(
            joined.filter(invalid_interval), 4, "invalid_interval", "mes_downtime_event", "downtime_id",
            "missing or invalid start or end time",
        )
    )
    write_silver(spark, exceptions, "silver_dq_exception", ["rule_id", "source_table", "record_key"], run_id)
