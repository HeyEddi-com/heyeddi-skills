#!/usr/bin/env python3
"""Scaffold and check AI designs under `.heyeddi/docs/ai/`.

A design names, per step, the model tier, the context size, the output size, the eval
that must pass, and a cost cap. The check measures those values. It never reads prose.
"""
from __future__ import annotations

import argparse
import re
from datetime import date
from pathlib import Path

from _skill_cli import emit, fail, resolve_project_root

TIERS = ("route", "work", "plan", "deep")
LOOP_KEYS = (
    "context_ceiling_tokens",
    "max_turns",
    "max_cost_usd",
    "max_wall_seconds",
    "max_escalations",
    "tool_result_max_tokens",
)
STEP_COLUMNS = ("Step", "Tier", "Context tokens", "Max output tokens", "Eval", "Pass at", "Cost cap USD")
MODEL_COLUMNS = ("Tier", "Model", "Input USD per Mtok", "Output USD per Mtok", "Checked on")

DESIGN = """# AI design: {feature}

## Job

TODO one sentence: what exists when one run is done.

## Loop

| Setting | Value |
| --- | --- |
{loop}
## Steps

| Step | Tier | Context tokens | Max output tokens | Eval | Pass at | Cost cap USD |
| --- | --- | --- | --- | --- | --- | --- |
| TODO | route | 0 | 0 | evals/{feature}/TODO.jsonl | 0 | 0 |

## Escalation

TODO the measured signal that moves a step up one tier, how many times, and what happens next.
"""
MODELS = """# Models

| Tier | Model | Input USD per Mtok | Output USD per Mtok | Checked on |
| --- | --- | --- | --- | --- |
| route | TODO | 0 | 0 | YYYY-MM-DD |
"""


def _ai_dir(root: Path) -> Path:
    return root / ".heyeddi" / "docs" / "ai"


def init(root: Path, feature: str) -> list[Path]:
    """Create the documents that are missing; return them."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", feature):
        raise ValueError(f"feature must be a plain name, got {feature!r}")
    loop = "".join(f"| {key} | 0 |\n" for key in LOOP_KEYS)
    created = []
    for path, text in (
        (_ai_dir(root) / "models.md", MODELS),
        (_ai_dir(root) / feature / "design.md", DESIGN.format(feature=feature, loop=loop)),
    ):
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            created.append(path)
    return created


def _sections(text: str) -> dict[str, str]:
    parts = re.split(r"^## +(.+?)\s*$", text, flags=re.MULTILINE)
    return {name: body for name, body in zip(parts[1::2], parts[2::2])}


def _rows(body: str) -> list[list[str]]:
    rows = []
    for line in body.splitlines():
        if line.strip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if not all(set(c) <= set("-: ") for c in cells):
                rows.append(cells)
    return rows


def _table(body: str, columns: tuple[str, ...]) -> list[dict[str, str]] | None:
    rows = _rows(body)
    if not rows or tuple(rows[0]) != columns:
        return None
    return [dict(zip(columns, r)) for r in rows[1:] if len(r) == len(columns)]


def _number(text: str) -> float | None:
    try:
        return float(text)
    except ValueError:
        return None


def _check_models(path: Path, used: set[str]) -> list[str]:
    if not path.is_file():
        return ["models.md: missing; run --init"] if used else []
    text = path.read_text(encoding="utf-8", errors="replace")
    problems = ["models.md: unfilled TODO"] if "TODO" in text else []
    table = _table(text, MODEL_COLUMNS)
    if table is None:
        return problems + [f"models.md: table columns must be {' | '.join(MODEL_COLUMNS)}"]
    by_tier = {row["Tier"]: row for row in table}
    for tier in sorted(used):
        row = by_tier.get(tier)
        if row is None:
            problems.append(f"models.md: tier {tier} is used but has no row")
            continue
        for column in MODEL_COLUMNS[2:4]:
            if (_number(row[column]) or 0) <= 0:
                problems.append(f"models.md: tier {tier}: {column} must be a number above 0")
        try:
            date.fromisoformat(row["Checked on"])
        except ValueError:
            problems.append(f"models.md: tier {tier}: Checked on must be a date YYYY-MM-DD")
    return problems


def _check_design(root: Path, path: Path) -> tuple[list[str], set[str]]:
    name = path.relative_to(_ai_dir(root)).as_posix()
    text = path.read_text(encoding="utf-8", errors="replace")
    problems = [f"{name}: unfilled TODO"] if "TODO" in text else []
    sections = _sections(text)
    loop: dict[str, float] = {}
    rows = _rows(sections.get("Loop", ""))
    for key in LOOP_KEYS:
        value = next((_number(r[1]) for r in rows if len(r) == 2 and r[0] == key), None)
        if value is None or value <= 0:
            problems.append(f"{name}: Loop {key} must be a number above 0")
        else:
            loop[key] = value
    steps = _table(sections.get("Steps", ""), STEP_COLUMNS)
    if not steps:
        return problems + [f"{name}: Steps table needs columns {' | '.join(STEP_COLUMNS)} and one row"], set()
    used: set[str] = set()
    for step in steps:
        label = f"{name}: step {step['Step'] or '?'}"
        if step["Tier"] in TIERS:
            used.add(step["Tier"])
        else:
            problems.append(f"{label}: tier {step['Tier']} is not one of {', '.join(TIERS)}")
        for column in ("Context tokens", "Max output tokens", "Cost cap USD"):
            if (_number(step[column]) or 0) <= 0:
                problems.append(f"{label}: {column} must be a number above 0")
        context, ceiling = _number(step["Context tokens"]), loop.get("context_ceiling_tokens")
        if context and ceiling and context > ceiling:
            problems.append(f"{label}: Context tokens {context:g} is above Loop context_ceiling_tokens {ceiling:g}")
        cost, cap = _number(step["Cost cap USD"]), loop.get("max_cost_usd")
        if cost and cap and cost > cap:
            problems.append(f"{label}: Cost cap USD {cost:g} is above Loop max_cost_usd {cap:g}")
        threshold = _number(step["Pass at"])
        if threshold is None or not 0 < threshold <= 1:
            problems.append(f"{label}: Pass at must be above 0 and at most 1")
        eval_path = (root / step["Eval"]).resolve() if step["Eval"] else None
        if eval_path is None or not eval_path.is_file() or not eval_path.stat().st_size:
            problems.append(f"{label}: Eval file {step['Eval'] or '(none)'} is missing or empty")
    return problems, used


def check(root: Path) -> list[str]:
    """Return one line per failed measurement."""
    designs = sorted(_ai_dir(root).glob("*/design.md"))
    if not designs:
        return ["No AI designs: run --init --feature <name>"]
    problems: list[str] = []
    used: set[str] = set()
    for design in designs:
        found, tiers = _check_design(root, design)
        problems += found
        used |= tiers
    return problems + _check_models(_ai_dir(root) / "models.md", used)


def main() -> None:
    parser = argparse.ArgumentParser(description="HeyEddi AI designs")
    parser.add_argument("--project-root", default=None)
    parser.add_argument("--init", action="store_true", help="Create missing documents")
    parser.add_argument("--feature", default="app", help="Design name for --init")
    parser.add_argument("--check", action="store_true", help="Exit 1 while a measurement fails")
    args = parser.parse_args()
    root = resolve_project_root(args.project_root)
    created = []
    if args.init:
        try:
            created = [str(p.relative_to(root)) for p in init(root, args.feature)]
        except ValueError as error:
            fail(str(error))
    problems = check(root)
    emit({"ok": not problems, "created": created, "problems": problems})
    if args.check and problems:
        fail(f"{len(problems)} AI design problem(s)")


if __name__ == "__main__":
    main()
