"""@heyeddi-communication: modes from stack.json, scoped to chat, asks only on need."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = ROOT / "skills" / "heyeddi-communication"
SKILL = SKILL_DIR / "SKILL.md"
ALWAYS_ON = ROOT / "skills" / "heyeddi" / "templates" / "always-on"
AUTONOMY = ROOT / "skills" / "heyeddi" / "reference" / "autonomy.md"
PROSE = ROOT / "docs" / "prose-anti-slop.md"
SETUP = ROOT / "skills" / "heyeddi-setup" / "scripts"
sys.path.insert(0, str(SETUP))

from _stack_schema import COMMUNICATION_MODES, stamp_setup, validate_value  # noqa: E402

MODES = ("direct", "explain", "audhd", "caveman")


def _body() -> str:
    return SKILL.read_text(encoding="utf-8")


def _mode(name: str) -> str:
    return (SKILL_DIR / "reference" / "modes" / f"{name}.md").read_text(encoding="utf-8")


def test_skill_frontmatter_names_it_always_on() -> None:
    front = _body().split("---")[1]
    assert re.search(r"^name: heyeddi-communication$", front, re.M)
    assert "ALWAYS-ON" in front and "communication.mode" in front
    assert json.loads((SKILL_DIR / "manifest.json").read_text())["skill"] == "heyeddi-communication"


def test_modes_match_their_files() -> None:
    assert COMMUNICATION_MODES == MODES
    for mode in MODES:
        assert f"`reference/modes/{mode}.md`" in _body(), mode
        assert _mode(mode).startswith(f"# Mode: {mode}"), mode


def test_mode_order_is_chat_then_stack_then_direct() -> None:
    pick = _body().split("## Pick the mode", 1)[1].split("|", 1)[0]
    assert pick.index("names a mode in this chat") < pick.index("communication.mode") < pick.index("Unset: `direct`")


def test_each_mode_keeps_its_defining_rules() -> None:
    assert "Where: <worktree> · <branch> · step N of M" in _mode("audhd")
    assert "**Literal words.**" in _mode("audhd")
    assert "byte for byte exact" in _mode("caveman") and "**Chat only.**" in _mode("caveman")
    assert "Truth markers stay" in _mode("caveman")
    assert "**Prose by default.**" in _mode("direct")
    assert "what was ruled out" in _mode("explain") and "labeled" in _mode("explain")


def test_core_applies_in_every_mode() -> None:
    core = _body().split("## Core rules (every mode)", 1)[1].split("## Decoding", 1)[0]
    for rule in ("**Answer first.**", "**Truth over smoothness.**", "**The need test.**", "Never write an assumption as if it were checked"):
        assert rule in core, rule


def test_style_is_scoped_to_chat_not_books_or_docs() -> None:
    scope = _body().split("## Scope", 1)[1].split("## Core rules", 1)[0]
    books = next(line for line in scope.splitlines() if line.startswith("| Books"))
    assert "Metaphor" in books and "Voice & tone" in books
    assert "full sentences, in every mode" in scope


def test_need_test_limits_questions() -> None:
    section = _body().split("**The need test.**", 1)[1].split("## Decoding", 1)[0]
    assert len(re.findall(r"^\d\. ", section, re.M)) == 3, "need test has exactly three conditions"
    assert "at most 3 questions" in section and "recommended answer" in section


def test_pause_table_has_the_unclear_request_row() -> None:
    pauses = AUTONOMY.read_text(encoding="utf-8").split("## The only pauses", 1)[1]
    row = next(line for line in pauses.splitlines() if "The request is unclear" in line)
    assert "@heyeddi-communication" in row and "at most 3 questions" in row


def test_always_on_block_points_chat_at_the_mode() -> None:
    for name in ("AGENTS.section.md", "heyeddi-always-on.mdc"):
        text = (ALWAYS_ON / name).read_text(encoding="utf-8")
        assert "Chat replies also follow `@heyeddi-communication`" in text, name
        assert "communication.mode" in text, name


def test_prose_rules_carry_the_new_patterns_in_every_copy() -> None:
    canonical = PROSE.read_text(encoding="utf-8")
    for pattern in ("Colon reveals", "Weasel attribution", "Portability test", "Editing someone else's text",
                    "Fake-profound kicker", "No synonym cycling"):
        assert pattern in canonical, pattern
    copies = list((ROOT / "skills").glob("*/context/PROSE_ANTI_SLOP.md"))
    copies.append(ROOT / "templates" / "skill" / "context" / "PROSE_ANTI_SLOP.md")
    stale = [str(p.relative_to(ROOT)) for p in copies if p.read_text(encoding="utf-8") != canonical]
    assert not stale, "copy docs/prose-anti-slop.md into: " + ", ".join(stale)


def test_shipped_in_the_packs_that_ship_the_router() -> None:
    registry = json.loads((ROOT / "skills-registry.json").read_text())
    assert "heyeddi-communication" in {s["name"] for s in registry["skills"]}
    for pack in (ROOT / "packs").glob("*.json"):
        data = json.loads(pack.read_text())
        if "heyeddi" in data["skills"]:
            assert "heyeddi-communication" in data["skills"], pack.name
            link = ROOT / "plugins" / data["plugin"] / "skills" / "heyeddi-communication"
            assert (link / "SKILL.md").is_file(), link


def test_mode_defaults_to_direct_and_rejects_unknown() -> None:
    assert stamp_setup({})["communication"]["mode"] == "direct"
    assert stamp_setup({"communication": {"mode": "audhd"}})["communication"]["mode"] == "audhd"
    assert validate_value("communication.mode", "caveman") is None
    assert "communication.mode must be one of" in (validate_value("communication.mode", "loud") or "")


def test_write_setup_sets_the_mode(tmp_path: Path) -> None:
    def run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, str(SETUP / "write_setup.py"), "--project-root", str(tmp_path), *args],
                              capture_output=True, text=True, check=False)

    assert run("--defaults").returncode == 0
    assert json.loads((tmp_path / ".heyeddi" / "stack.json").read_text())["communication"]["mode"] == "direct"
    assert run("--json", '{"communication.mode": "audhd"}').returncode == 0
    assert json.loads((tmp_path / ".heyeddi" / "stack.json").read_text())["communication"]["mode"] == "audhd"
    assert run("--json", '{"communication.mode": "loud"}').returncode != 0
