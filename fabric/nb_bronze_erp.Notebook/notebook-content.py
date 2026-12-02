# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   }
# META }

# CELL ********************

from boma_mfg.io import landing_path, write_bronze

run_id = notebookutils.runtime.context.get("currentRunId", "manual")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

for entity in ["product", "work_center", "machine", "production_order", "inventory_movement"]:
    source_file = f"erp_{entity}.csv"
    df = spark.read.option("header", True).option("inferSchema", True).csv(landing_path(source_file))
    write_bronze(df, f"erp_{entity}", run_id, "erp", source_file)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
