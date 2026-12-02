# Boma manufacturing data platform

Microsoft Fabric medallion project: Bronze and Silver lakehouses with PySpark notebooks, Gold warehouse in T-SQL.

## Conventions
- Tables: Bronze `<source>_<entity>` (e.g. `erp_machine`), `silver_<entity>`, `dim_<name>`, `fact_<name>`; columns in snake_case.
- Every Bronze table keeps `_ingested_at`, `_source_system`, `_source_file` and `_run_id`; Silver keeps `_ingested_at`, `_source_system` and `_run_id`.
- Read and write tables only through `boma_mfg.io` (`read_bronze`, `write_silver`).
- No comments in code unless the logic cannot be understood without one.

## Working
- Reusable logic lives in `src/boma_mfg`, with pytest tests in `tests/` using the `spark` fixture.
- Run `make check` and `make run-local` before calling a change done.
- Fix data issues where they arise (Bronze or Silver), never by patching a Gold view.
- When a change adds, renames or removes a Silver column or table, update `docs/data-contract-silver.md` in the same change.
