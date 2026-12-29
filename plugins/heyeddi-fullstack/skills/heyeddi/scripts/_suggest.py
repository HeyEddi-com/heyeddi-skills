"""Other people's skill plugins worth installing next to a HeyEddi package.

The list lives in reference/suggested-skills.json. Nothing here installs or
copies anything: it says what is available, what is already installed, and the
command that adds it. Installed means a skill named `<plugin>:<skill>` was seen.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REFERENCE = Path(__file__).resolve().parent.parent / "reference"
RELATIONS = ("adds", "complements", "overlaps")


def load() -> dict[str, Any]:
    try:
        return json.loads((REFERENCE / "suggested-skills.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"routes": {}, "plugins": [], "winner_rule": ""}


def installed_plugins(skills: list[dict[str, Any]]) -> set[str]:
    return {s["qualified"].split(":", 1)[0] for s in skills if ":" in str(s.get("qualified", ""))}


def install_lines(entry: dict[str, Any], routes: dict[str, Any]) -> list[str]:
    """One block per route: the setup command (once) and the install command."""
    lines: list[str] = []
    for rid in entry["routes"]:
        route = routes.get(rid)
        if not route:
            continue
        if route.get("setup"):
            lines.append(route["setup"])
        lines.append(route["install"].format(plugin=entry["plugin"]))
    return lines


def suggest(skills: list[dict[str, Any]], want: set[str] | None = None, only_relevant: bool = False) -> dict[str, Any]:
    """Every suggestion with its status; relevant ones (paired with a wanted package) first."""
    data = load()
    have = installed_plugins(skills)
    out: list[dict[str, Any]] = []
    for e in data["plugins"]:
        relevant = bool(want and set(e["pairs_with"]) & want)
        if only_relevant and not relevant:
            continue
        out.append({
            "plugin": e["plugin"],
            "status": "installed" if e["plugin"] in have else "available",
            "relation": e["relation"],
            "pairs_with": e["pairs_with"],
            "relevant": relevant,
            "adds": e["adds"],
            "use_when": e["use_when"],
            "overlaps": e["overlaps"],
            "install": install_lines(e, data["routes"]),
        })
    out.sort(key=lambda s: (s["status"] == "installed", not s["relevant"], s["plugin"]))
    return {"winner_rule": data["winner_rule"], "suggestions": out}
