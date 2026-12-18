#!/usr/bin/env python3
"""SessionStart hook: run the HeyEddi session-start steps before the first reply.

Runs heyeddi-setup verify_setup.py --check for the session's folder and puts
the result into the model's context: the chat mode (with its rules inlined),
whether .heyeddi/stack.json is complete, where worktrees go (git.worktree_root),
the config files it read, and the start-of-session checklist.
Installed by ``worktree_guard.py --install`` into ~/.claude/hooks.
Never blocks a session: any failure prints a short note and exits 0.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HOOKS = Path(__file__).resolve().parent


def _skills_dir() -> Path:
    # Run from a skills folder (skills/heyeddi/scripts/), use the setup skill next to it.
    for base in (HOOKS.parent.parent, Path.home() / ".claude" / "skills", Path.home() / ".agents" / "skills"):
        if (base / "heyeddi-setup" / "scripts" / "verify_setup.py").is_file():
            return base
    return Path.home() / ".claude" / "skills"


SKILLS = _skills_dir()
VERIFY = SKILLS / "heyeddi-setup" / "scripts" / "verify_setup.py"
MODES = SKILLS / "heyeddi-communication" / "reference" / "modes"


def project_root(cwd: Path) -> Path:
    try:
        out = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=cwd, capture_output=True, text=True, timeout=5)
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip())
    except (OSError, subprocess.TimeoutExpired):
        pass
    return cwd


def project_brief(root: Path) -> str | None:
    """The project index from stack.json as a few lines: what it is, commands, tests per environment, files to open, what is missing.

    Project skills only: the hook must stay fast and read nothing from the home folder."""
    script = SKILLS / "heyeddi" / "scripts" / "skill_packages.py"
    if not script.is_file() or not (root / ".heyeddi" / "stack.json").is_file():
        return None
    try:
        out = subprocess.run([sys.executable, str(script), "brief", "--project-root", str(root), "--scope", "project"],
                             capture_output=True, text=True, timeout=10)
        data = json.loads(out.stdout)
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
        return None
    lines = []
    proj = data.get("project") or {}
    if proj:
        what = f"{proj.get('kind', 'project')} ({', '.join(proj.get('stacks') or [])})"
        lines.append(f"  - What: {proj['about']} [{what}]" if proj.get("about") else f"  - What: {what}")
    if data.get("commands"):
        lines.append("  - Commands: " + "; ".join(f"{k}: `{v}`" for k, v in data["commands"].items()))
    if data.get("test_commands"):
        lines.append("  - Test layers: " + "; ".join(f"{k}: `{v}`" for k, v in data["test_commands"].items()))
    if data.get("tests"):
        logins = data.get("test_logins") or {}
        lines.append("  - Tests per environment: " + "; ".join(
            f"{k} runs {v}" + (f" (login: {logins[k]})" if k in logins else "") for k, v in data["tests"].items())
            + ". Hosted environments are looked at, never written to.")
    if data.get("environments"):
        lines.append("  - Environments: " + ", ".join(f"{k}={v}" for k, v in data["environments"].items()))
    if data.get("deploy"):
        lines.append("  - Deploy: " + ", ".join(f"{k}={v}" for k, v in data["deploy"].items()))
    if data.get("map"):
        lines.append("  - Open when it applies: " + "; ".join(f"{k}: {v.get('path') or v.get('url')} ({v['about']})" for k, v in data["map"].items()))
    if data.get("packages"):
        lines.append("  - Skill packages: " + ", ".join(f"{k}={v}" for k, v in data["packages"].items()))
    if data.get("unresolved"):
        lines.append("  - Unresolved skill overlaps: " + ", ".join(data["unresolved"]))
    if data.get("gaps"):
        lines.append("  - Not written down yet: " + "; ".join(data["gaps"]) + ". Fill them from the real code in this change, not from a template.")
    if not lines:
        return None
    return "- Project index (.heyeddi/stack.json: the one place for how to run, test and find things; read it before asking the user):\n" + "\n".join(lines)


def emit(text: str) -> None:
    print(json.dumps({"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}))


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        event = {}
    cwd = Path(event.get("cwd") or Path.cwd())
    root = project_root(cwd)
    if not VERIFY.is_file():
        emit(f"HeyEddi session start: {VERIFY} is missing, so setup and chat mode were not checked.")
        return 0
    is_project = (root / ".heyeddi").is_dir() or (root / "AGENTS.md").is_file()
    if not is_project:
        # verify_setup writes .heyeddi/skills-index.* into the folder it checks: keep it out of plain folders.
        try:
            prefs = json.loads((Path.home() / ".heyeddi" / "preferences.json").read_text())
            mode = (prefs.get("communication") or {}).get("mode") or "direct"
            source = "personal" if (prefs.get("communication") or {}).get("mode") else "default"
        except (OSError, ValueError):
            mode, source = "direct", "default"
        result = {"communication": {"mode": mode, "source": source}}
    else:
        try:
            out = subprocess.run([sys.executable, str(VERIFY), "--check", "--project-root", str(root)], capture_output=True, text=True, timeout=20)
            result = json.loads(out.stdout)
        except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
            emit(f"HeyEddi session start: verify_setup failed ({exc}). Run it yourself before the first git action.")
            return 0

    comm = result.get("communication") or {}
    mode = comm.get("mode", "direct")
    lines = [
        "HeyEddi session start (ran verify_setup --check by hook; this is not optional context):",
        f"- Project root: {root}",
        f"- Chat mode: {mode} (source: {comm.get('source', 'default')}). Every chat reply in this session follows this mode until the user names another.",
    ]
    if not is_project:
        lines.append("- Setup: not a HeyEddi project folder, so stack.json was not checked.")
    elif result.get("complete"):
        lines.append("- Setup: .heyeddi/stack.json is complete.")
    else:
        missing = ", ".join(result.get("missing") or []) or "stack.json not found"
        lines.append(f"- Setup: INCOMPLETE ({missing}). Before the first git action run heyeddi-setup write_setup.py --defaults --project-root {root}.")
    wt = result.get("worktrees") or {}
    if wt.get("pattern"):
        script = HOOKS / "session_worktree.py"
        if not script.is_file():
            script = SKILLS / "heyeddi" / "scripts" / "session_worktree.py"
        lines.append(
            f"- Worktrees go at {wt['pattern']} (git.worktree_root, source: {wt.get('source', 'default')}). "
            f"Get the path with `python3 {script} path --path {root} --topic <topic> --plain`; "
            "`claim` refuses a new worktree anywhere else. Never put one next to the repo."
        )
    if wt.get("config"):
        lines.append("- Config files: " + ", ".join(wt["config"]) + ". Read them before choosing a path, branch, or preset.")
    brief = project_brief(root) if is_project else None
    if brief:
        lines.append(brief)
    lines.append("- Still do: load the heyeddi-communication skill before the first reply, and follow AGENTS.md (router, permissions, worktree claim, gates).")
    mode_file = MODES / f"{mode}.md"
    if mode_file.is_file():
        lines += ["", f"Rules for chat mode '{mode}' ({mode_file}):", mode_file.read_text()[:4000]]
    emit("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
