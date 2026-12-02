import sys
from pathlib import Path

from fabric_sim_mcp import columns_of, local_root, read_log

CONTRACT = Path(__file__).resolve().parent.parent / "docs" / "data-contract-silver.md"
METADATA_COLUMNS = {"_ingested_at", "_source_system", "_source_file", "_run_id"}
DEVIATIONS = "Known deviations"


def table_rows(lines: list[str]) -> list[list[str]]:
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


def sections(text: str) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            result[current] = []
        elif current:
            result[current].append(line)
    return result


def actual_columns(table: str) -> set[str] | None:
    path = local_root() / "silver" / table
    if not (path / "_delta_log").is_dir():
        return None
    metadata, _, _ = read_log(path)
    return {c["name"] for c in columns_of(metadata)} - METADATA_COLUMNS


def check(contract: str) -> list[str]:
    parts = sections(contract)
    skipped = {row[0] for row in table_rows(parts.pop(DEVIATIONS, []))}
    problems = []
    for table, lines in parts.items():
        if table in skipped:
            print(f"SKIP {table}: listed under {DEVIATIONS}")
            continue
        actual = actual_columns(table)
        if actual is None:
            problems.append(f"{table}: table does not exist locally, run 'make run-local' first")
            continue
        expected = {row[0] for row in table_rows(lines)}
        missing = [f"{table}: '{c}' is in the contract but not in the table" for c in sorted(expected - actual)]
        extra = [f"{table}: '{c}' is in the table but not in the contract" for c in sorted(actual - expected)]
        if not missing and not extra:
            print(f"OK   {table}")
        problems += missing + extra
    return problems


def main() -> None:
    problems = check(CONTRACT.read_text(encoding="utf-8"))
    for problem in problems:
        print(f"DIFF {problem}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
