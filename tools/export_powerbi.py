import argparse
import csv
import datetime
import decimal
from pathlib import Path

from sparkenv import get_spark

SILVER_DIMENSIONS = ("silver_machine", "silver_work_center")


def format_value(value: object) -> str:
    if value is None:
        return ""
    if isinstance(value, datetime.datetime):
        return value.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(value, datetime.date):
        return value.isoformat()
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, decimal.Decimal):
        return format(value, "f")
    return str(value)


def is_delta_table(path: Path) -> bool:
    return (path / "_delta_log").is_dir()


def tables_to_export(source: Path) -> list[Path]:
    gold = source / "gold"
    tables = sorted(p for p in gold.iterdir() if is_delta_table(p)) if gold.is_dir() else []
    tables += [source / "silver" / name for name in SILVER_DIMENSIONS if is_delta_table(source / "silver" / name)]
    return tables


def export_table(spark, table: Path, target: Path) -> int:
    df = spark.read.format("delta").load(str(table))
    columns = [name for name in df.columns if not name.startswith("_")]
    rows = df.select(*columns).orderBy(*columns).collect()
    with (target / f"{table.name}.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter=",", lineterminator="\n")
        writer.writerow(columns)
        for row in rows:
            writer.writerow([format_value(value) for value in row])
    return len(rows)


def export(source: Path, target: Path) -> dict[str, int]:
    tables = tables_to_export(source)
    if not tables:
        raise SystemExit(f"No Gold tables found in {source}; run tools/run_local.py first.")
    target.mkdir(parents=True, exist_ok=True)
    for old in target.glob("*.csv"):
        old.unlink()
    spark = get_spark("boma-export-powerbi")
    spark.sparkContext.setLogLevel("OFF")
    try:
        return {table.name: export_table(spark, table, target) for table in tables}
    finally:
        spark.stop()


def main() -> None:
    parser = argparse.ArgumentParser(description="Export Gold tables and Silver dimensions to CSV for Power BI.")
    parser.add_argument("--source", type=Path, default=Path(".local"))
    parser.add_argument("--target", type=Path, default=Path(".local/powerbi"))
    args = parser.parse_args()
    counts = export(args.source, args.target)
    for name, count in counts.items():
        print(f"{name}: {count} rows -> {(args.target / name).as_posix()}.csv")


if __name__ == "__main__":
    main()
