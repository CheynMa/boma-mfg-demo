# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   }
# META }

# CELL ********************

from pyspark.sql import functions as F

from boma_mfg.dq import dedupe_events, split_orphan_events, split_unknown_products
from boma_mfg.io import read_bronze, read_silver, to_utc, write_silver
from boma_mfg.keys import order_key, product_code_key

run_id = notebookutils.runtime.context.get("currentRunId", "manual")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

orders = (
    read_bronze(spark, "erp_production_order")
    .withColumn("order_key", order_key("order_number"))
    .withColumn("planned_start", to_utc("planned_start"))
    .withColumn("planned_end", to_utc("planned_end"))
    .select("order_number", "order_key", "product_code", "planned_qty", "planned_start", "planned_end", "status")
)
write_silver(spark, orders, "silver_production_order", ["order_number"], run_id)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

aps = read_bronze(spark, "aps_planned_order").withColumn("product_code", product_code_key("product_code"))
latest = aps.groupBy("order_number").agg(F.max("plan_run_ts").alias("plan_run_ts"))
frozen = aps.join(latest, ["order_number", "plan_run_ts"])
_, unknown_products = split_unknown_products(frozen, read_silver(spark, "silver_product"))

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

events = (
    read_bronze(spark, "mes_production_event")
    .withColumn("mes_key", order_key("order_number"))
    .withColumn("event_ts", to_utc(F.col("event_ts").cast("timestamp")))
)
events, duplicate_count = dedupe_events(events)
print(f"duplicate events removed: {duplicate_count}")
matched, orphan_exceptions = split_orphan_events(events, read_silver(spark, "silver_production_order"))
write_silver(
    spark,
    matched.select("event_id", "mes_key", "machine_id", "event_ts", "qty_good", "qty_scrap", "operator"),
    "silver_production_event",
    ["event_id"],
    run_id,
)
write_silver(
    spark,
    unknown_products.unionByName(orphan_exceptions),
    "silver_dq_exception",
    ["rule_id", "source_table", "record_key"],
    run_id,
)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
