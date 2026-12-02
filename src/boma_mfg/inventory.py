from pyspark.sql import SparkSession
from pyspark.sql import functions as F

from boma_mfg.dq import exceptions_from
from boma_mfg.io import read_bronze, read_silver, to_utc, write_silver
from boma_mfg.keys import product_code_key


def build_silver_inventory_movement(spark: SparkSession, run_id: str) -> None:
    movements = (
        read_bronze(spark, "erp_inventory_movement")
        .withColumn("product_code", product_code_key("product_code"))
        .withColumn("movement_ts", to_utc(F.col("movement_ts").cast("timestamp")))
        .select("movement_id", "product_code", "movement_type", "qty", "movement_ts")
    )
    known = read_silver(spark, "silver_product").select(F.col("product_code").alias("_known_code"))
    joined = movements.join(known, movements["product_code"] == F.col("_known_code"), "left")
    valid = joined.filter(F.col("_known_code").isNotNull()).drop("_known_code")
    invalid = joined.filter(F.col("_known_code").isNull()).drop("_known_code")
    write_silver(spark, valid, "silver_inventory_movement", ["movement_id"], run_id)
    exceptions = exceptions_from(
        invalid, 1, "unknown_product", "erp_inventory_movement", "movement_id", "product code not in master"
    )
    write_silver(spark, exceptions, "silver_dq_exception", ["rule_id", "source_table", "record_key"], run_id)
