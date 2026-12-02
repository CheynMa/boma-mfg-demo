from pyspark.sql import DataFrame
from pyspark.sql import functions as F

EXCEPTION_COLUMNS = ["rule_id", "category", "source_table", "record_key", "detail"]


def exceptions_from(df: DataFrame, rule_id: int, category: str, source_table: str, key: str, detail: str) -> DataFrame:
    return df.select(
        F.lit(rule_id).alias("rule_id"),
        F.lit(category).alias("category"),
        F.lit(source_table).alias("source_table"),
        F.col(key).cast("string").alias("record_key"),
        F.lit(detail).alias("detail"),
    )


def split_unknown_products(orders: DataFrame, products: DataFrame) -> tuple[DataFrame, DataFrame]:
    known = products.select(F.col("product_code").alias("_known_code"))
    joined = orders.join(known, orders["product_code"] == F.col("_known_code"), "left")
    valid = joined.filter(F.col("_known_code").isNotNull()).drop("_known_code")
    invalid = joined.filter(F.col("_known_code").isNull()).drop("_known_code")
    exceptions = exceptions_from(
        invalid, 1, "unknown_product", "aps_planned_order", "order_number", "product code not in master"
    )
    return valid, exceptions


def split_orphan_events(events: DataFrame, orders: DataFrame) -> tuple[DataFrame, DataFrame]:
    keys = orders.select(F.col("order_key").alias("_order_key")).distinct()
    joined = events.join(keys, events["mes_key"] == F.col("_order_key"), "left")
    matched = joined.filter(F.col("_order_key").isNotNull()).drop("_order_key")
    orphans = joined.filter(F.col("_order_key").isNull()).drop("_order_key")
    exceptions = exceptions_from(orphans, 6, "orphan_event", "mes_production_event", "event_id", "no ERP order for key")
    return matched, exceptions


def dedupe_events(events: DataFrame) -> tuple[DataFrame, int]:
    total = events.count()
    unique = events.dropDuplicates(["event_id"])
    return unique, total - unique.count()
