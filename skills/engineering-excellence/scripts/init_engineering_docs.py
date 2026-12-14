#!/usr/bin/env python3
"""Write the cost budget (`.heyeddi/docs/engineering/budget.json`). It writes no prose doc: a template holds no facts.

Architecture is whatever `map.architecture` in stack.json points to, written from the real code.
decisions.md is created by append_decision.py with its first entry.
"""
from __future__ import annotations

import argparse
from pathlib import Path

from _heyeddi_paths import engineering_docs_dir, heyeddi_dir
from _skill_cli import emit, fail, resolve_project_root

BUDGET = """{
  "currency": "USD",
  "change_warn_monthly": 25,
  "change_error_monthly": 200,
  "monthly_limit": null,
  "current_monthly": null,
  "firestore_reads_per_day_limit": 1000000,
  "assumptions": {
    "llm_calls_per_month": 10000,
    "llm_input_tokens": 2000,
    "llm_output_tokens": 500,
    "ci_runs_per_month": 200,
    "ci_minutes_per_run": 5,
    "concurrent_clients": 50,
    "firestore_sessions_per_day": 200,
    "firestore_docs_per_query": 1000,
    "firestore_doc_changes_per_day": 5000,
    "firestore_loop_iterations": 20,
    "firestore_reads_per_day_warn": 100000
  },
  "rates": {}
}
"""

def main() -> None:
    parser = argparse.ArgumentParser(description="Write the engineering cost budget")
    parser.add_argument("--project-root", default=None)
    args = parser.parse_args()
    root = resolve_project_root(args.project_root)
    heyeddi_dir(root).mkdir(parents=True, exist_ok=True)
    eng = engineering_docs_dir(root)
    eng.mkdir(parents=True, exist_ok=True)

    created: list[str] = []
    budget = eng / "budget.json"
    if not budget.is_file():
        budget.write_text(BUDGET, encoding="utf-8")
        created.append(str(budget.relative_to(root)))

    emit({"ok": True, "created_or_updated": created, "engineering_dir": str(eng.relative_to(root))})


if __name__ == "__main__":
    main()
