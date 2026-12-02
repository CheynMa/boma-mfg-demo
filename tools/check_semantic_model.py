import argparse
import csv
import json
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

NAME = r"'(?:[^']|'')+'|[^\s'=.]+"
QUALIFIED_REF = re.compile(r"('(?:[^']|'')+'|[A-Za-z_][A-Za-z0-9_]*)\[((?:[^\]]|\]\])+)\]")
UNQUALIFIED_REF = re.compile(r"(?<![\w'\]])\[((?:[^\]]|\]\])+)\]")
QUOTED_TABLE = re.compile(r"'((?:[^']|'')+)'")
DAX_STRING = re.compile(r'"(?:[^"]|"")*"')
DAX_LINE_COMMENT = re.compile(r"(//|--).*$", re.MULTILINE)
CSV_FILE = re.compile(r"([\w.-]+\.csv)")
M_TYPED_COLUMN = re.compile(r'\{\s*"([^"]+)"\s*,\s*(?:type\s+\w+|[A-Z]\w*\.Type)\s*\}')
M_RENAMED_COLUMN = re.compile(r'\{\s*"[^"]+"\s*,\s*"([^"]+)"\s*\}')
M_ADDED_COLUMN = re.compile(r'Table\.AddColumn\(\s*[^,]+,\s*"([^"]+)"')
PROPERTY = re.compile(r"^(\w+)\s*:\s*(.*)$")
RESERVED_TABLE_NAMES = {"measures"}


@dataclass
class Column:
    name: str
    line: int
    data_type: str | None = None
    source_column: str | None = None
    calculated: bool = False


@dataclass
class Measure:
    name: str
    line: int
    expression: str = ""
    format_string: str | None = None


@dataclass
class Partition:
    name: str
    line: int
    kind: str = ""
    mode: str | None = None
    source: str = ""


@dataclass
class Table:
    name: str
    path: Path
    line: int
    columns: dict[str, Column] = field(default_factory=dict)
    measures: dict[str, Measure] = field(default_factory=dict)
    partitions: list[Partition] = field(default_factory=list)


@dataclass
class Relationship:
    name: str
    line: int
    from_column: str | None = None
    to_column: str | None = None


def unquote(name: str) -> str:
    name = name.strip()
    if len(name) >= 2 and name.startswith("'") and name.endswith("'"):
        return name[1:-1].replace("''", "'")
    return name


def split_name(rest: str) -> tuple[str, str]:
    match = re.match(rf"\s*({NAME})\s*(.*)$", rest)
    if not match:
        return rest.strip(), ""
    return unquote(match.group(1)), match.group(2)


def indent_of(line: str) -> int:
    return len(line) - len(line.lstrip("\t"))


def read_lines(path: Path) -> list[str]:
    return path.read_text(encoding="utf-8-sig").splitlines()


def check_layout(path: Path, lines: list[str], errors: list[str]) -> None:
    in_block = False
    for number, line in enumerate(lines, 1):
        stripped = line.strip()
        if line.startswith(" "):
            errors.append(f"{path}:{number}: indented with spaces; TMDL in this repo uses tabs")
        if stripped == "```":
            in_block = not in_block
            continue
        if stripped.endswith("```") and not in_block:
            in_block = True
            continue
        if in_block:
            continue
        if stripped.startswith("//") and not stripped.startswith("///") and indent_of(line) <= 2:
            errors.append(f"{path}:{number}: '//' comments are not valid TMDL; use '///' descriptions above an object")


def collect_expression(lines: list[str], start: int, first: str, level: int) -> tuple[str, int]:
    first = first.strip()
    parts = []
    index = start + 1
    if first.startswith("```"):
        while index < len(lines) and lines[index].strip() != "```":
            parts.append(lines[index])
            index += 1
        return "\n".join(parts), index + 1
    if first:
        return first, index
    while index < len(lines) and (not lines[index].strip() or indent_of(lines[index]) >= level + 2):
        parts.append(lines[index])
        index += 1
    return "\n".join(parts), index


def parse_table(path: Path, errors: list[str]) -> Table | None:
    lines = read_lines(path)
    check_layout(path, lines, errors)
    table = None
    current = None
    index = 0
    while index < len(lines):
        line = lines[index]
        stripped = line.strip()
        level = indent_of(line)
        if not stripped or stripped.startswith("///"):
            index += 1
            continue
        if level == 0 and stripped.startswith("table "):
            name, _ = split_name(stripped[len("table ") :])
            table = Table(name, path, index + 1)
            current = None
            index += 1
            continue
        if table is None:
            index += 1
            continue
        if level == 1:
            keyword, _, rest = stripped.partition(" ")
            if keyword == "measure":
                name, remainder = split_name(rest)
                current = Measure(name, index + 1)
                current.expression, index = collect_expression(lines, index, remainder.lstrip("=").strip(), level)
                table.measures[name] = current
                continue
            if keyword == "column":
                name, remainder = split_name(rest)
                current = Column(name, index + 1, calculated=remainder.startswith("="))
                table.columns[name] = current
            elif keyword == "partition":
                name, remainder = split_name(rest)
                current = Partition(name, index + 1, remainder.lstrip("=").strip())
                table.partitions.append(current)
            else:
                current = None
            index += 1
            continue
        if level == 2 and current is not None:
            if isinstance(current, Partition) and stripped.startswith("source") and stripped.endswith("="):
                current.source, index = collect_expression(lines, index, "", level - 1)
                continue
            match = PROPERTY.match(stripped)
            if match:
                key, value = match.groups()
                if isinstance(current, Measure) and key == "formatString":
                    current.format_string = value
                elif isinstance(current, Column) and key == "dataType":
                    current.data_type = value
                elif isinstance(current, Column) and key == "sourceColumn":
                    current.source_column = value
                elif isinstance(current, Partition) and key == "mode":
                    current.mode = value
        index += 1
    if table is None:
        errors.append(f"{path}:1: no 'table' declaration found")
    return table


def parse_relationships(path: Path, errors: list[str]) -> list[Relationship]:
    lines = read_lines(path)
    check_layout(path, lines, errors)
    relationships = []
    for number, line in enumerate(lines, 1):
        stripped = line.strip()
        if indent_of(line) == 0 and stripped.startswith("relationship "):
            name, _ = split_name(stripped[len("relationship ") :])
            relationships.append(Relationship(name, number))
            continue
        match = PROPERTY.match(stripped)
        if relationships and match and indent_of(line) == 1:
            key, value = match.groups()
            if key == "fromColumn":
                relationships[-1].from_column = value
            elif key == "toColumn":
                relationships[-1].to_column = value
    return relationships


def split_column_ref(value: str) -> tuple[str, str] | None:
    match = re.match(r"^('(?:[^']|'')+'|[^.']+)\.('(?:[^']|'')+'|.+)$", value.strip())
    if not match:
        return None
    return unquote(match.group(1)), unquote(match.group(2))


def strip_dax(expression: str) -> str:
    return DAX_LINE_COMMENT.sub("", DAX_STRING.sub('""', expression))


def check_measures(tables: dict[str, Table], errors: list[str]) -> None:
    all_measures = {name for table in tables.values() for name in table.measures}
    all_columns = {name for table in tables.values() for name in table.columns}
    seen: dict[str, str] = {}
    for table in tables.values():
        for measure in table.measures.values():
            where = f"{table.path}:{measure.line}: measure '{measure.name}'"
            if measure.name in seen:
                errors.append(f"{where} is also defined in table '{seen[measure.name]}'; measure names must be unique")
            seen[measure.name] = table.name
            if measure.name in table.columns:
                errors.append(f"{where} has the same name as a column in '{table.name}'")
            if not measure.format_string:
                errors.append(f"{where} has no formatString")
            if not measure.expression.strip():
                errors.append(f"{where} has no DAX expression")
            dax = strip_dax(measure.expression)
            for raw_table, raw_column in QUALIFIED_REF.findall(dax):
                ref_table = unquote(raw_table)
                ref_column = raw_column.replace("]]", "]")
                if ref_table not in tables:
                    errors.append(
                        f"{where} refers to {raw_table}[{raw_column}], but table '{ref_table}' does not exist"
                    )
                    continue
                target = tables[ref_table]
                if ref_column not in target.columns and ref_column not in target.measures:
                    known = ", ".join(sorted(target.columns)) or "none"
                    errors.append(
                        f"{where} refers to {raw_table}[{raw_column}], but '{ref_table}' has no column or measure "
                        f"'{ref_column}' (columns: {known})"
                    )
            for raw_name in UNQUALIFIED_REF.findall(dax):
                name = raw_name.replace("]]", "]")
                if name not in all_measures and name not in all_columns:
                    errors.append(f"{where} refers to [{raw_name}], which is not a measure or column in the model")
            for raw_table in QUOTED_TABLE.findall(dax):
                if raw_table.replace("''", "'") not in tables:
                    errors.append(f"{where} refers to table '{raw_table}', which does not exist")


def check_relationships(
    path: Path, relationships: list[Relationship], tables: dict[str, Table], errors: list[str]
) -> int:
    for relationship in relationships:
        where = f"{path}:{relationship.line}: relationship '{relationship.name}'"
        columns = []
        for label, value in (("fromColumn", relationship.from_column), ("toColumn", relationship.to_column)):
            if not value:
                errors.append(f"{where} has no {label}")
                continue
            parts = split_column_ref(value)
            if parts is None:
                errors.append(f"{where} {label} '{value}' is not in the form Table.Column")
                continue
            table_name, column_name = parts
            if table_name not in tables:
                errors.append(f"{where} {label} uses table '{table_name}', which does not exist")
                continue
            column = tables[table_name].columns.get(column_name)
            if column is None:
                errors.append(f"{where} {label} uses column '{column_name}', which does not exist in '{table_name}'")
                continue
            columns.append(column)
        if len(columns) == 2 and columns[0].data_type and columns[1].data_type:
            if columns[0].data_type != columns[1].data_type:
                errors.append(
                    f"{where} joins a {columns[0].data_type} column to a {columns[1].data_type} column; "
                    "both sides need the same dataType"
                )
    return len(relationships)


def read_csv_header(path: Path) -> list[str]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return next(csv.reader(handle), [])


def check_sources(tables: dict[str, Table], export_dir: Path | None, errors: list[str]) -> int:
    checked = 0
    for table in tables.values():
        for partition in table.partitions:
            if partition.kind != "m":
                continue
            files = sorted(set(CSV_FILE.findall(partition.source)))
            if len(files) != 1 or export_dir is None:
                continue
            where = f"{table.path}:{partition.line}: partition '{partition.name}'"
            csv_path = export_dir / files[0]
            if not csv_path.exists():
                errors.append(f"{where} reads {files[0]}, but {export_dir} has no such file")
                continue
            header = read_csv_header(csv_path)
            available = set(header)
            available.update(M_RENAMED_COLUMN.findall(partition.source))
            available.update(M_ADDED_COLUMN.findall(partition.source))
            for name in M_TYPED_COLUMN.findall(partition.source):
                if name not in available:
                    errors.append(
                        f'{where} sets a type on column "{name}", which is not in {files[0]} '
                        f"(header: {', '.join(header)})"
                    )
            for column in table.columns.values():
                if column.calculated or not column.source_column:
                    continue
                if column.source_column not in available:
                    errors.append(
                        f"{table.path}:{column.line}: column '{column.name}' has sourceColumn "
                        f"'{column.source_column}', which is not in {files[0]} (header: {', '.join(header)})"
                    )
            checked += 1
    return checked


def check_model_file(definition: Path, tables: dict[str, Table], errors: list[str]) -> None:
    path = definition / "model.tmdl"
    if not path.exists():
        errors.append(f"{path}: missing")
        return
    lines = read_lines(path)
    check_layout(path, lines, errors)
    refs = {}
    for number, line in enumerate(lines, 1):
        if line.startswith("ref table "):
            name, _ = split_name(line[len("ref table ") :])
            refs[name] = number
    for name, table in tables.items():
        if name not in refs:
            errors.append(f"{path}: no 'ref table' for table '{name}' ({table.path.name})")
    for name, number in refs.items():
        if name not in tables:
            errors.append(f"{path}:{number}: 'ref table {name}' has no table file in definition/tables")


def check_database_file(definition: Path, errors: list[str]) -> None:
    path = definition / "database.tmdl"
    if not path.exists():
        errors.append(f"{path}: missing")
        return
    lines = read_lines(path)
    check_layout(path, lines, errors)
    content = [line for line in lines if line.strip()]
    if not content or not content[0].startswith("database"):
        errors.append(f"{path}:1: must start with a 'database' declaration")


def check_pbism(model_dir: Path, errors: list[str]) -> None:
    path = model_dir / "definition.pbism"
    if not path.exists():
        errors.append(f"{path}: missing")
        return
    try:
        version = json.loads(path.read_text(encoding="utf-8-sig")).get("version", "0")
        major = int(str(version).split(".")[0])
    except (ValueError, AttributeError) as error:
        errors.append(f"{path}: cannot read version ({error})")
        return
    if major < 4:
        errors.append(f"{path}: version {version} does not support TMDL; use 4.0 or higher")


def check_model(model_dir: Path, export_dir: Path | None = None) -> tuple[list[str], str]:
    errors: list[str] = []
    definition = model_dir / "definition"
    if not definition.is_dir():
        return [f"{definition}: missing; a semantic model keeps its TMDL in definition/"], ""
    check_pbism(model_dir, errors)
    check_database_file(definition, errors)
    expressions = definition / "expressions.tmdl"
    if expressions.exists():
        check_layout(expressions, read_lines(expressions), errors)
    tables: dict[str, Table] = {}
    for path in sorted((definition / "tables").glob("*.tmdl")):
        table = parse_table(path, errors)
        if table is None:
            continue
        if table.name.lower() in RESERVED_TABLE_NAMES:
            errors.append(
                f"{path}:{table.line}: table '{table.name}' uses a reserved name; Power BI does not accept a table "
                "called Measures. Use '_Measures' or put the measures on the fact tables"
            )
        if table.name in tables:
            errors.append(f"{path}:{table.line}: table '{table.name}' is defined twice")
        tables[table.name] = table
    if not tables:
        errors.append(f"{definition / 'tables'}: no table files found")
    check_model_file(definition, tables, errors)
    check_measures(tables, errors)
    relationships_path = definition / "relationships.tmdl"
    relationship_count = 0
    if relationships_path.exists():
        relationships = parse_relationships(relationships_path, errors)
        relationship_count = check_relationships(relationships_path, relationships, tables, errors)
    sources = check_sources(tables, export_dir, errors)
    measure_count = sum(len(table.measures) for table in tables.values())
    summary = f"{len(tables)} tables, {measure_count} measures, {relationship_count} relationships"
    if export_dir is None:
        summary += "; CSV columns not checked (no export found, run tools/export_powerbi.py)"
    else:
        summary += f"; {sources} import partitions checked against {export_dir.as_posix()}"
    return errors, summary


def find_model(root: Path) -> Path | None:
    models = sorted((root / "powerbi").glob("*.SemanticModel"))
    return models[0] if len(models) == 1 else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check the TMDL of the Power BI semantic model.")
    parser.add_argument("model_dir", nargs="?", type=Path, help="folder ending in .SemanticModel")
    parser.add_argument("--export-dir", type=Path, default=Path(".local/powerbi"))
    args = parser.parse_args(argv)
    model_dir = args.model_dir or find_model(Path.cwd())
    if model_dir is None:
        print("No single powerbi/*.SemanticModel folder found; pass the model folder as an argument.")
        return 1
    export_dir = args.export_dir if args.export_dir.is_dir() else None
    errors, summary = check_model(model_dir, export_dir)
    for error in errors:
        print(f"ERROR {error}")
    if errors:
        print(f"{len(errors)} problem(s) in {model_dir.as_posix()}")
        return 1
    print(f"OK {model_dir.as_posix()}: {summary}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
