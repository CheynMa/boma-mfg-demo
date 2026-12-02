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

source_file = "aps_planned_order.jsonl"
df = spark.read.json(landing_path(source_file))
write_bronze(df, "aps_planned_order", run_id, "aps", source_file)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
