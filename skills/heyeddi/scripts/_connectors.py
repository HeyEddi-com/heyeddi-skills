"""Which connected apps a project can use, from local MCP config and stack.json.

Read-only. Only server NAMES are read from config files; commands, URLs, headers
and environment values are never read or printed. Apps connected through a
chat product (claude.ai connectors) are not in these files, so the agent also
checks its own tool list: `agent_check` names what to look for.
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

REFERENCE = Path(__file__).resolve().parent.parent / "reference"
SKIP_PARTS = {"node_modules", ".git", ".trash"}


def load() -> dict[str, Any]:
    try:
        return json.loads((REFERENCE / "connectors.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"rules": [], "kinds": {}, "uses": {}}


def _norm(name: str) -> str:
    return "-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") + "-"


def kind_of(name: str, data: dict[str, Any] | None = None) -> tuple[str, str] | None:
    """(kind, app) when the server or tool name contains a known app as whole words."""
    data = data or load()
    hay = _norm(name)
    best: tuple[str, str] | None = None
    for kind, spec in data["kinds"].items():
        for app in spec["apps"]:
            if _norm(app) in hay and (best is None or len(app) > len(best[1])):
                best = (kind, app)
    return best


def _server_names(path: Path) -> list[str]:
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    if not isinstance(raw, dict):
        return []
    names: list[str] = []
    servers = raw.get("mcpServers")
    if isinstance(servers, dict):
        names += list(servers)
    projects = raw.get("projects")
    if isinstance(projects, dict):
        for row in projects.values():
            if isinstance(row, dict) and isinstance(row.get("mcpServers"), dict):
                names += list(row["mcpServers"])
    if not names and path.name == ".mcp.json":
        names += [k for k, v in raw.items() if isinstance(v, dict) and ("command" in v or "url" in v or "type" in v)]
    return names


def config_files(project_root: Path, home: Path | None) -> list[Path]:
    files = [project_root / ".mcp.json", project_root / ".cursor" / "mcp.json", project_root / ".vscode" / "mcp.json"]
    if home is not None:
        files += [home / ".claude.json", home / ".cursor" / "mcp.json"]
        plugins = home / ".claude" / "plugins"
        if plugins.is_dir():
            files += [p for p in sorted(plugins.glob("**/.mcp.json")) if not SKIP_PARTS & set(p.parts) and "~g" not in p.as_posix()]
    return [f for f in files if f.is_file()]


def detect(project_root: Path, home: Path | None) -> list[dict[str, str]]:
    data = load()
    seen: dict[tuple[str, str], dict[str, str]] = {}
    for f in config_files(project_root, home):
        for name in _server_names(f):
            hit = kind_of(name, data)
            if hit and hit not in seen:
                seen[hit] = {"kind": hit[0], "app": hit[1], "server": name, "file": str(f)}
    return sorted(seen.values(), key=lambda r: (r["kind"], r["app"]))


def status(stack: dict[str, Any], found: list[dict[str, str]]) -> dict[str, Any]:
    """Per kind: configured or not, the access that applies, and which skills use it.

    Configured is not connected: a server in a config file may still need a sign-in. The
    agent confirms by finding the app's tools in its own tool list."""
    data = load()
    declared = stack.get("connectors") if isinstance(stack.get("connectors"), dict) else {}
    by_kind: dict[str, list[dict[str, str]]] = {}
    for row in found:
        by_kind.setdefault(row["kind"], []).append(row)
    users: dict[str, list[str]] = {}
    for skill, kinds in data["uses"].items():
        for kind in kinds:
            users.setdefault(kind, []).append(skill)
    kinds: dict[str, Any] = {}
    for kind, spec in data["kinds"].items():
        row = declared.get(kind, {}) if isinstance(declared.get(kind), dict) else {}
        hits = by_kind.get(kind, [])
        configured = bool(hits or row.get("app"))
        access = row.get("access", "read") if configured else "none"
        kinds[kind] = {
            "label": spec["label"], "configured": configured, "access": access,
            "app": row.get("app") or (hits[0]["app"] if hits else None),
            "found_in_config": [h["server"] for h in hits],
            "used_by": sorted(users.get(kind, [])),
            "agent_check": [f"mcp__*{app.replace('-', '_')}*" for app in spec["apps"]],
        }
    return {
        "rules": data["rules"], "kinds": kinds,
        "note": "Configured means a config file or stack.json names the app. It is connected only when its tools are in your tool list (names start with mcp__): a server that needs a sign-in is not connected. Apps connected through a chat product are not in config files, so also look for matching tool names in your own tool list.",
    }
