"""Verify `.heyeddi/stack.json`: required setup keys present, every value valid.

  verify_setup.py --check              required keys + every key in stack.json (exit 1 on missing or invalid)
  verify_setup.py --skill pre-merge-gate   the keys that skill reads, with value and source
  verify_setup.py --all                every key in stack.json, with value and source
"""
from __future__ import annotations

import argparse
from pathlib import Path

from _skill_cli import emit, fail, resolve_project_root
from _skill_settings import check_all, resolve, skill_keys
from _stack_schema import REQUIRED_PATHS, missing_paths
from load_setup import communication, load_stack, stack_path, worktrees

SKILLS_DIR = Path(__file__).resolve().parents[2]


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify stack.json setup completeness and values")
    parser.add_argument("--project-root", default=".")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit 1 when required keys are missing or any value is invalid",
    )
    parser.add_argument("--skill", default=None, help="Show the settings one installed skill reads")
    parser.add_argument("--all", action="store_true", help="Show every key in stack.json with its source")
    args = parser.parse_args()
    root = resolve_project_root(args.project_root)
    if args.skill:
        skill_dir = SKILLS_DIR / args.skill
        if not (skill_dir / "manifest.json").is_file():
            fail(f"no installed skill named {args.skill} in {SKILLS_DIR}")
        out = {"skill": args.skill, **resolve(root, skill_keys(skill_dir))}
        emit(out)
        if args.check and out["invalid"]:
            fail("invalid settings: " + "; ".join(out["invalid"]))
        return
    data = load_stack(root)
    missing = missing_paths(data)
    checked = check_all(root)
    payload = {
        "path": str(stack_path(root)),
        "exists": stack_path(root).is_file(),
        "complete": len(missing) == 0,
        "missing": missing,
        "invalid": checked["invalid"],
        "unknown": checked["unknown"],
        "required": list(REQUIRED_PATHS),
        "communication": communication(data),
        "worktrees": worktrees(root, data),
    }
    if args.all:
        payload["settings"] = checked["settings"]
    emit(payload)
    if args.check and (missing or checked["invalid"]):
        problems = [f"missing {', '.join(missing)}"] if missing else []
        problems += checked["invalid"]
        fail("setup incomplete or invalid: " + "; ".join(problems))


if __name__ == "__main__":
    main()
