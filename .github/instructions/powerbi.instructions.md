---
applyTo: "powerbi/**"
---
# Power BI semantic model (PBIP, TMDL)

- The model lives in `powerbi/Boma.SemanticModel` as TMDL; `powerbi/Boma.pbip` opens it in Power BI Desktop through `powerbi/Boma.Report`.
- Edit TMDL directly: there is no Power BI Modeling MCP server and no Fabric tenant in this repo.
- Indent TMDL with tabs. Never write `//` comments; put a `///` description above every table, measure and key column.
- Never name a table `Measures`. Put measures on the fact table they aggregate, or in a table called `_Measures`.
- Measure names are business terms in English with spaces (`Downtime Minutes`, `Attainment %`). Every measure has a `formatString` and a `displayFolder`.
- Reference columns fully qualified (`'Plan vs Actual'[Planned Quantity]`) and measures without a table (`[Planned Qty]`). Use `DIVIDE` for ratios.
- Column names are friendly; `sourceColumn` is the exact snake_case column in the CSV export. Hide keys and columns that only serve relationships.
- Import partitions read `ExportFolder & "\<table>.csv"` from `.local/powerbi`, created by `tools/export_powerbi.py`. Only set types in Power Query; do not rename or derive columns there.
- Relationships are many-to-one from fact to dimension, single direction, on columns with the same `dataType`.
- When information is missing (a target, a calendar, planned production time), add a placeholder measure that returns `BLANK()` with a `///` description of what is missing. Do not invent numbers or columns.
- After every change run `make export-powerbi` (when Gold changed) and `make check-model`, and fix every reported problem.
