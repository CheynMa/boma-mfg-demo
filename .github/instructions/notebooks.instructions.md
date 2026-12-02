---
applyTo: "fabric/**/notebook-content.py"
---
# Fabric notebooks

- Never edit the `# METADATA` and `# CELL` marker lines: Fabric needs them to read the file.
- `spark` and `notebookutils` already exist in a notebook; do not create or import them.
- New reusable functions go in `src/boma_mfg`. Do not restructure existing notebook code unless the task asks for it.
- Get the run id with `notebookutils.runtime.context.get("currentRunId", "manual")`.
