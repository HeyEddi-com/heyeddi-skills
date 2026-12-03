#!/usr/bin/env python3
"""Plan gate: engineering docs ready, plus the checklist the agent answers for its plan (always-on).

The script never scans plan text for words. Whether a plan is over-built, polls for
work, or moves the bill is a judgment the agent makes from the checklist; the
cost estimate measures real values in the diff (estimate_change_cost.py).
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from _heyeddi_paths import engineering_docs_dir
from _skill_cli import emit, fail, resolve_project_root

REQUIRED_DOCS = ("architecture.md", "reuse-catalog.md", "decisions.md")

def _docs_status(root: Path) -> list[dict]:
    eng = engineering_docs_dir(root)
    findings: list[dict] = []
    for name in REQUIRED_DOCS:
        path = eng / name
        if not path.is_file():
            findings.append(
                {
                    "principle": "Documentation",
                    "severity": "error",
                    "file": f".heyeddi/docs/engineering/{name}",
                    "message": "Missing: run init_engineering_docs.py before implementing",
                }
            )
        elif path.stat().st_size < 100:
            findings.append(
                {
                    "principle": "Documentation",
                    "severity": "warn",
                    "file": f".heyeddi/docs/engineering/{name}",
                    "message": "Stub doc: expand before large features",
                }
            )
    return findings


def check_engineering_plan(root: Path, plan_text: str | None, plan_label: str) -> dict:
    findings = _docs_status(root)
    checklist = [
        "Read .heyeddi/docs/engineering/reuse-catalog.md",
        "Prefer extend existing modules over new abstractions",
        "Keep views/routers thin; services/composables hold logic",
        "Does the change move the bill? Yes when it adds CPU, memory, or instances, turns off scale to "
        "zero, adds a managed service (database, cache, NAT, load balancer, GPU), adds model calls, "
        "reads or writes far more per request or per second, or adds schedules, polling, or bigger CI "
        "runners. Then state $/month and the cheaper option. Otherwise say nothing about cost",
        "Timed or background work: follow reference/event-driven-work.md (wake-up at due time, "
        "live rows only, bounded backstop)",
        "After edits: audit_engineering.py --check (errors fail; warns advisory)",
        "Cost estimate: pre-merge-gate runs estimate_change_cost.py; it stays silent unless the diff moves spend",
    ]
    if plan_text is not None:
        checklist.insert(0, f"Review {plan_label} against KISS / YAGNI / DRY / SOLID yourself: no script reads it")

    errors = [f for f in findings if f["severity"] == "error"]
    warns = [f for f in findings if f["severity"] == "warn"]
    return {
        "ok": not errors,
        "finding_count": len(findings),
        "error_count": len(errors),
        "warn_count": len(warns),
        "findings": findings,
        "checklist": checklist,
        "always_on": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Engineering plan gate (always-on)")
    parser.add_argument("--project-root", default=None)
    parser.add_argument("--plan-file", default=None, help="Plan file named in the checklist; not scanned")
    parser.add_argument("--plan-text", default=None, help="Plan text (alt to --plan-file); not scanned")
    parser.add_argument("--check", action="store_true", help="Exit 1 on error-severity findings")
    args = parser.parse_args()
    root = resolve_project_root(args.project_root)

    plan_text: str | None = None
    plan_label = "(no plan file)"
    if args.plan_file:
        path = Path(args.plan_file)
        if not path.is_file():
            fail(f"Plan file not found: {args.plan_file}")
        plan_text = path.read_text(encoding="utf-8", errors="replace")
        plan_label = str(path)
    elif args.plan_text is not None:
        plan_text = args.plan_text
        plan_label = "(plan-text)"

    result = check_engineering_plan(root, plan_text, plan_label)
    emit(json.dumps(result, indent=2))
    if args.check and not result.get("ok"):
        fail("Engineering plan gate failed: see findings")


if __name__ == "__main__":
    main()
