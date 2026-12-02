import json

import fabric_sim_mcp as sim
import pytest


@pytest.fixture
def local(tmp_path, monkeypatch):
    log = tmp_path / "silver" / "silver_product" / "_delta_log"
    log.mkdir(parents=True)
    schema = {"type": "struct", "fields": [
        {"name": "product_code", "type": "string", "nullable": True, "metadata": {}},
        {"name": "weight_g", "type": "integer", "nullable": False, "metadata": {}},
    ]}
    actions = [
        {"commitInfo": {"timestamp": 1780000000000}},
        {"metaData": {"schemaString": json.dumps(schema), "partitionColumns": []}},
        {"add": {"path": "a.parquet", "size": 100}},
        {"add": {"path": "b.parquet", "size": 50}},
        {"remove": {"path": "b.parquet"}},
    ]
    (log / "00000000000000000000.json").write_text("\n".join(json.dumps(a) for a in actions))
    monkeypatch.setenv("BOMA_LOCAL_ROOT", str(tmp_path))
    return tmp_path


def test_items_and_tables(local):
    assert [i["displayName"] for i in sim.list_items("boma-mfg-dev")["items"]] == ["lh_bronze", "lh_silver", "wh_gold"]
    assert sim.list_tables("boma-mfg-dev", "lh_silver")["tables"][0]["name"] == "silver_product"
    assert sim.list_tables("boma-mfg-dev", "lh_bronze")["tables"] == []


def test_get_table(local):
    table = sim.get_table("boma-mfg-dev", "lh_silver.Lakehouse", "silver_product")
    assert table["columns"] == [
        {"name": "product_code", "type": "string", "nullable": True},
        {"name": "weight_g", "type": "integer", "nullable": False},
    ]
    assert (table["numFiles"], table["sizeInBytes"]) == (1, 100)
    assert table["location"].endswith("/boma-mfg-dev/lh_silver.Lakehouse/Tables/dbo/silver_product")


def test_unknown_names(local):
    with pytest.raises(ValueError, match="Available: boma-mfg-dev"):
        sim.list_items("prod")
    with pytest.raises(ValueError, match="not found"):
        sim.get_table("boma-mfg-dev", "lh_silver", "silver_customer")
