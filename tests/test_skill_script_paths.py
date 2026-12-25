"""Script commands must work for a project install and a home-folder install."""
from __future__ import annotations

import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
COMMAND = re.compile(r"""(?:python3?|bash|sh|node) +["']?(?:~/)?\.agents/skills/""")
NOTE = "**Script paths:**"


def _markdown() -> list[Path]:
    return sorted(SKILLS.rglob("*.md"))


def test_no_command_names_a_fixed_install_folder() -> None:
    bad = [str(p.relative_to(ROOT)) for p in [*_markdown(), *SKILLS.rglob("*.py")] if COMMAND.search(p.read_text(encoding="utf-8"))]
    assert not bad


def test_every_skill_that_uses_the_placeholder_defines_it() -> None:
    skills = {p.relative_to(SKILLS).parts[0] for p in _markdown() if len(p.relative_to(SKILLS).parts) > 1 and "<skills>/" in p.read_text(encoding="utf-8")}
    missing = sorted(s for s in skills if NOTE not in (SKILLS / s / "SKILL.md").read_text(encoding="utf-8"))
    assert skills and not missing


def test_printed_next_step_command_points_at_a_real_script() -> None:
    code = "import _next_skill as n; print(n.ORCHESTRATOR_SCRIPT)"
    out = subprocess.run([sys.executable, "-c", code], cwd=SKILLS / "heyeddi" / "scripts", capture_output=True, text=True, check=True).stdout.strip()
    assert Path(shlex.split(out)[0]).is_file()
