---
name: dq-review-checklist
description: Checklist for reviewing a change to the Bronze or Silver layer against the data quality rules and the Silver data contract. Use when reviewing, checking or auditing a data pipeline change.
user-invocable: false
---
# Data quality review checklist

Read `config/dq_rules.yml`, `docs/data-contract-silver.md` and the related code and tests before you judge.

- Bronze is append-only and keeps `_ingested_at`, `_source_system`, `_source_file` and `_run_id`.
- Silver writes with `write_silver` and MERGEs on the business key.
- Keys are harmonised with `boma_mfg.keys` before every join.
- Every applicable rule from `config/dq_rules.yml` is implemented; invalid rows go to `silver_dq_exception` with the correct rule id and are never dropped silently.
- Timestamps are converted to UTC with `to_utc`.
- Every Silver table and column in the code matches `docs/data-contract-silver.md` (name, type, key).
- For a Silver table that exists locally, compare it with the contract with the `boma-quality` tool `contract_diff`; look up a rule with `dq_rules`.
- Tests cover valid rows, each exception rule and a rerun.

## Report

A table with: file and line, the rule or contract section, the problem, and a suggested fix. Mark each finding as `blocking` or `minor`. If everything is in order, say what you checked. Say which checks you could not verify by reading alone.
