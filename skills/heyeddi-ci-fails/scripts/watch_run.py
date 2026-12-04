#!/usr/bin/env python3
"""Wait for one GitHub Actions workflow run on a commit and return the result (read-only).

Use it after a merge: the Release workflow runs on the merge commit and publishes the tag.
`watch_checks` covers a PR's checks; this covers a named workflow on a commit.

  green      exit 0  the run succeeded (with --tag: the release exists)
  failed     exit 1  the run failed: link and the tail of the failed log (or the tag is missing)
  pending    exit 2  deadline reached: the run is still queued or running
  unreadable exit 3  gh could not be read three times in a row
  none       exit 4  no run for that workflow on that commit within the grace period

Usage: watch_run.py --workflow release.yml --sha <commit> [--tag vX.Y.Z]
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

from _skill_cli import EXIT_DEGRADED, emit, gh_status, resolve_project_root, run_command
from watch_checks import EXIT, MAX_READ_ERRORS, failed_log_tail

NEXT = {
    "green": "Done: the workflow finished.",
    "failed": "Read log_tail and the run link, fix the cause on a new branch, and open a PR. Do not rerun a failed release.",
    "pending": "Still running at the deadline. List the run link under Needs you.",
    "none": "No run started for this commit. Confirm the workflow triggers on this branch, then list it under Needs you.",
    "unreadable": "gh could not read the runs. Use the GitHub MCP tools, or list it under Needs you.",
}


def read_runs(root: Path, workflow: str, sha: str) -> list[dict[str, Any]] | None:
    raw = run_command(
        ["gh", "run", "list", "--workflow", workflow, "--commit", sha, "--json", "databaseId,status,conclusion,url,displayTitle"],
        root,
        timeout=60,
    )
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, list) else None


def read_tag(root: Path, tag: str) -> str | None:
    raw = run_command(["gh", "release", "view", tag, "--json", "url"], root, timeout=60)
    try:
        return str(json.loads(raw).get("url") or "") or None
    except (json.JSONDecodeError, AttributeError):
        return None


def watch(
    root: Path,
    workflow: str,
    sha: str,
    *,
    tag: str | None = None,
    timeout_s: int,
    interval_s: int,
    grace_s: int,
    read=read_runs,
    tag_url=read_tag,
    sleep=time.sleep,
    clock=time.monotonic,
) -> dict[str, Any]:
    start = clock()
    errors = 0
    run: dict[str, Any] | None = None
    outcome = "pending"
    while True:
        runs = read(root, workflow, sha)
        if runs is None:
            errors += 1
            if errors >= MAX_READ_ERRORS:
                outcome = "unreadable"
                break
        else:
            errors = 0
            run = runs[0] if runs else None
            if run and str(run.get("status")).lower() == "completed":
                outcome = "green" if str(run.get("conclusion")).lower() == "success" else "failed"
                break
            if not run and clock() - start >= grace_s:
                outcome = "none"
                break
        if clock() - start >= timeout_s:
            break
        sleep(interval_s)

    result: dict[str, Any] = {
        "workflow": workflow,
        "sha": sha,
        "outcome": outcome,
        "waited_seconds": int(clock() - start),
        "run": run,
    }
    if outcome == "failed" and run:
        result["log_tail"] = failed_log_tail(root, run.get("url"))
    if outcome == "green" and tag:
        url = tag_url(root, tag)
        result["release"] = {"tag": tag, "url": url}
        if not url:
            result["outcome"] = "failed"
            result["log_tail"] = f"The run succeeded but release {tag} does not exist."
    result["next"] = NEXT[result["outcome"]]
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Wait for a workflow run on a commit and return the result")
    parser.add_argument("--workflow", required=True, help="Workflow file name, e.g. release.yml")
    parser.add_argument("--sha", required=True, help="Commit the run is for (a merge commit after a merge)")
    parser.add_argument("--tag", default=None, help="Also require this release tag to exist on success")
    parser.add_argument("--project-root", default=None)
    parser.add_argument("--timeout", type=int, default=900)
    parser.add_argument("--interval", type=int, default=15)
    parser.add_argument("--grace", type=int, default=120, help="Seconds to wait for the run to appear")
    args = parser.parse_args()
    root = resolve_project_root(args.project_root)

    status = gh_status(root)
    if not status["ok"]:
        emit(json.dumps({"workflow": args.workflow, "outcome": "unreadable", "detail": status, "next": NEXT["unreadable"]}, indent=2))
        raise SystemExit(EXIT_DEGRADED)
    result = watch(
        root, args.workflow, args.sha, tag=args.tag, timeout_s=args.timeout, interval_s=args.interval, grace_s=args.grace
    )
    emit(json.dumps(result, indent=2))
    raise SystemExit(EXIT[result["outcome"]])


if __name__ == "__main__":
    main()
