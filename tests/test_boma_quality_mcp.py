import json

import boma_quality_mcp as quality
import pytest

CONTRACT = """# Data contract

## silver_work_center

One row per work center. Key: `work_center_id`.

| Column | Type | Description |
| --- | --- | --- |
| work_center_id | string | ERP work center id |
| work_center_name | string | Work center name |

## silver_machine

| Column | Type | Description |
| --- | --- | --- |
| machine_id | string | ERP machine id |

## Known deviations

| Table | Contract | Current code | Status |
| --- | --- | --- | --- |
| silver_work_center | `work_center_name` | `WorkCenterName` | To fix |
"""

RULES = """rules:
  - id: 1
    description: Product exists in the product master
    severity: critical
    on_failure: silver_dq_exception (unknown_product)
"""


@pytest.fixture
def repo(tmp_path, monkeypatch):
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "data-contract-silver.md").write_text(CONTRACT, encoding="utf-8")
    (tmp_path / "config").mkdir()
    (tmp_path / "config" / "dq_rules.yml").write_text(RULES, encoding="utf-8")
    log = tmp_path / ".local" / "silver" / "silver_work_center" / "_delta_log"
    log.mkdir(parents=True)
    schema = {"type": "struct", "fields": [
        {"name": "work_center_id", "type": "string", "nullable": True, "metadata": {}},
        {"name": "WorkCenterName", "type": "string", "nullable": True, "metadata": {}},
        {"name": "_run_id", "type": "string", "nullable": True, "metadata": {}},
    ]}
    (log / "00000000000000000000.json").write_text(json.dumps({"metaData": {"schemaString": json.dumps(schema)}}))
    monkeypatch.setenv("BOMA_REPO_ROOT", str(tmp_path))
    monkeypatch.setenv("BOMA_LOCAL_ROOT", str(tmp_path / ".local"))
    return tmp_path


def test_contract_diff_reports_both_sides(repo):
    diff = quality.contract_diff("silver_work_center")
    assert diff["missing_in_table"] == ["work_center_name"]
    assert diff["missing_in_contract"] == ["WorkCenterName"]
    assert diff["type_mismatches"] == []
    assert diff["known_deviations"][0]["code"] == "WorkCenterName"


def test_overview_marks_missing_tables(repo):
    status = {t["table"]: t["status"] for t in quality.contract_overview()["tables"]}
    assert status["silver_work_center"] == "2 difference(s)"
    assert "does not exist locally" in status["silver_machine"]


def test_unknown_table_is_an_error(repo):
    with pytest.raises(ValueError, match="not in docs/data-contract-silver.md"):
        quality.contract_diff("silver_nothing")


def test_dq_rules(repo):
    assert quality.dq_rules(1)["on_failure"].endswith("(unknown_product)")
    assert len(quality.dq_rules()["rules"]) == 1
