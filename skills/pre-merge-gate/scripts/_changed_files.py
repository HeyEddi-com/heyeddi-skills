"""What a PR or branch changes, and which Python can drive Playwright.

The gate judges prose and engineering findings only in these files, so a PR is not
blocked by problems it did not add. Repo-wide totals stay in the report as information.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

UI_SUFFIXES = frozenset(
    {".vue", ".css", ".scss", ".sass", ".less", ".html", ".svelte", ".jsx", ".tsx", ".dart"}
)
PLAYWRIGHT_ENV = "HEYEDDI_PLAYWRIGHT_PYTHON"


def _git(root: Path, *args: str) -> str | None:
    """Stdout of a git command, or None when it fails."""
    try:
        result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout if result.returncode == 0 else None


def _lines(text: str | None) -> list[str]:
    return [line.strip() for line in (text or "").splitlines() if line.strip()]


def _stack_branches(root: Path) -> list[str]:
    """`git.pr_base` then `git.default_branch` from .heyeddi/stack.json, when set."""
    try:
        git = json.loads((root / ".heyeddi" / "stack.json").read_text(encoding="utf-8")).get("git") or {}
    except (OSError, ValueError, AttributeError):
        return []
    return [str(git[key]) for key in ("pr_base", "default_branch") if isinstance(git.get(key), str) and git[key]]


def default_branch_ref(root: Path) -> str | None:
    """The branch PRs target: stack.json `git.pr_base` / `git.default_branch`, else
    `origin/HEAD`, else the first of origin/main, origin/master, main, master."""
    for branch in _stack_branches(root):
        for ref in (f"origin/{branch}", branch):
            if _git(root, "rev-parse", "--verify", "--quiet", ref) is not None:
                return ref
    head = _git(root, "symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD")
    if head and head.strip():
        return head.strip()
    for ref in ("origin/main", "origin/master", "main", "master"):
        if _git(root, "rev-parse", "--verify", "--quiet", ref) is not None:
            return ref
    return None


def _pr_names(root: Path, pr: int) -> list[str] | None:
    if not shutil.which("gh"):
        return None
    try:
        result = subprocess.run(
            ["gh", "pr", "diff", str(pr), "--name-only"], cwd=root, capture_output=True, text=True, timeout=120
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    return _lines(result.stdout) if result.returncode == 0 else None


def changed_files(root: Path, pr: int | None, base: str | None = None) -> tuple[list[str] | None, str]:
    """(project-relative POSIX paths, how they were found). None when git cannot tell.

    PR known: the PR's own file list. Otherwise: everything that differs from the merge
    base with `base`, or with the default branch when `base` is None (commits, uncommitted
    edits, untracked files). No usable base: uncommitted edits and untracked files only.
    """
    top = _git(root, "rev-parse", "--show-toplevel")
    if top is None:
        return None, "not a git repository"
    top_path = Path(top.strip()).resolve()

    names = _pr_names(root, pr) if pr else None
    how = f"PR #{pr} diff"
    if names is None:
        base = base or default_branch_ref(root)
        merge_base = _git(root, "merge-base", "HEAD", base) if base else None
        if merge_base:
            diff = _git(root, "diff", "--name-only", merge_base.strip())
            how = f"diff vs merge base with {base}"
        else:
            diff = _git(root, "diff", "--name-only", "HEAD")
            how = f"uncommitted changes (no merge base with {base})" if base else "uncommitted changes (no default branch)"
        if diff is None:
            return None, "git diff failed"
        untracked = _git(root, "ls-files", "--others", "--exclude-standard", "--full-name")
        names = _lines(diff) + _lines(untracked)

    project = root.resolve()
    relative: set[str] = set()
    for name in names:
        try:
            relative.add((top_path / name).relative_to(project).as_posix())
        except ValueError:
            continue  # outside the project root (monorepo sibling)
    return sorted(relative), how


def is_ui_file(path: str) -> bool:
    """True for files that change what a page looks like."""
    parts = Path(path).parts
    return Path(path).suffix.lower() in UI_SUFFIXES or "src" in parts[:2]


def _playwright_executable(python: str, root: Path) -> str | None:
    """The real interpreter path when `python` can import Playwright, else None.

    Runs in the project folder, so a pyenv shim picks the project's version, and returns
    `sys.executable` so the audit later runs that same interpreter from any folder.
    """
    probe = "import sys, playwright.sync_api; print(sys.executable)"
    try:
        result = subprocess.run([python, "-c", probe], cwd=root, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None
    lines = result.stdout.strip().splitlines()
    return lines[-1] if result.returncode == 0 and lines else None


def _poetry_python(root: Path) -> str | None:
    """The project's Poetry environment, when the project uses Poetry."""
    if not (root / "poetry.lock").is_file() or not shutil.which("poetry"):
        return None
    try:
        result = subprocess.run(
            ["poetry", "env", "info", "-p"], cwd=root, capture_output=True, text=True, timeout=60
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    env = result.stdout.strip()
    return str(Path(env) / "bin" / "python") if result.returncode == 0 and env else None


def playwright_python(root: Path) -> str | None:
    """First interpreter that can import Playwright.

    Order: $HEYEDDI_PLAYWRIGHT_PYTHON, the interpreter running the gate, the project's
    .venv, the project's Poetry environment, then `python3` and `python` on PATH.
    """
    candidates = [
        os.environ.get(PLAYWRIGHT_ENV),
        sys.executable,
        str(root / ".venv" / "bin" / "python"),
        _poetry_python(root),
        shutil.which("python3"),
        shutil.which("python"),
    ]
    seen: set[str] = set()
    for python in candidates:
        if not python or python in seen or not Path(python).is_file():
            continue
        seen.add(python)
        found = _playwright_executable(python, root)
        if found:
            return found
    return None
