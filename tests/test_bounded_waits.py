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


RETRY = re.compile(r"(?i)\b(re-?run|repeat|implement)\b[^\n]*\buntil\b")


def test_every_retry_loop_has_a_cap_or_links_the_rule() -> None:
    bad = []
    for path in (ROOT / "skills").glob("*/SKILL.md"):
        text = path.read_text(encoding="utf-8")
        for n, line in enumerate(text.splitlines(), 1):
            if RETRY.search(line) and "bounded-waits" not in line and "end the polishing" not in text:
                bad.append(f"{path.relative_to(ROOT)}:{n}: {line.strip()[:90]}")
    assert not bad, "retry loop without a cap:\n" + "\n".join(bad)


def test_long_jobs_and_post_merge_waits_have_scripts_and_rules() -> None:
    rule = (ROOT / "skills/heyeddi/reference/bounded-waits.md").read_text(encoding="utf-8")
    for needed in ("bounded_run.py --timeout 1800", "watch_run --workflow release.yml", "`timeout`", "kills the command and its children"):
        assert needed in rule, needed
    for script in ("skills/heyeddi/scripts/bounded_run.py", "skills/heyeddi-ci-fails/scripts/watch_run.py"):
        assert (ROOT / script).is_file(), script
    for rel in ("skills/heyeddi/reference/autonomy.md", "skills/heyeddi/reference/testing.md"):
        assert "bounded_run" in (ROOT / rel).read_text(encoding="utf-8"), rel


def test_the_standalone_video_skill_bounds_its_renders_without_other_skills() -> None:
    text = (ROOT / "skills/heyeddi-video/SKILL.md").read_text(encoding="utf-8")
    assert "timeout 3600 python3 scripts/video.py" in text and "exit code" in text and "@heyeddi`" not in text
