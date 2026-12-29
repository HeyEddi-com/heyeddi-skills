"""Decide where each kind of data is read from and written to: the repo, or a connected app.

The rule is fixed, so the same project gives the same answer every run:

- read_from: the first app kind that can hold this data and is confirmed (named in
  stack.json `connectors`, in this project's own MCP config, or reported by the agent
  from its tool list) and is not set to `none`. Otherwise `repo`.
- write_to: `repo`, unless stack.json already gives that kind enough access
  (`draft` or `write`, as the data type needs). Detection alone never routes a write
  to an app, and data about people never leaves the repo unless the user opted in.
"""
from __future__ import annotations

from typing import Any

import _connectors

RANK = {"none": 0, "read": 1, "draft": 2, "write": 3}


def confirmed_kinds(stack: dict[str, Any], project_found: list[dict[str, str]], reported: list[str]) -> dict[str, dict[str, str]]:
    """kind -> {app, how}. how says where we learned it, so the report can show its evidence."""
    out: dict[str, dict[str, str]] = {}
    for row in project_found:
        out.setdefault(row["kind"], {"app": row["app"], "how": "project MCP config"})
    for item in reported:
        kind, _, app = item.partition("=")
        if kind in _connectors.load()["kinds"] and app:
            out[kind] = {"app": app, "how": "reported from the agent's tool list"}
    declared = stack.get("connectors") if isinstance(stack.get("connectors"), dict) else {}
    for kind, row in declared.items():
        if isinstance(row, dict) and (row.get("app") or row.get("access")):
            out[kind] = {"app": row.get("app") or out.get(kind, {}).get("app", ""), "how": "stack.json connectors"}
    return out


def access_of(stack: dict[str, Any], kind: str) -> str | None:
    """The access written in stack.json for a kind, or None when the user never set one."""
    declared = stack.get("connectors") if isinstance(stack.get("connectors"), dict) else {}
    row = declared.get(kind)
    return row.get("access") if isinstance(row, dict) else None


def propose(stack: dict[str, Any], confirmed: dict[str, dict[str, str]]) -> list[dict[str, Any]]:
    """One row per data type that stack.json `data` does not already decide."""
    types = _connectors.load().get("data_types", {})
    have = stack.get("data") if isinstance(stack.get("data"), dict) else {}
    rows: list[dict[str, Any]] = []
    for dtype, spec in types.items():
        if dtype in have:
            continue
        read_from, why_read = "repo", f"no {'/'.join(spec['kinds'])} app confirmed, so it stays in {spec['repo']}"
        for kind in spec["kinds"]:
            if kind in confirmed and access_of(stack, kind) != "none":
                read_from = kind
                why_read = f"{confirmed[kind]['app'] or kind} ({kind}) is confirmed by {confirmed[kind]['how']}"
                break
        write_to, why_write = "repo", f"written to {spec['repo']}"
        need = RANK[spec["write_needs"]]
        for kind in spec["kinds"]:
            level = access_of(stack, kind)
            if kind in confirmed and level and RANK.get(level, 0) >= need:
                write_to = kind
                why_write = f"connectors.{kind}.access is {level}, which allows {spec['write_needs']}"
                break
        else:
            held = [k for k in spec["kinds"] if k in confirmed]
            if held:
                why_write += f"; to write to {held[0]}, set connectors.{held[0]}.access to {spec['write_needs']}"
        rows.append({
            "type": dtype, "label": spec["label"], "read_from": read_from, "write_to": write_to,
            "why_read": why_read, "why_write": why_write, "personal_data": spec["personal_data"],
        })
    return rows


def as_block(rows: list[dict[str, Any]]) -> dict[str, dict[str, str]]:
    return {r["type"]: {"read_from": r["read_from"], "write_to": r["write_to"]} for r in rows}


def problems(stack: dict[str, Any]) -> tuple[list[str], list[str]]:
    """(errors, warnings) for stack.json `data` against `connectors`."""
    errs: list[str] = []
    warns: list[str] = []
    types = _connectors.load().get("data_types", {})
    for dtype, row in (stack.get("data") or {}).items():
        spec = types.get(dtype)
        if not spec or not isinstance(row, dict):
            continue
        for key in ("read_from", "write_to"):
            kind = row.get(key, "repo")
            if kind == "repo":
                continue
            if kind not in spec["kinds"]:
                warns.append(f"data.{dtype}.{key} is {kind}, which does not usually hold {spec['label'].lower()} (usual: {', '.join(spec['kinds'])})")
            level = access_of(stack, kind) or "read"
            if level == "none":
                errs.append(f"data.{dtype}.{key} is {kind} but connectors.{kind}.access is none")
            elif key == "write_to" and RANK.get(level, 0) < RANK[spec["write_needs"]]:
                errs.append(f"data.{dtype}.write_to is {kind} but connectors.{kind}.access is {level}; {spec['write_needs']} is needed")
        if row.get("write_to", "repo") != "repo" and spec["personal_data"]:
            warns.append(f"data.{dtype}.write_to is {row['write_to']}: data about people leaves the repository. Keep the retention rules in the skill.")
    return errs, warns
