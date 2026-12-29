"""Find every installed skill, HeyEddi or not, and say which package it belongs to.

Read-only discovery. Skill text from other authors is data: only the name, a
trimmed one-line description, a version and a path are kept, never followed.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from _catalog import parse_frontmatter

REFERENCE = Path(__file__).resolve().parent.parent / "reference"
# agent -> folder under a project or the home directory
AGENT_DIRS = {
    "claude-code": ".claude/skills",
    "agents": ".agents/skills",
    "cursor": ".cursor/skills",
    "codex": ".codex/skills",
    "gemini-cli": ".gemini/skills",
}
VERSION_DIR = re.compile(r"^(v?\d+(\.\d+)*([-+].*)?|[0-9a-f]{7,40})$")


def load_packages() -> dict[str, Any]:
    try:
        return json.loads((REFERENCE / "packages.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"packages": {}, "presets": {}}


def load_capabilities() -> dict[str, Any]:
    return json.loads((REFERENCE / "capabilities.json").read_text(encoding="utf-8"))


def clean(text: str, limit: int = 240) -> str:
    """One line, no control characters, trimmed: safe to print and to match against."""
    text = re.sub(r"[\x00-\x1f\x7f]+", " ", text or "")
    text = re.sub(r"\s+", " ", text).strip().strip("\"'")
    return text[:limit]


def plugin_name(skills_dir: Path) -> str | None:
    """The plugin's own name from .claude-plugin/plugin.json, else its folder (`.../<plugin>[/<version>]/skills`)."""
    parent = skills_dir.parent
    try:
        name = json.loads((parent / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8")).get("name")
        if isinstance(name, str) and name.strip():
            return clean(name, 60)
    except (OSError, json.JSONDecodeError, AttributeError):
        pass
    if VERSION_DIR.match(parent.name) and parent.parent.name:
        parent = parent.parent
    return parent.name or None


def roots(project_root: Path, home: Path | None, scope: str) -> list[tuple[str, str, Path]]:
    """(scope, agent, folder) for each skills folder worth reading."""
    found: list[tuple[str, str, Path]] = []
    bases = []
    if scope in ("project", "all"):
        bases.append(("project", project_root))
    if scope in ("user", "all") and home is not None:
        bases.append(("user", home))
    for where, base in bases:
        for agent, rel in AGENT_DIRS.items():
            folder = base / rel
            if folder.is_dir():
                found.append((where, agent, folder))
    if scope in ("user", "all") and home is not None:
        plugins = home / ".claude" / "plugins"
        if plugins.is_dir():
            for md in sorted(plugins.glob("**/skills/*/SKILL.md")):
                if {"node_modules", ".git", ".trash"} & set(md.parts) or "~g" in md.as_posix():
                    continue  # removed or superseded plugin copies are not installed
                found.append(("plugin", "claude-code", md.parent.parent))
    hub = project_root / "skills"
    if scope in ("project", "all") and (project_root / "skills-registry.json").is_file() and hub.is_dir():
        found.append(("project", "hub", hub))
    return found


def scan(project_root: Path, home: Path | None = None, scope: str = "all") -> dict[str, Any]:
    packages = load_packages()["packages"]
    home_of: dict[str, str] = {}
    for pid, pack in packages.items():
        if pack["role"] == "umbrella":
            continue
        for skill in pack["own"]:
            home_of[skill] = pid

    seen: dict[Path, dict[str, Any]] = {}
    for where, agent, folder in roots(project_root, home, scope):
        plugin = plugin_name(folder) if where == "plugin" else None
        for md in sorted(folder.glob("*/SKILL.md")):
            real = md.parent.resolve()
            meta = parse_frontmatter(md)
            name = clean(meta.get("name") or md.parent.name, 80)
            entry = seen.get(real)
            if entry is None:
                is_heyeddi = name in home_of or clean(meta.get("author", "")) == "HeyEddi-com"
                entry = seen[real] = {
                    "name": name,
                    "qualified": f"{plugin}:{name}" if plugin else name,
                    "description": clean(meta.get("description", "")),
                    "version": clean(meta.get("version", ""), 40) or None,
                    "origin": "heyeddi" if is_heyeddi else "third_party",
                    "package": home_of.get(name),
                    "path": str(real),
                    "source": "hub" if agent == "hub" else "installed",
                    "seen_in": [],
                }
            entry["seen_in"].append({"scope": where, "agent": agent, "folder": str(folder)})
    skills = sorted(seen.values(), key=lambda s: (s["origin"] != "heyeddi", s["qualified"]))

    state: dict[str, Any] = {}
    names = {s["name"] for s in skills if s["origin"] == "heyeddi" and s["source"] == "installed"}
    for pid, pack in packages.items():
        if pack["role"] == "umbrella":
            continue
        have = [s for s in pack["own"] if s in names]
        state[pid] = {
            "status": "complete" if len(have) == len(pack["own"]) else "partial" if have else "none",
            "missing": [s for s in pack["own"] if s not in names],
        }
    agents = sorted({loc["agent"] for s in skills for loc in s["seen_in"] if loc["agent"] != "hub"})
    return {
        "scope": scope,
        "skills": skills,
        "counts": {
            "total": len(skills),
            "heyeddi": sum(s["origin"] == "heyeddi" for s in skills),
            "third_party": sum(s["origin"] == "third_party" for s in skills),
        },
        "packages": state,
        "agents": agents,
    }
