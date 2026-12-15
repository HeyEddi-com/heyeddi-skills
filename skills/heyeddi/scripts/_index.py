"""What `.heyeddi/stack.json` says about running, testing and finding things, and what it still lacks.

One place for the checks, so `skill_packages.py check`, `docs_sync.py check` and the session brief agree.
Values only: a map path exists and holds something, a key is set. Nothing here reads prose.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any


def gaps(stack: dict[str, Any]) -> list[str]:
    """What an agent cannot learn from stack.json yet. Each gap names the key that fills it."""
    out = []
    if not (stack.get("project") or {}).get("about"):
        out.append("project.about (one line: what this project is)")
    if not (stack.get("testing") or {}).get("layers"):
        out.append("testing.layers (the command per test layer)")
    if not stack.get("commands"):
        out.append("commands (install, dev, build, lint)")
    if "architecture" not in (stack.get("map") or {}):
        out.append("map.architecture (the file that says how the parts fit; write it from the real code)")
    return out


def problems(root: Path, stack: dict[str, Any]) -> list[str]:
    """map entries that point at nothing, outside the repo, or at an empty file."""
    out = []
    base = root.resolve()
    for name, row in (stack.get("map") or {}).items():
        if "path" not in row:  # a url entry: the settings check validates it, nothing on disk to look at
            continue
        target = (root / row["path"]).resolve()
        if not target.is_relative_to(base) or not target.exists():
            out.append(f"map.{name}.path {row['path']} does not exist: fix the path or remove the entry")
        elif target.is_file() and target.stat().st_size == 0:
            out.append(f"map.{name}.path {row['path']} is empty: write it or remove the entry")
    return out
