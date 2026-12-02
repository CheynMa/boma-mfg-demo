---
name: add-bronze-entity
description: Add a new source entity end-to-end, from the landing file to a tested and documented Silver table. Use when asked to add, onboard or ingest a new source table, file or entity from the ERP, APS or MES.
argument-hint: <source>_<entity>, e.g. erp_supplier
---
# Add a source entity

A new entity touches five places. Do all five in one change and do not stop after Bronze.

## Before you start

- Read the landing file in `data/seed/<source>_<entity>.*` and list its columns, the business key and the timestamp columns.
- Read `config/dq_rules.yml` and decide which rules apply. A product code always gets rule 1 (`unknown_product`).
- If the business key or the applicable rules are unclear, ask before writing code.

## The five places

1. **Bronze**: add the entity to the loop in `fabric/nb_bronze_<source>.Notebook/notebook-content.py`. Bronze stays append-only and keeps the source columns as delivered.
2. **Silver logic**: add `build_silver_<entity>(spark, run_id)` in `src/boma_mfg/<area>.py`.
   - Read with `read_bronze`, write with `write_silver`, MERGE on the business key, so a reload does not create duplicates.
   - Harmonise keys with `boma_mfg.keys` (`product_code_key`, `order_key`) before joining.
   - Convert source timestamps to UTC with `boma_mfg.io.to_utc`.
   - Route invalid rows to `silver_dq_exception` with `boma_mfg.dq.exceptions_from` and the rule id; never drop them silently.
3. **Silver notebook**: create `fabric/nb_silver_<area>.Notebook/`.
   - Copy [the notebook template](templates/silver-notebook.py) to `notebook-content.py` and replace `AREA` and `ENTITY`.
   - Create the `.platform` file with `python .github/skills/add-bronze-entity/scripts/new_platform.py nb_silver_<area>`. The script generates a new `logicalId`; never copy one from another item.
   - If you are unsure about the notebook format, check the Notebook item definition with the `fabric-docs` MCP server.
   - Add the notebook to `NOTEBOOKS` in `tools/run_local.py`, after the notebooks it depends on.
4. **Tests**: add `tests/test_<area>.py` with the `spark` fixture and `monkeypatch.setattr(io, "ROOT", str(tmp_path))`. Cover a valid row, every exception rule and a second run that does not add rows.
5. **Data contract**: add the table to `docs/data-contract-silver.md` (grain, key, columns with types) and extend the `silver_dq_exception` section if a new `source_table` or category appears.

## Done when

- `make run-local` shows the new Bronze and Silver tables and the expected exceptions.
- `make check` passes.
- Report the row counts per new table and the exceptions per category.
