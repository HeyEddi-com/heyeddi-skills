"""AI designs: models come from stack.json over the shipped defaults; every number, level and date is measured."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from _skill_loader import load_skill_script

TODAY = date(2026, 12, 20)
ROOT = Path(__file__).resolve().parents[1]


def _ai():
    return load_skill_script("heyeddi-ai-products", "ai_design")


def _row(**changes) -> dict:
    row = {"model": "model-a", "thinking": ["minimal", "low", "medium", "high"], "input_usd": 0.3,
           "output_usd": 2.5, "checked": "2026-12-07"}
    return {**row, **changes}


def _stack(root: Path, ai: dict | None = None) -> None:
    ai = ai if ai is not None else {
        "providers": {
            "acme": {"tiers": {
                "route": _row(),
                "plan": _row(model="model-b", thinking=["low", "medium", "high"], input_usd=3, output_usd=15),
            }},
            "other": {"tiers": {"plan": _row(model="model-c", thinking=["off", "low", "medium"])}},
        }
    }
    (root / ".heyeddi").mkdir(parents=True, exist_ok=True)
    (root / ".heyeddi" / "stack.json").write_text(json.dumps({"ai": ai}), encoding="utf-8")


DESIGN = """# AI design: triage

## Job

Label each support ticket with one of five queues.

## Loop

| Setting | Value |
| --- | --- |
| provider | acme |
| context_ceiling_tokens | 6000 |
| max_turns | 8 |
| max_cost_usd | 0.40 |
| max_wall_seconds | 90 |
| max_escalations | 1 |
| tool_result_max_tokens | 1200 |
| max_review_rounds | 2 |

## Steps

| Step | Tier | Thinking | Context tokens | Max output tokens | Eval | Pass at | Cost cap USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| classify | route | minimal | 800 | 50 | evals/triage/route.jsonl | 0.95 | 0.01 |
| plan reply | plan | medium | 4000 | 600 | evals/triage/plan.jsonl | 0.90 | 0.20 |

## Reviewers

| Reviewer | Provider | Tier | Thinking | Context tokens | Max output tokens | Looks at |
| --- | --- | --- | --- | --- | --- | --- |
| spec check | acme | route | minimal | 1500 | 300 | the reply and the queue list |

## Escalation

One retry one tier up when the output fails its schema twice.
"""


def _filled(root: Path, feature: str = "triage") -> Path:
    _ai().init(root, feature)
    (root / "evals" / feature).mkdir(parents=True)
    for name in ("route", "plan"):
        (root / "evals" / feature / f"{name}.jsonl").write_text('{"in": "x", "out": "y"}\n', encoding="utf-8")
    design = root / ".heyeddi" / "docs" / "ai" / feature / "design.md"
    design.write_text(DESIGN, encoding="utf-8")
    _stack(root)
    return design


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new), encoding="utf-8")


def _set(root: Path, mutate) -> None:
    path = root / ".heyeddi" / "stack.json"
    stack = json.loads(path.read_text(encoding="utf-8"))
    mutate(stack["ai"])
    path.write_text(json.dumps(stack), encoding="utf-8")


def _problems(root: Path) -> str:
    return "\n".join(_ai().check(root, today=TODAY))


def test_untouched_scaffold_fails_and_filled_design_passes(tmp_path: Path) -> None:
    ai = _ai()
    ai.init(tmp_path, "triage")
    assert ai.check(tmp_path, today=TODAY)
    assert ai.check(tmp_path / "empty", today=TODAY) == ["No AI designs: run --init --feature <name>"]
    _filled(tmp_path / "ok")
    assert ai.check(tmp_path / "ok", today=TODAY) == []


def test_init_never_overwrites_and_writes_no_model_table(tmp_path: Path) -> None:
    ai = _ai()
    created = ai.init(tmp_path, "triage")
    assert [p.name for p in created] == ["design.md"]
    design = created[0]
    design.write_text("mine", encoding="utf-8")
    assert ai.init(tmp_path, "triage") == []
    assert design.read_text(encoding="utf-8") == "mine"


def test_context_above_the_ceiling_fails(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| 4000 |", "| 9000 |")
    problems = _problems(tmp_path)
    assert "plan reply" in problems and "context_ceiling_tokens" in problems


def test_unknown_tier_missing_eval_and_bad_threshold_fail(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| route | minimal | 800 |", "| tiny | minimal | 800 |")
    _edit(design, "evals/triage/plan.jsonl", "evals/triage/nope.jsonl")
    _edit(design, "| 0.90 |", "| 1.5 |")
    problems = _problems(tmp_path)
    assert "tier tiny" in problems and "nope.jsonl" in problems and "Pass at" in problems


def test_loop_settings_must_be_positive_numbers(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| max_turns | 8 |", "| max_turns | many |")
    _edit(design, "| max_wall_seconds | 90 |", "| max_wall_seconds | 0 |")
    problems = _problems(tmp_path)
    assert "max_turns" in problems and "max_wall_seconds" in problems


def test_step_cost_cap_above_run_cap_fails(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| 0.20 |", "| 0.90 |")
    assert "max_cost_usd" in _problems(tmp_path)


def test_provider_falls_back_to_the_stack_default_and_must_exist(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| provider | acme |\n", "")
    assert "provider" in _problems(tmp_path)
    _set(tmp_path, lambda ai: ai.update(provider="acme"))
    assert _problems(tmp_path) == ""
    _set(tmp_path, lambda ai: ai.update(provider="nobody"))
    assert "no row for provider nobody" in _problems(tmp_path)


def test_thinking_must_be_a_level_the_model_allows(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| plan | medium |", "| plan | off |")
    problems = _problems(tmp_path)
    assert "plan reply" in problems and "thinking off" in problems
    _edit(design, "| plan | off |", "| plan | loud |")
    assert "Thinking loud" in _problems(tmp_path)


def test_invalid_ai_config_is_reported(tmp_path: Path) -> None:
    _filled(tmp_path)
    _set(tmp_path, lambda ai: ai["providers"]["acme"]["tiers"]["route"].update(thinking=["loud"]))
    assert "ai must be" in _problems(tmp_path)


def test_sunset_passed_fails_and_sunset_soon_warns(tmp_path: Path) -> None:
    _filled(tmp_path)
    _set(tmp_path, lambda ai: ai["providers"]["acme"]["tiers"]["plan"].update(sunset="2026-12-15"))
    assert "sunset 2026-12-15" in _problems(tmp_path)
    _set(tmp_path, lambda ai: ai["providers"]["acme"]["tiers"]["plan"].update(sunset="2027-01-10"))
    problems, warnings = _ai().check_with_warnings(tmp_path, today=TODAY)
    assert problems == [] and any("2027-01-10" in w for w in warnings)


def test_a_row_older_than_max_age_days_fails(tmp_path: Path) -> None:
    _filled(tmp_path)
    _set(tmp_path, lambda ai: ai["providers"]["acme"]["tiers"]["route"].update(checked="2026-11-01"))
    assert "older than 30 days" in _problems(tmp_path)
    _set(tmp_path, lambda ai: ai.update(max_age_days=60))
    assert _problems(tmp_path) == ""


def test_reviewer_is_measured_like_a_step(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| spec check | acme | route | minimal | 1500 |", "| spec check | acme | route | off | 9000 |")
    problems = _problems(tmp_path)
    assert "spec check" in problems and "context_ceiling_tokens" in problems and "thinking off" in problems


def test_reviewer_may_use_another_provider_and_needs_a_row_there(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| spec check | acme | route | minimal |", "| spec check | other | plan | low |")
    assert _problems(tmp_path) == ""
    _edit(design, "| spec check | other | plan | low |", "| spec check | other | route | low |")
    assert "no row for provider other tier route" in _problems(tmp_path)


def test_reviewers_need_a_round_cap(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| max_review_rounds | 2 |", "| max_review_rounds | 0 |")
    assert "max_review_rounds" in _problems(tmp_path)


def _ledger(root: Path, *records: dict) -> Path:
    path = root / ".heyeddi" / "docs" / "ai" / "triage" / "review-ledger.jsonl"
    path.write_text("".join(json.dumps(r) + "\n" for r in records), encoding="utf-8")
    return path


def test_ledger_rejecting_or_partly_taking_a_finding_needs_a_reason(tmp_path: Path) -> None:
    _filled(tmp_path)
    ok = {"run": "r1", "reviewer": "spec check", "finding": "queue missing", "decision": "accept", "reason": ""}
    _ledger(tmp_path, ok)
    assert _problems(tmp_path) == ""
    _ledger(
        tmp_path,
        {**ok, "decision": "reject", "reason": ""},
        {**ok, "decision": "partial", "reason": " "},
        {**ok, "decision": "ignore", "reason": "x"},
        {**ok, "reviewer": "stranger", "reason": "x"},
    )
    problems = _problems(tmp_path)
    assert problems.count("needs a reason") == 2
    assert "decision ignore" in problems and "reviewer stranger" in problems


def test_ledger_without_reviewers_fails_and_stats_count_decisions(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    rec = {"run": "r1", "reviewer": "spec check", "finding": "f", "decision": "reject", "reason": "spec line 4"}
    _ledger(tmp_path, rec, {**rec, "decision": "accept", "reason": ""})
    assert _ai().review_stats(tmp_path) == {"triage": {"spec check": {"accept": 1, "partial": 0, "reject": 1}}}
    text = design.read_text(encoding="utf-8")
    design.write_text(text[: text.index("## Reviewers")] + text[text.index("## Escalation"):], encoding="utf-8")
    assert "no Reviewers section" in _problems(tmp_path)


def test_project_rows_replace_the_shipped_defaults_and_report_their_source(tmp_path: Path) -> None:
    ai = _ai()
    _stack(tmp_path)
    report = {(r["provider"], r["tier"]): r for r in ai.models_report(tmp_path, today=TODAY)}
    assert report[("acme", "route")]["source"] == "project"
    assert report[("acme", "route")]["age_days"] == 13
    shipped = [r for r in report.values() if r["source"] == "default"]
    assert {"anthropic", "openai", "google"} <= {r["provider"] for r in shipped}
    assert all(r["docs"].startswith("https://") for r in shipped)
    _set(tmp_path, lambda cfg: cfg["providers"].update(
        google={"tiers": {"route": _row(model="mine", checked="2026-12-19")}}))
    after = {(r["provider"], r["tier"]): r for r in ai.models_report(tmp_path, today=TODAY)}
    assert after[("google", "route")]["model"] == "mine" and after[("google", "route")]["source"] == "project"
    assert after[("google", "plan")]["source"] == "default"


def test_shipped_defaults_are_valid_complete_and_dated() -> None:
    shipped = json.loads((ROOT / "skills" / "heyeddi-ai-products" / "scripts" / "models.json").read_text(encoding="utf-8"))
    settings = load_skill_script("heyeddi-ai-products", "_skill_settings")
    assert settings.validate("ai", shipped) is None
    assert set(shipped["providers"]) >= {"anthropic", "openai", "google"}
    for name, provider in shipped["providers"].items():
        assert set(provider["tiers"]) == {"route", "work", "plan", "deep"}, name
        assert provider["docs"].startswith("https://"), name
        assert all("sunset" not in row for row in provider["tiers"].values()), name
