import json

from hooks import protect_seed, ruff_after_edit
from hooks.payload import edited_path


def test_edit_in_seed_is_denied():
    payload = {"toolName": "edit", "toolArgs": json.dumps({"path": "data/seed/erp_product.csv"})}
    decision = protect_seed.decide(payload)
    assert decision["permissionDecision"] == "deny"
    assert "data/seed/" in decision["permissionDecisionReason"]


def test_vscode_payload_is_understood():
    payload = {"tool_name": "create", "tool_input": {"filePath": "data\\seed\\new.csv"}}
    assert protect_seed.decide(payload)["permissionDecision"] == "deny"


def test_writing_shell_command_on_seed_is_denied():
    payload = {"toolName": "bash", "toolArgs": {"command": "sed -i 's/a/b/' data/seed/erp_product.csv"}}
    assert protect_seed.decide(payload)["permissionDecision"] == "deny"


def test_reading_seed_and_editing_code_are_left_alone():
    assert protect_seed.decide({"toolName": "bash", "toolArgs": {"command": "head data/seed/erp_product.csv"}}) is None
    assert protect_seed.decide({"toolName": "edit", "toolArgs": {"path": "src/boma_mfg/keys.py"}}) is None


def test_edited_path_ignores_other_tools():
    assert edited_path({"toolName": "view", "toolArgs": {"path": "src/boma_mfg/io.py"}}) is None


def test_ruff_fixes_what_it_can(tmp_path):
    source = tmp_path / "example.py"
    source.write_text("import os\n\n\nVALUE = 1\n", encoding="utf-8")
    assert ruff_after_edit.lint(str(source)) is None
    assert "import os" not in source.read_text(encoding="utf-8")


def test_ruff_reports_what_it_cannot_fix(tmp_path):
    source = tmp_path / "example.py"
    source.write_text("print(undefined_name)\n", encoding="utf-8")
    assert "undefined_name" in ruff_after_edit.lint(str(source))
