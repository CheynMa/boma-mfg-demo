# Boma manufacturing data platform

Data platform for the production sites of Boma Vleesindustrie NV. It combines production orders from the ERP, planned orders from the planning system (APS) and machine events from the MES into one view of planned versus actual production.

## About Boma

Boma Vleesindustrie NV is a family-owned meat processing company in West Flanders, run by the third generation. It makes sliced and packed cold cuts (cooked sausage, ham, pâté and salami), mostly as private label for Belgian supermarket chains. One plant, three work centers with two machines each: cooking, slicing and packing. Retail customers measure on-time, in-full delivery and the products keep for a few weeks at most, so a production order that falls behind is a short delivery tomorrow.

Every Monday the production manager, Carmen Waterslaeghers, asks the same question: which orders fell behind plan last week, on which machine, and how much scrap was there? This platform answers it. Pascale De Backer built it and was the data team until now; the planner (Pico Coppens), IT/OT (Marcske Vertongen) and quality (Bieke Crucke) are its other regular users.

## Architecture

The platform runs on Microsoft Fabric and follows the medallion pattern:

| Layer | Fabric item | What it holds |
| --- | --- | --- |
| Bronze | `lh_bronze` (lakehouse) | Source data as delivered, append only |
| Silver | `lh_silver` (lakehouse) | Cleaned and harmonised entities, data quality exceptions |
| Gold | `lh_gold` (lakehouse) | Reporting tables, built by the `nb_gold_*` notebooks |

Sources:

- ERP: products, work centers, machines and production orders (CSV)
- APS: planned orders per planning run (JSON)
- MES: production and downtime events (JSON)

## Repository

```
fabric/        Fabric items synced with Git (notebooks, lakehouses)
src/boma_mfg/  shared Python code: io.py (paths, reading and writing), dq.py (data quality rules)
tests/         pytest tests
config/        settings.yml and dq_rules.yml
data/seed/     synthetic source files
tools/         local runner, data generator, query tool
docs/          data contract
```

## Working locally

Open the repository in the dev container, then:

- `make check` runs ruff and the tests
- `make run` runs the full chain on your laptop and prints a summary
- `python tools/query.py "<sql>"` runs one Spark SQL query on the local tables

The data contract for the Silver layer is in `docs/data-contract-silver.md`.
