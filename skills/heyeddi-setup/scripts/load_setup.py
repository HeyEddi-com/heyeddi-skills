"""Load `.heyeddi/stack.json` and report missing required setup keys."""
from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any

from _skill_cli import emit, fail, resolve_project_root
from _skill_settings import find_stack
from _stack_schema import (
    get_path,
    load_personal_prefs,
    missing_paths,
    personal_prefs_path,
    questions_with_state,
    resolve_communication_mode,
    resolve_worktree_root,
)


def stack_path(root: Path) -> Path:
    """The stack.json in use: nearest walking up, else the main checkout's; a new one goes at the root."""
    return find_stack(root) or root / ".heyeddi" / "stack.json"


def load_stack(root: Path) -> dict[str, Any]:
    path = stack_path(root)
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        fail(f"invalid stack.json: {exc}")
    if not isinstance(data, dict):
        fail("stack.json must be a JSON object")
    return data


def communication(data: dict[str, Any]) -> dict[str, str]:
    mode, source = resolve_communication_mode(data, load_personal_prefs())
    return {"mode": mode, "source": source}


def worktrees(root: Path, data: dict[str, Any]) -> dict[str, Any]:
    """Where this repo's worktrees go, so no agent has to guess or hunt for it."""
    base, source = resolve_worktree_root(data, load_personal_prefs())
    folder = Path(base).expanduser()
    main = main_checkout(root)
    if not folder.is_absolute():
        folder = main / folder
    return {
        "enabled": get_path(data, "git.worktrees") is True,
        "root": str(folder.resolve()),
        "source": source,
        "pattern": str(folder.resolve() / main.name / "<topic>"),
        "config": [str(stack_path(main)), str(personal_prefs_path())],
    }


def main_checkout(root: Path) -> Path:
    """The main working tree, also when the session runs inside a linked worktree."""
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--path-format=absolute", "--git-common-dir"],
            capture_output=True, text=True, timeout=5, check=True,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return root
    common = Path(out)
    return common.parent if common.name == ".git" else root


def main() -> None:
    parser = argparse.ArgumentParser(description="Load stack.json setup status")
    parser.add_argument("--project-root", default=".")
    args = parser.parse_args()
    root = resolve_project_root(args.project_root)
    data = load_stack(root)
    missing = missing_paths(data)
    emit(
        {
            "path": str(stack_path(root)),
            "exists": stack_path(root).is_file(),
            "complete": len(missing) == 0,
            "missing": missing,
            "stack": data,
            "communication": communication(data),
            "worktrees": worktrees(root, data),
            "questions_pending": questions_with_state(data, missing_only=True),
        }
    )


if __name__ == "__main__":
    main()
