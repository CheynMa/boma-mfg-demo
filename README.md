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
| Silver | `lh_silver` (lakehouse) | Cleaned and harmonised entities, data quality exceptions in `silver_dq_exception` |
| Gold | `wh_gold` (warehouse) | T-SQL views `vw_plan_vs_actual` and `fact_downtime` on top of `lh_silver` |

Locally there is no warehouse: the runner builds a Spark SQL copy of the Gold view from `tools/local_gold/`.

Sources:

- ERP: products, work centers, machines and production orders (CSV)
- APS: planned orders per planning run (JSON)
- MES: production and downtime events (JSON)

## Data flow

```mermaid
flowchart LR
    subgraph Sources
        erp_csv[ERP CSV files]
        aps_json[aps_planned_order.jsonl]
        mes_json[MES JSON Lines files]
    end
    subgraph Bronze
        erp_product
        erp_work_center
        erp_machine
        erp_production_order
        aps_planned_order
        mes_production_event
        mes_downtime_event
    end
    subgraph Silver
        silver_product
        silver_work_center
        silver_machine
        silver_production_order
        silver_production_event
        silver_downtime
        silver_dq_exception
    end
    subgraph Gold
        vw_plan_vs_actual
        fact_downtime
    end
    erp_csv --> erp_product & erp_work_center & erp_machine & erp_production_order
    aps_json --> aps_planned_order
    mes_json --> mes_production_event & mes_downtime_event
    erp_product --> silver_product
    erp_work_center --> silver_work_center
    erp_machine --> silver_machine
    erp_production_order --> silver_production_order
    aps_planned_order --> silver_dq_exception
    silver_product --> silver_dq_exception
    mes_production_event --> silver_production_event
    mes_production_event --> silver_dq_exception
    silver_production_order --> silver_production_event
    silver_production_order --> vw_plan_vs_actual
    silver_production_event --> vw_plan_vs_actual
    mes_downtime_event --> silver_downtime
    mes_downtime_event --> silver_dq_exception
    silver_machine --> silver_downtime
    silver_downtime --> fact_downtime
```

Planned orders from the APS only feed `silver_dq_exception`, for product codes that are not in the product master.

## Repository

```
fabric/        Fabric items synced with Git (notebooks, warehouse)
src/boma_mfg/  shared Python code: io.py (paths, reading and writing), dq.py (data quality rules), keys.py (product code and order number normalisation)
tests/         pytest tests
config/        settings.yml and dq_rules.yml
data/seed/     synthetic source files
tools/         local runner, data generator, query tool, Fabric MCP simulation
docs/          data contract and release notes
```

## Working locally

Open the repository in the dev container, then:

- `make check` runs ruff and the tests
- `make run-local` runs the full chain on your laptop and prints a summary
- `python tools/query.py "<sql>"` runs one Spark SQL query on the local tables
- `make check-contract` compares the data contract with the local Silver tables, after `make run-local`

The data contract for the Silver layer is in `docs/data-contract-silver.md`.
