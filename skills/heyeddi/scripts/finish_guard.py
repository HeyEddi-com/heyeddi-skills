#!/usr/bin/env python3
"""Claude Code Stop hook: a turn may not end while this session's own work is unfinished.

It measures state, never words. For every worktree of the current repository
whose session marker names this session as owner, it checks:

- uncommitted changes (``git status --porcelain``)
- commits that are not pushed (no upstream, or ahead of it)
- no passing ``pre-merge-gate --signoff`` at the current HEAD: the gate writes
  ``heyeddi-signoff.json`` (the HEAD it passed on) next to the session marker

A worktree whose HEAD is already on another remote branch (merged) is done.
It blocks once and sends the agent back to work. If the agent stops again
(``stop_hook_active``), the stop goes through, so a real question (a production
merge, a login) still reaches the user. Installed by ``worktree_guard.py --install``.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

SIGNOFF_NAME = "heyeddi-signoff.json"
MARKER_NAME = "heyeddi-session.json"

REASON = (
    "Your own work is not finished: {items}. Do it now, do not list it. "
    "Commit and push, run audit_engineering --check, estimate_change_cost and "
    "pre-merge-gate --signoff, and wait for CI with watch_checks in the background. A long test run is "
    "not a reason to stop: run it in the background through bounded_run and read its result. Stop only for what check_permission "
    "marks ask or deny, or a login you do not have."
)


def _git(path: Path, *args: str) -> tuple[int, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    try:
        proc = subprocess.run(
            ["git", "-C", str(path), *args], capture_output=True, text=True, timeout=10, env=env
        )
    except (OSError, subprocess.TimeoutExpired):
        return 1, ""
    return proc.returncode, proc.stdout.strip()


def _worktrees(repo: Path) -> list[Path]:
    code, out = _git(repo, "worktree", "list", "--porcelain")
    if code:
        return []
    return [Path(line[9:]) for line in out.splitlines() if line.startswith("worktree ")]


def _read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _merged(wt: Path, head: str) -> bool:
    """HEAD is already on a remote branch other than its own upstream."""
    _, upstream = _git(wt, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    _, branches = _git(wt, "branch", "-r", "--contains", head, "--format=%(refname:short)")
    return any(b and b != upstream and not b.endswith("/HEAD") for b in branches.splitlines())


def unfinished(wt: Path) -> list[str]:
    """What this worktree still needs, measured from git and the gate stamp."""
    code, head = _git(wt, "rev-parse", "HEAD")
    if code or not head:
        return []
    name = wt.name
    _, dirty = _git(wt, "status", "--porcelain")
    if dirty:
        return [f"{name}: uncommitted changes"]
    if _merged(wt, head):
        return []
    items: list[str] = []
    code, ahead = _git(wt, "rev-list", "--count", "@{u}..HEAD")
    if code:
        items.append(f"{name}: branch not pushed")
    elif ahead != "0":
        items.append(f"{name}: {ahead} commit(s) not pushed")
    _, git_dir = _git(wt, "rev-parse", "--absolute-git-dir")
    stamp = _read_json(Path(git_dir) / SIGNOFF_NAME) if git_dir else {}
    if stamp.get("head") != head:
        items.append(f"{name}: pre-merge-gate --signoff has not passed on {head[:7]}")
    return items


def owned_worktrees(repo: Path, session: str) -> list[Path]:
    owned = []
    for wt in _worktrees(repo):
        _, git_dir = _git(wt, "rev-parse", "--absolute-git-dir")
        if git_dir and _read_json(Path(git_dir) / MARKER_NAME).get("owner") == session:
            owned.append(wt)
    return owned


def decide(event: dict) -> str:
    """The reason to keep working, or "" to let the turn end."""
    if event.get("stop_hook_active"):
        return ""
    session = str(event.get("session_id") or "")
    if not session:
        return ""
    repo = Path(str(event.get("cwd") or os.getcwd()))
    items = [item for wt in owned_worktrees(repo, session) for item in unfinished(wt)]
    return REASON.format(items="; ".join(items)) if items else ""


if __name__ == "__main__":
    reason = decide(json.load(sys.stdin))
    if reason:
        json.dump({"decision": "block", "reason": reason}, sys.stdout)
