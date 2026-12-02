from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from boma_mfg.dq import exceptions_from
from boma_mfg.io import read_bronze, read_silver, to_utc, write_silver


def build_silver_downtime(spark: SparkSession, run_id: str) -> None:
    downtime = (
        read_bronze(spark, "mes_downtime_event")
        .withColumn("start_ts", to_utc(F.col("start_ts").cast("timestamp")))
        .withColumn("end_ts", to_utc(F.col("end_ts").cast("timestamp")))
        .select("downtime_id", "machine_id", "start_ts", "end_ts", "reason")
    )
    known = read_silver(spark, "silver_machine").select(F.col("machine_id").alias("_known_machine"))
    joined = downtime.join(known, downtime["machine_id"] == F.col("_known_machine"), "left")
    unknown_machine = joined.filter(F.col("_known_machine").isNull()).drop("_known_machine")
    with_machine = joined.filter(F.col("_known_machine").isNotNull()).drop("_known_machine")
    invalid_interval = with_machine.filter(F.col("start_ts") > F.col("end_ts"))
    valid = with_machine.filter(F.col("start_ts") <= F.col("end_ts"))
    write_silver(spark, valid, "silver_downtime", ["downtime_id"], run_id)
    exceptions = exceptions_from(
        unknown_machine, 3, "unknown_machine", "mes_downtime_event", "downtime_id", "machine not in master"
    ).unionByName(
        exceptions_from(invalid_interval, 4, "invalid_interval", "mes_downtime_event", "downtime_id", "start after end")
    )
    write_silver(spark, exceptions, "silver_dq_exception", ["rule_id", "source_table", "record_key"], run_id)
