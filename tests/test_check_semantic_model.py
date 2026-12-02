from pathlib import Path

import pytest
from check_semantic_model import check_model, main

SALES = """table Sales

\tmeasure 'Total Qty' = SUM(Sales[qty])
\t\tformatString: #,##0

\tmeasure 'Avg Qty' = DIVIDE([Total Qty], COUNTROWS(Sales))
\t\tformatString: #,##0.0

\tcolumn product_id
\t\tdataType: string
\t\tsourceColumn: product_id

\tcolumn qty
\t\tdataType: int64
\t\tsourceColumn: qty

\tpartition Sales = m
\t\tmode: import
\t\tsource =
\t\t\tlet
\t\t\t\tSource = Csv.Document(File.Contents(Folder & "\\sales.csv")),
\t\t\t\tTyped = Table.TransformColumnTypes(Source, {{"product_id", type text}, {"qty", Int64.Type}})
\t\t\tin
\t\t\t\tTyped
"""

PRODUCT = """table Product

\tcolumn product_id
\t\tdataType: string
\t\tsourceColumn: product_id
"""

RELATIONSHIPS = """relationship 7d1c0a52-0000-4000-8000-000000000001
\tfromColumn: Sales.product_id
\ttoColumn: Product.product_id
"""


def write_model(root: Path, tables: dict[str, str], relationships: str = RELATIONSHIPS) -> Path:
    model = root / "Test.SemanticModel"
    definition = model / "definition"
    (definition / "tables").mkdir(parents=True)
    (model / "definition.pbism").write_text('{"version": "4.2"}', encoding="utf-8")
    (definition / "database.tmdl").write_text("database Test\n\tcompatibilityLevel: 1702\n", encoding="utf-8")
    refs = "".join(f"ref table {name}\n" for name in tables)
    (definition / "model.tmdl").write_text(f"model Model\n\tculture: en-US\n\n{refs}", encoding="utf-8")
    (definition / "relationships.tmdl").write_text(relationships, encoding="utf-8")
    for name, content in tables.items():
        (definition / "tables" / f"{name}.tmdl").write_text(content, encoding="utf-8")
    return model


@pytest.fixture
def export_dir(tmp_path: Path) -> Path:
    folder = tmp_path / "export"
    folder.mkdir()
    (folder / "sales.csv").write_text("product_id,qty\nP1,3\n", encoding="utf-8")
    return folder


def test_valid_model_passes(tmp_path: Path, export_dir: Path):
    errors, summary = check_model(write_model(tmp_path, {"Sales": SALES, "Product": PRODUCT}), export_dir)
    assert errors == []
    assert "2 tables, 2 measures, 1 relationships; 1 import partitions checked" in summary


def test_table_named_measures_is_rejected(tmp_path: Path):
    measures = "table Measures\n\n\tmeasure 'Total Qty 2' = SUM(Sales[qty])\n\t\tformatString: #,##0\n"
    errors, _ = check_model(write_model(tmp_path, {"Sales": SALES, "Product": PRODUCT, "Measures": measures}))
    assert any("reserved name" in error for error in errors)


def test_broken_column_reference_in_measure(tmp_path: Path):
    broken = SALES.replace("SUM(Sales[qty])", "SUM(Sales[quantity])")
    errors, _ = check_model(write_model(tmp_path, {"Sales": broken, "Product": PRODUCT}))
    assert any("Sales[quantity]" in error and "no column or measure 'quantity'" in error for error in errors)


def test_unknown_measure_reference(tmp_path: Path):
    broken = SALES.replace("DIVIDE([Total Qty]", "DIVIDE([Total Quantity]")
    errors, _ = check_model(write_model(tmp_path, {"Sales": broken, "Product": PRODUCT}))
    assert any("[Total Quantity]" in error for error in errors)


def test_relationship_to_unknown_column(tmp_path: Path):
    relationships = RELATIONSHIPS.replace("Product.product_id", "Product.product_key")
    errors, _ = check_model(write_model(tmp_path, {"Sales": SALES, "Product": PRODUCT}, relationships))
    assert any("'product_key', which does not exist in 'Product'" in error for error in errors)


def test_source_column_missing_from_export(tmp_path: Path, export_dir: Path):
    (export_dir / "sales.csv").write_text("product_id,quantity\nP1,3\n", encoding="utf-8")
    errors, _ = check_model(write_model(tmp_path, {"Sales": SALES, "Product": PRODUCT}), export_dir)
    assert any("sourceColumn 'qty', which is not in sales.csv" in error for error in errors)
    assert any('type on column "qty"' in error for error in errors)


def test_space_indentation_and_missing_ref_are_reported(tmp_path: Path):
    model = write_model(tmp_path, {"Sales": SALES.replace("\tcolumn qty", "    column qty"), "Product": PRODUCT})
    (model / "definition" / "model.tmdl").write_text("model Model\n\nref table Sales\n", encoding="utf-8")
    errors, _ = check_model(model)
    assert any("indented with spaces" in error for error in errors)
    assert any("no 'ref table' for table 'Product'" in error for error in errors)


def test_main_returns_nonzero_on_errors(tmp_path: Path, capsys: pytest.CaptureFixture[str]):
    model = write_model(tmp_path, {"Sales": SALES.replace("formatString: #,##0\n", "", 1), "Product": PRODUCT})
    assert main([str(model), "--export-dir", str(tmp_path / "missing")]) == 1
    assert "has no formatString" in capsys.readouterr().out
