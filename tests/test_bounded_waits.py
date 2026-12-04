"""Every `gh pr checks --watch` the skills tell an agent to run has a deadline and stops on failure."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WATCH = re.compile(r"gh pr checks\b[^\n`]*--watch")
BOUNDED = re.compile(r"timeout \d+ gh pr checks\b[^\n`]*--watch[^\n`]*--fail-fast")
SUFFIXES = {".md", ".py", ".sh", ".json", ".yml", ".yaml"}
SKIP_DIRS = {"node_modules", ".git", "tests", "docs/research"}


def _files() -> list[Path]:
    out = []
    for path in list((ROOT / "skills").rglob("*")) + list((ROOT / "docs").glob("*.md")):
        rel = path.relative_to(ROOT).as_posix()
        if path.is_file() and path.suffix in SUFFIXES and not any(s in rel for s in SKIP_DIRS):
            out.append(path)
    return out


def test_every_watch_has_a_deadline_and_fail_fast() -> None:
    bad = []
    for path in _files():
        for n, line in enumerate(path.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if WATCH.search(line) and not BOUNDED.search(line):
                bad.append(f"{path.relative_to(ROOT)}:{n}: {line.strip()[:100]}")
    assert not bad, "unbounded gh pr checks --watch:\n" + "\n".join(bad)


def test_the_rule_exists_and_names_the_exit_codes() -> None:
    text = (ROOT / "skills/heyeddi/reference/bounded-waits.md").read_text(encoding="utf-8")
    for needed in ("watch_checks --pr <N>", "timeout 900 gh pr checks <N> --watch --fail-fast", "124", "Needs you", "3 tries"):
        assert needed in text, needed


def test_run_tests_has_no_watch_mode() -> None:
    assert "--watch" not in (ROOT / "skills/project-engineering/scripts/run_tests.py").read_text(encoding="utf-8")
