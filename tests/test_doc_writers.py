"""Skills that write docs create them from real content: no init that writes headings, TODO rows or an invented example."""
from __future__ import annotations

import json
from pathlib import Path

from _skill_loader import load_skill_script

ROOT = Path(__file__).resolve().parents[1]


def test_no_skill_ships_an_init_that_scaffolds_an_empty_doc() -> None:
    for skill, script in (("heyeddi-product", "init_product_docs.py"), ("ux-flow-auditor", "init_ux_flows.py")):
        assert not (ROOT / "skills" / skill / "scripts" / script).exists(), script
        tools = json.loads((ROOT / "skills" / skill / "manifest.json").read_text())["tools"]
        assert script not in [t["script"].rsplit("/", 1)[-1] for t in tools]


def test_a_traced_flow_creates_the_index_and_a_retrace_updates_its_row(tmp_path: Path) -> None:
    trace = load_skill_script("ux-flow-auditor", "trace_flow")
    flow = {"task_id": "pay-invoice", "goal": "Pay an open invoice", "start_route": "/billing"}
    assert not (tmp_path / ".heyeddi").exists()
    failing = {"ok": False, "click_count": 6, "max_clicks": 4, "steps": [{"index": 1, "label": "Open", "action": "click", "ok": False, "error": "no button"}]}
    report = trace._write_report(tmp_path, flow, failing)
    trace._update_index(tmp_path, flow, failing)
    assert "Agent fills" not in report.read_text(), "a report holds measured results, no placeholder section"
    index = (tmp_path / ".heyeddi/docs/ux-flows.md").read_text()
    assert "[pay-invoice](ux-flows/pay-invoice.md)" in index and "FAIL" in index and "update-profile" not in index
    trace._update_index(tmp_path, flow, {**failing, "ok": True})
    again = (tmp_path / ".heyeddi/docs/ux-flows.md").read_text()
    assert again.count("pay-invoice") == 2 and "PASS" in again and "FAIL" not in again, "one row per task, replaced"


def test_pr_review_drift_follows_map_architecture(tmp_path: Path) -> None:
    drift = load_skill_script("heyeddi-pr-review", "check_doc_drift")
    eng = tmp_path / ".heyeddi/docs/engineering"
    assert drift._architecture_path(tmp_path, eng) == eng / "architecture.md"
    (tmp_path / ".heyeddi").mkdir()
    (tmp_path / ".heyeddi/stack.json").write_text(json.dumps({"map": {"architecture": {"path": "docs/design.md", "about": "x"}}}))
    assert drift._architecture_path(tmp_path, eng) == tmp_path / "docs/design.md"
    (tmp_path / ".heyeddi/stack.json").write_text(json.dumps({"map": {"architecture": {"path": "../outside.md", "about": "x"}}}))
    assert drift._architecture_path(tmp_path, eng) == eng / "architecture.md", "a path leaving the repo is not followed"
