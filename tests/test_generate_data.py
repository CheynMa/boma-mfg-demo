import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import generate_data


def test_generation_is_deterministic(tmp_path):
    first = generate_data.main(str(tmp_path / "a"))
    second = generate_data.main(str(tmp_path / "b"))
    assert first == second
    for name in ["erp_production_order.csv", "mes_production_event.jsonl"]:
        assert (tmp_path / "a" / name).read_text() == (tmp_path / "b" / name).read_text()


def test_mes_order_format_changes_in_may():
    _, _, events, _ = generate_data.build()
    old = [e for e in events if e["event_ts"] < "2026-05-04"]
    new = [e for e in events if e["event_ts"] >= "2026-05-04"]
    assert all(len(e["order_number"].split("-")[0]) == 4 for e in old)
    assert all(len(e["order_number"].split("-")[0]) == 8 for e in new)
