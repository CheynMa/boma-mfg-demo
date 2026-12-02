---
name: fabric-item-checker
description: Check the Fabric item folders in fabric/ that a change adds or edits for a valid .platform file and an intact notebook format. Use as a subagent when a change touches fabric/.
tools: ['read', 'search']
user-invocable: false
---
For every item folder under `fabric/` that the change adds or edits, check:

- `.platform` exists, `metadata.type` matches the folder suffix (`.Notebook`, `.Warehouse`) and `metadata.displayName` matches the folder name without the suffix.
- `config.logicalId` is a UUID and no other `.platform` file in `fabric/` uses the same value.
- `notebook-content.py` starts with `# Fabric notebook source` and keeps every `# METADATA` and `# CELL` marker.
- The notebook calls functions from `src/boma_mfg`; transformation logic does not live in the notebook.

Report one line per item: `OK`, or the problem and the file. Do not edit files and do not run commands.
