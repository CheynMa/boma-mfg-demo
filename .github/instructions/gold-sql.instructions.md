---
applyTo: "fabric/wh_gold.Warehouse/**/*.sql"
---
# Gold layer (Fabric Warehouse, T-SQL)

- Write T-SQL for Fabric Warehouse, not Spark SQL: `DATETRUNC`, `TOP`, `COALESCE`, no `LIMIT`.
- Primary and foreign keys are declared `NOT ENFORCED`; Fabric Warehouse has no triggers.
- Load tables with stored procedures using `INSERT ... SELECT` from the `lh_silver` SQL analytics endpoint.
- Weeks start on Monday: use `DATETRUNC(iso_week, ...)`.
- Every change to a Gold view also updates its local Spark SQL mirror in `tools/local_gold`.
