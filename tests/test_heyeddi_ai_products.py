"""AI design documents: scaffolded once, and rejected until every number, level and path is real."""
from __future__ import annotations

import json
from pathlib import Path

from _skill_loader import load_skill_script


def _ai():
    return load_skill_script("heyeddi-ai-products", "ai_design")


DESIGN = """# AI design: triage

## Job

Label each support ticket with one of five queues.

## Loop

| Setting | Value |
| --- | --- |
| provider | google |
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
| spec check | google | route | minimal | 1500 | 300 | the reply and the queue list |

## Escalation

One retry one tier up when the output fails its schema twice.
"""
MODELS = """# Models

| Tier | Provider | Model | Thinking levels | Input USD per Mtok | Output USD per Mtok | Checked on |
| --- | --- | --- | --- | --- | --- | --- |
| route | google | model-a | minimal, low, medium, high | 0.30 | 2.50 | 2026-12-07 |
| plan | google | model-b | low, medium, high | 3.00 | 15.00 | 2026-12-07 |
| plan | openai | model-c | off, low, medium | 8.00 | 40.00 | 2026-12-07 |
"""


def _filled(root: Path, feature: str = "triage") -> Path:
    ai = _ai()
    ai.init(root, feature)
    (root / "evals" / feature).mkdir(parents=True)
    for name in ("route", "plan"):
        (root / "evals" / feature / f"{name}.jsonl").write_text('{"in": "x", "out": "y"}\n', encoding="utf-8")
    design = root / ".heyeddi" / "docs" / "ai" / feature / "design.md"
    design.write_text(DESIGN, encoding="utf-8")
    (root / ".heyeddi" / "docs" / "ai" / "models.md").write_text(MODELS, encoding="utf-8")
    return design


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new), encoding="utf-8")


def _models(root: Path) -> Path:
    return root / ".heyeddi" / "docs" / "ai" / "models.md"


def _problems(root: Path) -> str:
    return "\n".join(_ai().check(root))


def test_untouched_scaffold_fails_and_filled_design_passes(tmp_path: Path) -> None:
    ai = _ai()
    ai.init(tmp_path, "triage")
    assert ai.check(tmp_path)
    assert ai.check(tmp_path / "empty") == ["No AI designs: run --init --feature <name>"]
    _filled(tmp_path / "ok")
    assert ai.check(tmp_path / "ok") == []


def test_init_never_overwrites(tmp_path: Path) -> None:
    ai = _ai()
    ai.init(tmp_path, "triage")
    design = tmp_path / ".heyeddi" / "docs" / "ai" / "triage" / "design.md"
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


def test_loop_settings_must_be_positive_numbers_and_name_a_provider(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| max_turns | 8 |", "| max_turns | many |")
    _edit(design, "| max_wall_seconds | 90 |", "| max_wall_seconds | 0 |")
    _edit(design, "| provider | google |", "| provider |  |")
    problems = _problems(tmp_path)
    assert "max_turns" in problems and "max_wall_seconds" in problems and "provider" in problems


def test_step_cost_cap_above_run_cap_fails(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| 0.20 |", "| 0.90 |")
    assert "max_cost_usd" in _problems(tmp_path)


def test_used_tier_needs_a_priced_dated_model_for_the_provider(tmp_path: Path) -> None:
    _filled(tmp_path)
    models = _models(tmp_path)
    _edit(models, "| 2026-12-07 |\n| plan | google", "| soon |\n| plan | google")
    _edit(models, "| 3.00 |", "| cheap |")
    problems = _problems(tmp_path)
    assert "route" in problems and "date" in problems
    assert "plan" in problems and "Input USD" in problems


def test_tier_with_no_row_for_the_provider_fails(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| provider | google |", "| provider | anthropic |")
    assert "no row for provider anthropic" in _problems(tmp_path)


def test_thinking_must_be_a_level_the_model_allows(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| plan | medium |", "| plan | off |")
    problems = _problems(tmp_path)
    assert "plan reply" in problems and "thinking off" in problems
    _edit(design, "| plan | off |", "| plan | loud |")
    assert "Thinking loud" in _problems(tmp_path)


def test_model_thinking_levels_must_be_known_words(tmp_path: Path) -> None:
    _filled(tmp_path)
    _edit(_models(tmp_path), "minimal, low, medium, high", "minimal, ultra")
    assert "ultra" in _problems(tmp_path)


def test_reviewer_is_measured_like_a_step(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| spec check | google | route | minimal | 1500 |", "| spec check | google | route | off | 9000 |")
    problems = _problems(tmp_path)
    assert "spec check" in problems and "context_ceiling_tokens" in problems and "thinking off" in problems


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
    assert _ai().check(tmp_path) == []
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


def test_reviewer_may_use_another_provider_and_needs_a_row_there(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| spec check | google | route | minimal |", "| spec check | openai | plan | low |")
    assert _ai().check(tmp_path) == []
    _edit(design, "| spec check | openai | plan | low |", "| spec check | openai | route | low |")
    assert "no row for provider openai tier route" in _problems(tmp_path)
