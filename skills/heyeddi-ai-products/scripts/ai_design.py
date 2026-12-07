#!/usr/bin/env python3
"""Scaffold and check AI designs under `.heyeddi/docs/ai/`.

A design names, per step, the model tier, the thinking level, the context size, the output
size, the eval that must pass, and a cost cap. Side reviewers are measured the same way, and
every review finding the main agent answers is logged with a decision and a reason.
The check measures numbers, levels and file paths. It never reads prose.
"""
from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path

from _skill_cli import emit, fail, resolve_project_root

# One thing to look up in models.md: (label for messages, provider, tier, thinking level).
Use = tuple[str, str, str, str]

TIERS = ("route", "work", "plan", "deep")
THINKING = ("off", "minimal", "low", "medium", "high", "xhigh", "max")
DECISIONS = ("accept", "partial", "reject")
LOOP_KEYS = (
    "context_ceiling_tokens",
    "max_turns",
    "max_cost_usd",
    "max_wall_seconds",
    "max_escalations",
    "tool_result_max_tokens",
)
STEP_COLUMNS = ("Step", "Tier", "Thinking", "Context tokens", "Max output tokens", "Eval", "Pass at", "Cost cap USD")
REVIEWER_COLUMNS = ("Reviewer", "Provider", "Tier", "Thinking", "Context tokens", "Max output tokens", "Looks at")
MODEL_COLUMNS = (
    "Tier", "Provider", "Model", "Thinking levels", "Input USD per Mtok", "Output USD per Mtok", "Checked on",
)

DESIGN = """# AI design: {feature}

## Job

TODO one sentence: what exists when one run is done.

## Loop

| Setting | Value |
| --- | --- |
| provider | TODO |
{loop}
## Steps

| Step | Tier | Thinking | Context tokens | Max output tokens | Eval | Pass at | Cost cap USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TODO | route | minimal | 0 | 0 | evals/{feature}/TODO.jsonl | 0 | 0 |

## Escalation

TODO the measured signal that moves a step up one tier, how many times, and what happens next.
"""
MODELS = """# Models

| Tier | Provider | Model | Thinking levels | Input USD per Mtok | Output USD per Mtok | Checked on |
| --- | --- | --- | --- | --- | --- | --- |
| route | TODO | TODO | TODO | 0 | 0 | YYYY-MM-DD |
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


def _levels(cell: str) -> list[str]:
    return [part.strip() for part in cell.split(",") if part.strip()]


def _load_models(path: Path) -> tuple[list[str], dict[tuple[str, str], dict[str, str]]]:
    """Return problems found in models.md and its rows keyed by (provider, tier)."""
    if not path.is_file():
        return [], {}
    text = path.read_text(encoding="utf-8", errors="replace")
    problems = ["models.md: unfilled TODO"] if "TODO" in text else []
    table = _table(text, MODEL_COLUMNS)
    if table is None:
        return problems + [f"models.md: table columns must be {' | '.join(MODEL_COLUMNS)}"], {}
    return problems, {(row["Provider"], row["Tier"]): row for row in table}


def _check_model_row(row: dict[str, str]) -> list[str]:
    name = f"models.md: {row['Provider']} {row['Tier']}"
    problems = []
    for column in ("Input USD per Mtok", "Output USD per Mtok"):
        if (_number(row[column]) or 0) <= 0:
            problems.append(f"{name}: {column} must be a number above 0")
    try:
        date.fromisoformat(row["Checked on"])
    except ValueError:
        problems.append(f"{name}: Checked on must be a date YYYY-MM-DD")
    levels = _levels(row["Thinking levels"])
    unknown = [level for level in levels if level not in THINKING]
    if not levels or unknown:
        problems.append(f"{name}: Thinking levels must list words from {', '.join(THINKING)}; got {', '.join(unknown) or 'none'}")
    return problems


def _measure(
    name: str, label: str, row: dict[str, str], loop: dict[str, float], uses: list[Use],
    provider: str,
) -> list[str]:
    """Check the columns a step and a reviewer share."""
    problems = []
    if row["Tier"] in TIERS:
        if row["Thinking"] in THINKING:
            uses.append((f"{name}: {label}", provider, row["Tier"], row["Thinking"]))
        else:
            problems.append(f"{name}: {label}: Thinking {row['Thinking']} is not one of {', '.join(THINKING)}")
    else:
        problems.append(f"{name}: {label}: tier {row['Tier']} is not one of {', '.join(TIERS)}")
    for column in ("Context tokens", "Max output tokens"):
        if (_number(row[column]) or 0) <= 0:
            problems.append(f"{name}: {label}: {column} must be a number above 0")
    context, ceiling = _number(row["Context tokens"]), loop.get("context_ceiling_tokens")
    if context and ceiling and context > ceiling:
        problems.append(f"{name}: {label}: Context tokens {context:g} is above Loop context_ceiling_tokens {ceiling:g}")
    return problems


def _check_design(root: Path, path: Path) -> tuple[list[str], list[Use], list[str]]:
    name = path.relative_to(_ai_dir(root)).as_posix()
    text = path.read_text(encoding="utf-8", errors="replace")
    problems = [f"{name}: unfilled TODO"] if "TODO" in text else []
    sections = _sections(text)
    rows = _rows(sections.get("Loop", ""))
    provider = next((r[1] for r in rows if len(r) == 2 and r[0] == "provider"), "")
    if not provider:
        problems.append(f"{name}: Loop provider must name the provider, for example anthropic, openai or google")
    reviewers = _table(sections["Reviewers"], REVIEWER_COLUMNS) if "Reviewers" in sections else None
    if "Reviewers" in sections and not reviewers:
        problems.append(f"{name}: Reviewers table needs columns {' | '.join(REVIEWER_COLUMNS)} and one row")
    keys = LOOP_KEYS + (("max_review_rounds",) if "Reviewers" in sections else ())
    loop: dict[str, float] = {}
    for key in keys:
        value = next((_number(r[1]) for r in rows if len(r) == 2 and r[0] == key), None)
        if value is None or value <= 0:
            problems.append(f"{name}: Loop {key} must be a number above 0")
        else:
            loop[key] = value
    uses: list[Use] = []
    steps = _table(sections.get("Steps", ""), STEP_COLUMNS)
    if not steps:
        problems.append(f"{name}: Steps table needs columns {' | '.join(STEP_COLUMNS)} and one row")
    for step in steps or []:
        label = f"step {step['Step'] or '?'}"
        problems += _measure(name, label, step, loop, uses, provider)
        cost, cap = _number(step["Cost cap USD"]), loop.get("max_cost_usd")
        if (cost or 0) <= 0:
            problems.append(f"{name}: {label}: Cost cap USD must be a number above 0")
        elif cap and cost > cap:
            problems.append(f"{name}: {label}: Cost cap USD {cost:g} is above Loop max_cost_usd {cap:g}")
        threshold = _number(step["Pass at"])
        if threshold is None or not 0 < threshold <= 1:
            problems.append(f"{name}: {label}: Pass at must be above 0 and at most 1")
        eval_path = (root / step["Eval"]).resolve() if step["Eval"] else None
        if eval_path is None or not eval_path.is_file() or not eval_path.stat().st_size:
            problems.append(f"{name}: {label}: Eval file {step['Eval'] or '(none)'} is missing or empty")
    for reviewer in reviewers or []:
        problems += _measure(
            name, f"reviewer {reviewer['Reviewer'] or '?'}", reviewer, loop, uses, reviewer["Provider"] or provider
        )
    names = [r["Reviewer"] for r in reviewers or []]
    return problems, uses, names


def _read_ledger(path: Path) -> tuple[list[dict], list[str]]:
    records, problems = [], []
    for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError:
            problems.append(f"{path.name}: line {number} is not JSON")
            continue
        if isinstance(record, dict):
            records.append({**record, "_line": number})
        else:
            problems.append(f"{path.name}: line {number} is not an object")
    return records, problems


def _check_ledger(feature: str, path: Path, reviewers: list[str]) -> list[str]:
    name = f"{feature}/{path.name}"
    if not reviewers:
        return [f"{name}: a ledger exists but the design has no Reviewers section"]
    records, problems = _read_ledger(path)
    for record in records:
        where = f"{name}: line {record['_line']}"
        if record.get("reviewer") not in reviewers:
            problems.append(f"{where}: reviewer {record.get('reviewer')} is not in the Reviewers table")
        if not str(record.get("finding", "")).strip():
            problems.append(f"{where}: finding is empty")
        decision = record.get("decision")
        if decision not in DECISIONS:
            problems.append(f"{where}: decision {decision} is not one of {', '.join(DECISIONS)}")
        elif decision != "accept" and not str(record.get("reason", "")).strip():
            problems.append(f"{where}: a {decision} decision needs a reason")
    return problems


def review_stats(root: Path) -> dict[str, dict[str, dict[str, int]]]:
    """Per feature and reviewer: how many findings were accepted, partly taken, or rejected."""
    stats: dict[str, dict[str, dict[str, int]]] = {}
    for ledger in sorted(_ai_dir(root).glob("*/review-ledger.jsonl")):
        records, _ = _read_ledger(ledger)
        per = stats.setdefault(ledger.parent.name, {})
        for record in records:
            if record.get("decision") in DECISIONS and isinstance(record.get("reviewer"), str):
                counts = per.setdefault(record["reviewer"], dict.fromkeys(DECISIONS, 0))
                counts[record["decision"]] += 1
    return stats


def check(root: Path) -> list[str]:
    """Return one line per failed measurement."""
    designs = sorted(_ai_dir(root).glob("*/design.md"))
    if not designs:
        return ["No AI designs: run --init --feature <name>"]
    problems, models = _load_models(_ai_dir(root) / "models.md")
    checked: set[tuple[str, str]] = set()
    for design in designs:
        found, uses, reviewers = _check_design(root, design)
        problems += found
        for label, provider, tier, thinking in uses:
            row = models.get((provider, tier))
            if row is None:
                if provider:
                    problems.append(f"{label}: models.md has no row for provider {provider} tier {tier}")
                continue
            if (provider, tier) not in checked:
                checked.add((provider, tier))
                problems += _check_model_row(row)
            if thinking not in _levels(row["Thinking levels"]):
                problems.append(f"{label}: thinking {thinking} is not in the Thinking levels of {provider} {tier} ({row['Thinking levels']})")
        ledger = design.parent / "review-ledger.jsonl"
        if ledger.is_file():
            problems += _check_ledger(design.parent.name, ledger, reviewers)
    return problems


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
    emit({"ok": not problems, "created": created, "problems": problems, "review_stats": review_stats(root)})
    if args.check and problems:
        fail(f"{len(problems)} AI design problem(s)")


if __name__ == "__main__":
    main()
