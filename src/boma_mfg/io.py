import os

from delta.tables import DeltaTable
from pyspark.sql import Column, DataFrame, SparkSession
from pyspark.sql import functions as F

ROOT = os.environ.get("BOMA_LOCAL_ROOT", ".local")
LANDING = os.environ.get("BOMA_LANDING_PATH", "data/seed")
SOURCE_TIMEZONE = "Europe/Brussels"


def landing_path(name: str) -> str:
    return f"{LANDING}/{name}"


def table_path(layer: str, name: str) -> str:
    return f"{ROOT}/{layer}/{name}"


def read_bronze(spark: SparkSession, name: str) -> DataFrame:
    return spark.read.format("delta").load(table_path("bronze", name))


def read_silver(spark: SparkSession, name: str) -> DataFrame:
    return spark.read.format("delta").load(table_path("silver", name))


def write_bronze(df: DataFrame, name: str, run_id: str, source_system: str, source_file: str) -> None:
    out = (
        df.withColumn("_ingested_at", F.current_timestamp())
        .withColumn("_source_system", F.lit(source_system))
        .withColumn("_source_file", F.lit(source_file))
        .withColumn("_run_id", F.lit(run_id))
    )
    out.write.format("delta").mode("append").save(table_path("bronze", name))


def write_silver(spark: SparkSession, df: DataFrame, name: str, keys: list[str], run_id: str) -> None:
    out = df.withColumn("_ingested_at", F.current_timestamp()).withColumn("_run_id", F.lit(run_id))
    if "_source_system" not in out.columns:
        out = out.withColumn("_source_system", F.lit("silver"))
    path = table_path("silver", name)
    if DeltaTable.isDeltaTable(spark, path):
        condition = " AND ".join(f"t.{k} <=> s.{k}" for k in keys)
        (
            DeltaTable.forPath(spark, path)
            .alias("t")
            .merge(out.alias("s"), condition)
            .whenMatchedUpdateAll()
            .whenNotMatchedInsertAll()
            .execute()
        )
    else:
        out.write.format("delta").save(path)


def to_utc(column: str | Column) -> Column:
    col = F.col(column) if isinstance(column, str) else column
    return F.to_utc_timestamp(col, SOURCE_TIMEZONE)
