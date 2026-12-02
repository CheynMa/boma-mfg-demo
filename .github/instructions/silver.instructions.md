---
applyTo: "fabric/nb_silver_*.Notebook/**,src/boma_mfg/**"
---
# Silver layer

- New Silver entities get one function in `src/boma_mfg`: `build_silver_<entity>(spark, run_id)`, returning nothing and writing via `write_silver`. Existing notebooks keep their structure unless the task says otherwise.
- Never drop invalid rows silently: route them with `boma_mfg.dq` to `silver_dq_exception` with the rule id.
- Rule ids and descriptions are in `config/dq_rules.yml`; build exception rows with `boma_mfg.dq.exceptions_from`.
- All timestamps in Silver are UTC; convert source timestamps from Europe/Brussels with `boma_mfg.io.to_utc`.
- Silver loads MERGE on the business key; never overwrite a Silver table.
- Deduplicate MES events on `event_id` and log the number of duplicates.
