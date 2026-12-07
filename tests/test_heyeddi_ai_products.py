"""AI design documents: scaffolded once, and rejected until every number and path is real."""
from __future__ import annotations

from pathlib import Path

from _skill_loader import load_skill_script


def _ai():
    return load_skill_script("heyeddi-ai-products", "ai_design")


def _filled(root: Path, feature: str = "triage") -> Path:
    ai = _ai()
    ai.init(root, feature)
    (root / "evals" / feature).mkdir(parents=True)
    (root / "evals" / feature / "route.jsonl").write_text('{"in": "x", "out": "y"}\n', encoding="utf-8")
    (root / "evals" / feature / "plan.jsonl").write_text('{"in": "x", "out": "y"}\n', encoding="utf-8")
    design = root / ".heyeddi" / "docs" / "ai" / feature / "design.md"
    design.write_text(
        """# AI design: triage

## Job

Label each support ticket with one of five queues.

## Loop

| Setting | Value |
| --- | --- |
| context_ceiling_tokens | 6000 |
| max_turns | 8 |
| max_cost_usd | 0.40 |
| max_wall_seconds | 90 |
| max_escalations | 1 |
| tool_result_max_tokens | 1200 |

## Steps

| Step | Tier | Context tokens | Max output tokens | Eval | Pass at | Cost cap USD |
| --- | --- | --- | --- | --- | --- | --- |
| classify | route | 800 | 50 | evals/triage/route.jsonl | 0.95 | 0.01 |
| plan reply | plan | 4000 | 600 | evals/triage/plan.jsonl | 0.90 | 0.20 |

## Escalation

One retry one tier up when the output fails its schema twice.
""",
        encoding="utf-8",
    )
    models = root / ".heyeddi" / "docs" / "ai" / "models.md"
    models.write_text(
        """# Models

| Tier | Model | Input USD per Mtok | Output USD per Mtok | Checked on |
| --- | --- | --- | --- | --- |
| route | model-a | 0.30 | 2.50 | 2026-12-07 |
| plan | model-b | 5.00 | 25.00 | 2026-12-07 |
""",
        encoding="utf-8",
    )
    return design


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new), encoding="utf-8")


def test_untouched_scaffold_fails_and_filled_design_passes(tmp_path: Path) -> None:
    ai = _ai()
    ai.init(tmp_path, "triage")
    assert ai.check(tmp_path)
    assert ai.check(tmp_path / "empty") == ["No AI designs: run --init --feature <name>"]
    design = _filled(tmp_path / "ok")
    assert ai.check(tmp_path / "ok") == []
    assert design.exists()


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
    problems = "\n".join(_ai().check(tmp_path))
    assert "plan reply" in problems and "context_ceiling_tokens" in problems


def test_unknown_tier_missing_eval_and_bad_threshold_fail(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| route | 800 |", "| tiny | 800 |")
    _edit(design, "evals/triage/plan.jsonl", "evals/triage/nope.jsonl")
    _edit(design, "| 0.90 |", "| 1.5 |")
    problems = "\n".join(_ai().check(tmp_path))
    assert "tier tiny" in problems
    assert "nope.jsonl" in problems
    assert "Pass at" in problems


def test_loop_settings_must_be_positive_numbers(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| max_turns | 8 |", "| max_turns | many |")
    _edit(design, "| max_wall_seconds | 90 |", "| max_wall_seconds | 0 |")
    problems = "\n".join(_ai().check(tmp_path))
    assert "max_turns" in problems and "max_wall_seconds" in problems


def test_step_cost_cap_above_run_cap_fails(tmp_path: Path) -> None:
    design = _filled(tmp_path)
    _edit(design, "| 0.20 |", "| 0.90 |")
    assert "max_cost_usd" in "\n".join(_ai().check(tmp_path))


def test_used_tier_needs_a_priced_dated_model(tmp_path: Path) -> None:
    _filled(tmp_path)
    models = tmp_path / ".heyeddi" / "docs" / "ai" / "models.md"
    _edit(models, "| 2026-12-07 |\n| plan", "| soon |\n| plan")
    _edit(models, "| 5.00 |", "| cheap |")
    problems = "\n".join(_ai().check(tmp_path))
    assert "route" in problems and "date" in problems
    assert "plan" in problems and "Input USD" in problems
