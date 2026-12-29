#!/usr/bin/env python3
"""Wait for a PR's checks and hand back the result (read-only).

`gh pr checks` in watch mode only prints a table and ends when every check ends. This script ends
too: on the first failure, when every check passed, when no check ever registered, or at the
deadline. It always prints one JSON result, so the agent gets what it needs to act:

  green    exit 0  every check passed
  failed   exit 1  a check failed: names, links, and the tail of the failed Actions log
  pending  exit 2  deadline reached: which checks are still running or queued
  none     exit 4  no check registered within the grace period (or no GitHub Actions job, in a
                   repo with active workflows, or the PR head never reached the local commit)
  moved    exit 5  the PR head changed while waiting (a new push): rerun on the new head
  unreadable exit 3  gh could not be read three times in a row

Two guards keep it from judging too early:
- Right after a push, `gh pr view` can still report the previous commit. When run in the PR
  branch's checkout, it waits until the PR head equals the local HEAD.
- External checks such as "HeyEddi Actions runners" can finish before GitHub Actions creates its
  jobs. In a repo with active workflows it is not green until an Actions job exists.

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
    fields = "headRefOid,headRefName,statusCheckRollup,state"
    raw = run_command(["gh", "pr", "view", str(pr), "--json", fields], root, timeout=60)
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None


def local_head(root: Path, branch: str) -> str | None:
    """HEAD of the checkout when it is on the PR's branch, else None (then the guard is off)."""
    current = run_command(["git", "branch", "--show-current"], root, timeout=30)
    if not branch or current != branch:
        return None
    sha = run_command(["git", "rev-parse", "HEAD"], root, timeout=30)
    return sha if re.fullmatch(r"[0-9a-f]{40}", sha) else None


def repo_has_workflows(root: Path) -> bool:
    """Active GitHub Actions workflows in the PR's repo. Unknown counts as yes (never an early green)."""
    jq = '[.workflows[] | select(.state == "active")] | length'
    raw = run_command(["gh", "api", "repos/{owner}/{repo}/actions/workflows", "--jq", jq], root, timeout=60)
    return not raw.isdigit() or int(raw) > 0


def has_actions_job(rollup: list[Any]) -> bool:
    """A check run created by a GitHub Actions workflow (other apps leave workflowName empty)."""
    return any(
        isinstance(item, dict) and item.get("__typename", "CheckRun") == "CheckRun" and item.get("workflowName")
        for item in rollup
    )


def failed_log_tail(root: Path, url: str | None) -> str | None:
    match = JOB_URL.search(url or "")
    if not match:
        return None
    raw = run_command(["gh", "run", "view", match.group(1), "--log-failed"], root, timeout=120)
    if raw.startswith("[error]") or raw == "(success, no output)":
        return None
    return "\n".join(raw.splitlines()[-LOG_LINES:])[-LOG_CHARS:]


def judge(
    rollup: list[Any], *, fail_fast: bool, require_actions: bool = False
) -> tuple[str | None, list[dict[str, Any]], list[str]]:
    """The outcome once it is known, else None (keep waiting).

    require_actions: the repo has active workflows, so green also needs a GitHub Actions job.
    """
    failing, pending = classify_rollup(rollup)
    if failing and (fail_fast or not pending):
        return "failed", failing, pending
    if not rollup:
        return None, failing, pending
    if not pending and (not require_actions or has_actions_job(rollup)):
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
    local=local_head,
    workflows=repo_has_workflows,
    sleep=time.sleep,
    clock=time.monotonic,
) -> dict[str, Any]:
    start = clock()
    head: str | None = None
    errors = 0
    failing: list[dict[str, Any]] = []
    pending: list[str] = []
    outcome = "pending"
    local_sha: str | None = None
    local_read = False
    has_workflows: bool | None = None
    detail: str | None = None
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
            if not local_read:
                local_sha, local_read = local(root, str(data.get("headRefName") or "")), True
            if head is None and local_sha and sha != local_sha:
                # Post-push race: the PR still shows the previous commit. Judge nothing yet.
                detail = f"the PR head {sha[:12]} is not the local commit {local_sha[:12]}: push it, then rerun"
                rollup = []
            else:
                detail = None
                if head is None:
                    head = sha
                elif sha and sha != head:
                    outcome = "moved"
                    head = sha
                    break
                rollup = data.get("statusCheckRollup") or []
            require_actions = False
            if rollup and not has_actions_job(rollup):
                if has_workflows is None:
                    has_workflows = workflows(root)
                require_actions = has_workflows
            known, failing, pending = judge(rollup, fail_fast=fail_fast, require_actions=require_actions)
            if known:
                outcome = known
                break
            waiting_for_actions = require_actions and not pending
            if waiting_for_actions:
                detail = "the repo has active workflows but no GitHub Actions job registered for this head"
            if (not rollup or waiting_for_actions) and clock() - start >= grace_s:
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
    if detail and outcome in {"none", "pending"}:
        result["detail"] = detail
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
