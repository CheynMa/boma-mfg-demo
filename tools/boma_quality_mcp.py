import os
from pathlib import Path

import yaml
from fabric_sim_mcp import columns_of, local_root, read_log
from mcp.server.mcpserver import MCPServer
from mcp.types import ToolAnnotations

METADATA_COLUMNS = {"_ingested_at", "_source_system", "_source_file", "_run_id"}
DEVIATIONS = "Known deviations"


def repo_root() -> Path:
    default = Path(__file__).resolve().parent.parent
    return Path(os.environ.get("BOMA_REPO_ROOT", default))


def markdown_rows(lines: list[str]) -> list[list[str]]:
    rows = []
    for line in lines:
        if not line.startswith("|"):
            if rows:
                break
            continue
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if set("".join(cells)) <= {"-", " ", ":"}:
            continue
        rows.append(cells)
    return rows[1:]


def contract_sections() -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    current = None
    for line in (repo_root() / "docs" / "data-contract-silver.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
        elif current:
            sections[current].append(line)
    return sections


def contract_columns() -> dict[str, dict[str, str]]:
    return {
        name: {row[0]: row[1].lower() for row in markdown_rows(lines) if len(row) >= 2}
        for name, lines in contract_sections().items()
        if name != DEVIATIONS
    }


def known_deviations() -> list[dict]:
    lines = contract_sections().get(DEVIATIONS, [])
    return [{"table": r[0], "contract": r[1], "code": r[2]} for r in markdown_rows(lines) if len(r) >= 3]


def table_columns(table: str) -> dict[str, str] | None:
    path = local_root() / "silver" / table
    if not (path / "_delta_log").is_dir():
        return None
    metadata, _, _ = read_log(path)
    return {c["name"]: str(c["type"]).lower() for c in columns_of(metadata) if c["name"] not in METADATA_COLUMNS}


def contract_diff(table: str) -> dict:
    contract = contract_columns()
    if table not in contract:
        raise ValueError(f"Table '{table}' is not in docs/data-contract-silver.md. Available: {', '.join(contract)}")
    actual = table_columns(table)
    if actual is None:
        raise ValueError(f"Table '{table}' does not exist locally. Run 'make run-local' first.")
    expected = contract[table]
    return {
        "table": table,
        "missing_in_table": sorted(set(expected) - set(actual)),
        "missing_in_contract": sorted(set(actual) - set(expected)),
        "type_mismatches": [
            {"column": c, "contract": expected[c], "table": actual[c]}
            for c in sorted(set(expected) & set(actual))
            if expected[c] != actual[c]
        ],
        "known_deviations": [d for d in known_deviations() if d["table"] == table],
    }


def contract_overview() -> dict:
    tables = []
    for table in contract_columns():
        try:
            diff = contract_diff(table)
        except ValueError as error:
            tables.append({"table": table, "status": str(error)})
            continue
        problems = len(diff["missing_in_table"]) + len(diff["missing_in_contract"]) + len(diff["type_mismatches"])
        tables.append({"table": table, "status": "ok" if problems == 0 else f"{problems} difference(s)"})
    return {"tables": tables}


def dq_rules(rule_id: int | None = None) -> dict:
    rules = yaml.safe_load((repo_root() / "config" / "dq_rules.yml").read_text(encoding="utf-8"))["rules"]
    if rule_id is None:
        return {"rules": rules}
    match = [r for r in rules if r["id"] == rule_id]
    if not match:
        raise ValueError(f"Rule {rule_id} not found. Available: {', '.join(str(r['id']) for r in rules)}")
    return match[0]


def build_server() -> MCPServer:
    server = MCPServer(
        name="boma-quality",
        title="Boma data quality",
        instructions=(
            "Deterministic checks for the Boma data platform: the Silver data contract against the local Delta "
            "tables from 'make run-local', and the data quality rules. Read-only."
        ),
    )
    read_only = ToolAnnotations(readOnlyHint=True)
    server.tool(name="contract_diff",
                description="Compares one Silver table in the data contract with its real columns and types.",
                annotations=read_only)(contract_diff)
    server.tool(name="contract_overview",
                description="Lists every Silver table in the data contract with the number of differences.",
                annotations=read_only)(contract_overview)
    server.tool(name="dq_rules",
                description="Returns the data quality rules from config/dq_rules.yml, or one rule by id.",
                annotations=read_only)(dq_rules)
    return server


if __name__ == "__main__":
    build_server().run("stdio")
