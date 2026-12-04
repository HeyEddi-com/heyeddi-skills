#!/usr/bin/env python3
"""Wait for a PR's checks and hand back the result (read-only).

`gh pr checks` in watch mode only prints a table and ends when every check ends. This script ends
too: on the first failure, when every check passed, when no check ever registered, or at the
deadline. It always prints one JSON result, so the agent gets what it needs to act:

  green    exit 0  every check passed
  failed   exit 1  a check failed: names, links, and the tail of the failed Actions log
  pending  exit 2  deadline reached: which checks are still running or queued
  none     exit 4  no check registered within the grace period
  moved    exit 5  the PR head changed while waiting (a new push): rerun on the new head
  unreadable exit 3  gh could not be read three times in a row

Run it in the background; its output is the result.
"""
from __future__ import annotations

import argparse
import json
import re
import time
from pathlib import Path
from typing import Any

from _ci_temp import ci_temp_dir
from _skill_cli import EXIT_DEGRADED, emit, gh_status, resolve_project_root, run_command
from fetch_failing_checks import classify_rollup

EXIT = {"green": 0, "failed": 1, "pending": 2, "unreadable": EXIT_DEGRADED, "none": 4, "moved": 5}
JOB_URL = re.compile(r"/actions/runs/(\d+)")
LOG_LINES = 60
LOG_CHARS = 4000
MAX_LOGS = 3
MAX_READ_ERRORS = 3


def read_pr(root: Path, pr: int) -> dict[str, Any] | None:
    raw = run_command(["gh", "pr", "view", str(pr), "--json", "headRefOid,statusCheckRollup,state"], root, timeout=60)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def failed_log_tail(root: Path, url: str | None) -> str | None:
    match = JOB_URL.search(url or "")
    if not match:
        return None
    raw = run_command(["gh", "run", "view", match.group(1), "--log-failed"], root, timeout=120)
    if raw.startswith("[error]") or raw == "(success, no output)":
        return None
    return "\n".join(raw.splitlines()[-LOG_LINES:])[-LOG_CHARS:]


def judge(rollup: list[Any], *, fail_fast: bool) -> tuple[str | None, list[dict[str, Any]], list[str]]:
    """The outcome once it is known, else None (keep waiting)."""
    failing, pending = classify_rollup(rollup)
    if failing and (fail_fast or not pending):
        return "failed", failing, pending
    if not rollup:
        return None, failing, pending
    if not pending:
        return "green", failing, pending
    return None, failing, pending


def watch(
    root: Path,
    pr: int,
    *,
    timeout_s: int,
    interval_s: int,
    grace_s: int,
    fail_fast: bool = True,
    read=read_pr,
    sleep=time.sleep,
    clock=time.monotonic,
) -> dict[str, Any]:
    start = clock()
    head: str | None = None
    errors = 0
    failing: list[dict[str, Any]] = []
    pending: list[str] = []
    outcome = "pending"
    while True:
        data = read(root, pr)
        if data is None:
            errors += 1
            if errors >= MAX_READ_ERRORS:
                outcome = "unreadable"
                break
        else:
            errors = 0
            sha = str(data.get("headRefOid") or "")
            if head is None:
                head = sha
            elif sha and sha != head:
                outcome = "moved"
                head = sha
                break
            rollup = data.get("statusCheckRollup") or []
            known, failing, pending = judge(rollup, fail_fast=fail_fast)
            if known:
                outcome = known
                break
            if not rollup and clock() - start >= grace_s:
                outcome = "none"
                break
        if clock() - start >= timeout_s:
            outcome = "pending"
            break
        sleep(interval_s)

    for item in failing[:MAX_LOGS]:
        item["log_tail"] = failed_log_tail(root, item.get("detailsUrl"))
    result: dict[str, Any] = {
        "pr": pr,
        "outcome": outcome,
        "waited_seconds": int(clock() - start),
        "head_sha": head,
        "failing": failing,
        "pending": pending,
    }
    result["next"] = {
        "green": "Run pre_merge_gate.py --signoff.",
        "failed": "Read log_tail and the check links, fix the cause, commit, push, and run watch_checks again. A check with no log_tail (for example HeyEddi Reviewer) explains itself in the PR reviews and inline comments: read those. Stop after 3 tries on the same failure.",
        "pending": "Rerun a check that never started once (gh run rerun <run-id> --failed). If it is still pending, list the pending checks under Needs you.",
        "none": "CI is configured but no check registered: confirm the workflow triggers on this PR, then list it under Needs you.",
        "moved": "A new commit arrived while waiting. Run watch_checks again for the new head.",
        "unreadable": "gh could not read the PR. Use the GitHub MCP tool pull_request_read, or list it under Needs you.",
    }[outcome]
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Wait for PR checks and return the result")
    parser.add_argument("--pr", type=int, required=True)
    parser.add_argument("--project-root", default=None)
    parser.add_argument("--timeout", type=int, default=900, help="Seconds before it returns pending (default 900)")
    parser.add_argument("--interval", type=int, default=15, help="Seconds between reads (default 15)")
    parser.add_argument("--grace", type=int, default=120, help="Seconds to wait for a first check to register")
    parser.add_argument("--no-fail-fast", action="store_true", help="Wait for every check even after one fails")
    args = parser.parse_args()
    root = resolve_project_root(args.project_root)

    status = gh_status(root)
    if not status["ok"]:
        result = {"pr": args.pr, "outcome": "unreadable", "detail": status, "next": "Use the GitHub MCP tool pull_request_read."}
        emit(json.dumps(result, indent=2))
        raise SystemExit(EXIT_DEGRADED)

    result = watch(
        root,
        args.pr,
        timeout_s=args.timeout,
        interval_s=args.interval,
        grace_s=args.grace,
        fail_fast=not args.no_fail_fast,
    )
    out_path = ci_temp_dir(root, args.pr) / f"pr-{args.pr}-watch.json"
    out_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    result["path"] = str(out_path)
    emit(json.dumps(result, indent=2))
    raise SystemExit(EXIT[result["outcome"]])


if __name__ == "__main__":
    main()
