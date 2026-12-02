# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "synapse_pyspark"
# META   }
# META }

# CELL ********************

from boma_mfg.io import read_bronze, table_path, write_silver
from boma_mfg.keys import product_code_key

run_id = notebookutils.runtime.context.get("currentRunId", "manual")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

products = spark.read.format("delta").load(table_path("bronze", "erp_product"))
products = products.withColumn("product_code", product_code_key("product_code"))
products.write.format("delta").mode("overwrite").save(table_path("silver", "silver_product"))

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }

# CELL ********************

work_centers = read_bronze(spark, "erp_work_center").withColumnRenamed("work_center_name", "WorkCenterName")
write_silver(spark, work_centers, "silver_work_center", ["work_center_id"], run_id)

machines = read_bronze(spark, "erp_machine")
write_silver(spark, machines, "silver_machine", ["machine_id"], run_id)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "synapse_pyspark"
# META }
