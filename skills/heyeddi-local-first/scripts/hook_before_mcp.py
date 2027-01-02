#!/usr/bin/env python3
"""Cursor beforeMCPExecution hook. Applies the permission policy to deploy tools and to commands in tool arguments."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from check_permission import Verdict, _write, check  # noqa: E402
from classify_command import ACTION_DENY, classify  # noqa: E402
from consequences import question  # noqa: E402
from permission_policy import _RANK, ASK, DENY, _env_of, load_stack, resolve_policy  # noqa: E402

_FIREBASE_WRITE = re.compile(
    r"firebase_(deploy|create_project|create_app|create_android_sha|update_environment|init)\b",
    re.IGNORECASE,
)


# Fields that carry prose (a PR body, a commit message), unless the tool runs commands.
_PROSE_KEYS = frozenset({"body", "title", "description", "message", "commit_message", "summary", "notes", "comment"})
_RUNS_COMMANDS = re.compile(r"shell|bash|exec|run|command|terminal|ssh|script", re.IGNORECASE)


def _strings(value: object, prose: frozenset[str]) -> list[str]:
    found: list[str] = []
    if isinstance(value, str):
        # Some hosts send the tool input as a JSON string.
        if value.lstrip().startswith("{"):
            try:
                return [value, *_strings(json.loads(value), prose)]
            except json.JSONDecodeError:
                pass
        found.append(value)
    elif isinstance(value, dict):
        for key, item in value.items():
            if str(key).lower() not in prose:
                found.extend(_strings(item, prose))
    elif isinstance(value, list):
        for item in value:
            found.extend(_strings(item, prose))
    return found


def _tool_name(payload: dict) -> str:
    for key in ("tool_name", "toolName", "name", "tool"):
        value = payload.get(key)
        if isinstance(value, str):
            return value
    return ""


def _cwd(payload: dict) -> Path | None:
    roots = payload.get("workspace_roots")
    for value in (payload.get("cwd"), *(roots if isinstance(roots, list) else [])):
        if isinstance(value, str) and value.strip():
            return Path(value)
    return None


def _firebase_env(value: object, stack: dict) -> str | None:
    """Environment of the project the tool call names, or None."""
    if isinstance(value, str) and value.lstrip().startswith("{"):
        try:
            value = json.loads(value)
        except json.JSONDecodeError:
            return None
    if not isinstance(value, dict):
        return None
    for key, item in value.items():
        if str(key).lower().replace("_", "") in {"project", "projectid"} and isinstance(item, str):
            return _env_of(item, stack)
    return None


def judge(name: str, tool_input: object, searched: object, cwd: Path | None) -> tuple[Verdict, str]:
    """(verdict, what to show) for one MCP tool call. `searched` is scanned for commands."""
    stack = load_stack(cwd)
    worst, shown = Verdict("auto"), ""
    if _FIREBASE_WRITE.search(name):
        reason = f"MCP tool {name} changes Firebase or Google Cloud"
        worst, shown = _write(resolve_policy(stack), "firebase deploy", reason, _firebase_env(tool_input, stack)), name
    prose = frozenset() if _RUNS_COMMANDS.search(name) else _PROSE_KEYS
    for text in _strings(searched, prose):
        if len(text) > 4000 or classify(text, cwd=cwd).action != ACTION_DENY:
            continue
        verdict = check(text, cwd=cwd, stack=stack)
        if _RANK[verdict.decision] > _RANK[worst.decision]:
            worst, shown = verdict, text
    return worst, shown


def _answer(verdict: Verdict, shown: str) -> dict:
    if verdict.decision == DENY:
        message = f"Blocked: {verdict.reason}. Run this one yourself in a terminal if you mean it."
        return {"permission": "deny", "user_message": message,
                "agent_message": message + " Do not retry through another tool."}
    if verdict.decision == ASK:
        return {"permission": "ask",
                "user_message": f"{verdict.reason}.\n" + question(shown, verdict.consequences, verdict.undo, verdict.destructive),
                "agent_message": f"{verdict.reason} needs one yes from the user (agent.permissions in .heyeddi/stack.json)."}
    return {"permission": "allow"}


def main() -> int:
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        payload = {}
    if not isinstance(payload, dict):
        payload = {}
    verdict, shown = judge(_tool_name(payload), payload.get("tool_input"), payload, _cwd(payload))
    json.dump(_answer(verdict, shown), sys.stdout)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
