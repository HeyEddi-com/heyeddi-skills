"""Write / merge preference answers into `.heyeddi/stack.json`."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any

from _skill_cli import emit, fail, resolve_project_root
from _stack_schema import (
    PERSONAL_KEYS,
    apply_answers,
    deep_merge,
    detected_defaults,
    ensure_prefs_defaults,
    load_personal_prefs,
    missing_paths,
    personal_prefs_path,
    set_path,
    stamp_setup,
    validate_value,
)
from _skill_settings import KEYS, LEGACY, leaves, get_path
from load_setup import load_stack, stack_path


def _parse_json(raw: str) -> dict[str, Any]:
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        fail(f"invalid --json: {exc}")
    if not isinstance(data, dict):
        fail("--json must be a JSON object")
    return data


_TRUNK_NAMES = ("main", "master", "trunk")


def _git_lines(root: Path, *args: str) -> list[str]:
    try:
        out = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, timeout=5, check=False)
    except (OSError, subprocess.SubprocessError):
        return []
    return out.stdout.split() if out.returncode == 0 else []


def _git_default_branch(root: Path) -> str:
    """origin/HEAD, else a trunk name that exists, else the only branch, else main.

    This becomes the production branch, so it is never just the branch checked
    out: setup often runs from a feature branch.
    """
    head = _git_lines(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    if head:
        return head[0].removeprefix("origin/")
    local = _git_lines(root, "for-each-ref", "--format=%(refname:short)", "refs/heads")
    remote = _git_lines(root, "for-each-ref", "--format=%(refname:short)", "refs/remotes/origin")
    known = {*local, *(name.removeprefix("origin/") for name in remote)}
    for name in _TRUNK_NAMES:
        if name in known:
            return name
    if not known:  # a new repo with no commit yet
        unborn = _git_lines(root, "symbolic-ref", "--short", "HEAD")
        return unborn[0] if unborn else "main"
    return local[0] if len(local) == 1 and not remote else "main"


def invalid_values(stack: dict[str, Any]) -> list[str]:
    """Every registered or legacy key in `stack` with a bad value. Every write path runs this."""
    out = []
    for key in leaves(stack):
        if key in KEYS or key in LEGACY:
            problem = validate_value(key, get_path(stack, key))
            if problem:
                out.append(problem)
    return out


def write_personal(answers: dict[str, Any], *, dry_run: bool) -> None:
    prefs = load_personal_prefs()
    for key, value in answers.items():
        if key not in PERSONAL_KEYS:
            fail(f"{key} is per project; personal prefs take only {', '.join(PERSONAL_KEYS)}")
        err = validate_value(key, value)
        if err:
            fail(err)
        set_path(prefs, key, value)
    path = personal_prefs_path()
    if not dry_run:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(prefs, indent=2) + "\n", encoding="utf-8")
    emit({"written": None if dry_run else str(path), "dry_run": dry_run, "personal": prefs})


def main() -> None:
    parser = argparse.ArgumentParser(description="Write setup answers into stack.json")
    parser.add_argument("--project-root", default=".")
    parser.add_argument(
        "--defaults",
        action="store_true",
        help="Fill only missing prefs from the repo (trunk on the default branch, balanced agent preset). No questions.",
    )
    parser.add_argument(
        "--json",
        default=None,
        help='Answers object, e.g. \'{"git.preset":"main_staging_dev","git.custom_workflow":null}\'',
    )
    parser.add_argument(
        "--answers",
        action="store_true",
        help="Treat --json as flat question-id answers",
    )
    parser.add_argument(
        "--merge-stack",
        action="store_true",
        help="Treat --json as a nested stack.json patch (deep merge)",
    )
    parser.add_argument(
        "--personal",
        action="store_true",
        help="Write --json into ~/.heyeddi/preferences.json, the default for every project (person keys: communication.mode, git.worktree_root)",
    )
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    root = resolve_project_root(args.project_root)
    if args.json is None and not args.defaults:
        fail("pass --json or --defaults")
    if args.personal:
        write_personal(_parse_json(args.json or "{}"), dry_run=args.dry_run)
        return
    current = load_stack(root)
    if args.defaults:
        filled = deep_merge(detected_defaults(_git_default_branch(root)), current)
        args.json = json.dumps(filled)
        args.merge_stack = True
    patch = _parse_json(args.json)

    nested_keys = {"git", "agent", "setup", "design", "communication", "backlog", "docs", "frontend", "backends", "targets", "ai"}
    answer_like = bool(patch) and all(
        isinstance(k, str)
        and (
            k
            in {
                "git.preset",
                "git.custom_workflow",
                "git.worktrees",
                "git.pr_base",
                "git.default_branch",
                "agent.commit",
                "agent.push",
                "preset",
                "custom_workflow",
            }
            or k.startswith("git.")
            or k.startswith("agent.")
            or k.startswith(("design.", "backlog.", "docs.", "communication."))
        )
        for k in patch
    )
    if args.merge_stack:
        use_merge = True
    elif args.answers or answer_like:
        use_merge = False
    else:
        use_merge = any(
            k in nested_keys and isinstance(patch.get(k), (dict, list)) for k in patch
        )

    try:
        if use_merge:
            updated = deep_merge(current, patch)
        else:
            updated = apply_answers(current, patch)
        updated = ensure_prefs_defaults(updated)
        updated = stamp_setup(updated)
    except ValueError as exc:
        fail(str(exc))
    problems = invalid_values(updated)
    if problems:
        fail("refusing to write invalid settings: " + "; ".join(problems))

    path = stack_path(root)
    missing = missing_paths(updated)
    if args.dry_run:
        emit(
            {
                "dry_run": True,
                "path": str(path),
                "complete": len(missing) == 0,
                "missing": missing,
                "stack": updated,
            }
        )
        return

    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(updated, indent=2) + "\n", encoding="utf-8")
    emit(
        {
            "written": str(path),
            "complete": len(missing) == 0,
            "missing": missing,
            "stack": updated,
        }
    )


if __name__ == "__main__":
    main()
