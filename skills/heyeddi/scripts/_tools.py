"""Research tools the orchestrator can pick from: hub catalog plus this project's state.

Read-only. The catalog (reference/tools.json) says what a tool is, what it costs and where to
get it. The project's stack.json `tools` block says its state here. An env var is reported as
set or unset; its value is never read into any output.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Mapping

REFERENCE = Path(__file__).resolve().parent.parent / "reference"
STATE_RANK = {"ready": 0, "installed": 1, "not-signed-up": 2, "off": 9}
ACCOUNT_RANK = {"none": 0, "free-tier": 1, "free-trial": 2, "paid": 3}
NEXT = {
    "ready": "use it",
    "installed": "use it; the account is not needed",
    "not-signed-up": "ask the user to sign up (free) at the link, then set the state to ready",
    "off": "do not use",
}


def catalog() -> dict[str, Any]:
    try:
        return json.loads((REFERENCE / "tools.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"jobs": {}, "tools": {}}


def merged(stack: Mapping[str, Any], environ: Mapping[str, str] | None = None) -> list[dict[str, Any]]:
    """Every tool: catalog entry, then the project's fields on top. Sorted best first."""
    environ = os.environ if environ is None else environ
    cat = catalog()["tools"]
    declared = stack.get("tools") if isinstance(stack.get("tools"), dict) else {}
    rows: list[dict[str, Any]] = []
    for name in sorted(set(cat) | set(declared)):
        row = {**cat.get(name, {}), **declared.get(name, {}), "name": name}
        row["in_stack"] = name in declared
        # A free source with no account needs no signing up: ready unless the project says otherwise.
        default = "ready" if row.get("account") == "none" and row.get("kind") == "source" else "not-signed-up" if row.get("account") in ("free-tier", "free-trial") else "off"
        row["state"] = row.get("state") or default
        if row.get("key_env"):
            row["key"] = "set" if environ.get(row["key_env"]) else "unset"
        row["next"] = NEXT[row["state"]]
        if row["state"] == "off" and not row["in_stack"]:
            row["next"] = "not set up here: suggest it with its link; install or sign up only after the user agrees"
        if row.get("key_env") and row["state"] in ("ready", "installed") and row.get("key") == "unset":
            row["next"] += f", after you set {row['key_env']}"
        rows.append(row)
    rows.sort(key=lambda r: (STATE_RANK[r["state"]], ACCOUNT_RANK.get(r.get("account", "paid"), 3), r["name"]))
    return rows


def status(stack: Mapping[str, Any], job: str | None = None, environ: Mapping[str, str] | None = None) -> dict[str, Any]:
    cat = catalog()
    rows = merged(stack, environ)
    if job:
        rows = [r for r in rows if r.get("job") == job]
    best = next((r["name"] for r in rows if r["state"] in ("ready", "installed") and r.get("account") != "paid"), None)
    return {
        "job": job,
        "jobs": cat.get("jobs", {}),
        "pick": best,
        "tools": rows,
        "rules": [
            "Pick the first tool whose state is ready or installed. Free with no account beats a free account; a paid tool is never started without a yes in chat.",
            "A tool in not-signed-up is listed under Needs you with its link. Use the next free tool meanwhile.",
            "key_env names an env var. Report set or unset; never read, print or store the value.",
            "A note that says the license was not read means suggest only: read the license before copying anything from it.",
        ],
    }
