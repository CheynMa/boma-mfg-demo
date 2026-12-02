---
applyTo: "fabric/nb_bronze_*.Notebook/**"
---
# Bronze layer

- Bronze is append-only: write with `write_bronze`, never overwrite, update or delete.
- Keep source columns exactly as delivered: no renaming, casting or cleaning.
- Every row gets `_ingested_at`, `_source_system`, `_source_file` and `_run_id`.
- Load incrementally with a watermark where the source allows it.
