#!/usr/bin/env python3
"""Install or verify the HeyEddi global rules and lifecycle hook plugin for Antigravity.

Writes a self-contained native Antigravity plugin under
``~/.gemini/config/plugins/<plugin-name>/`` containing:

- ``plugin.json`` manifest
- ``rules/AGENTS.md`` always-on rules (derived from ``templates/always-on/AGENTS.section.md``
  plus Antigravity machine limits)
- ``hooks.json`` at the plugin root registering all 6 lifecycle gates
- ``hooks/agy_*.py`` thin camelCase protojson adapters delegating to the canonical
  scripts in ``~/.agents/skills/`` (or ``HEYEDDI_SKILLS_DIR`` when set)

Usage:
  install_antigravity_plugin.py [--antigravity-dir PATH] [--plugin-name NAME] [--check]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SKILL_ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = SKILL_ROOT / "manifest.json"
AGENTS_TEMPLATE_PATH = SKILL_ROOT / "templates" / "always-on" / "AGENTS.section.md"
START_MARKER = "<!-- heyeddi-always-on:start -->"
END_MARKER = "<!-- heyeddi-always-on:end -->"
DEFAULT_PLUGIN_NAME = "heyeddi-global"
PLUGIN_NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
MAX_RULES_BYTES = 24000

MACHINE_LIMITS_SECTION = """## Machine Limits (30 GB RAM)

- Keep at most 5 shells and background subagents open at once per session.
- Run one heavy job at a time: a full Playwright run, an API pytest run, a build, or one agent's test loop. Queue the rest.
- Tell subagents (`invoke_subagent`) the same rules: use `pytest -n 2` at most and no `-n auto`.
- Never wait with `sleep` loops or `until pgrep -f ...` loops (`pgrep -f` matches its own command line, so the loop never ends). Use `WaitMsBeforeAsync` / `NotificationTimeoutSeconds` on `run_command` (or `IsDaemon: true` only for long-running dev servers) and wait for the completion notification.
- Stop idle dev servers, containers, and test stacks as soon as their work is done.
- The `heyeddi-global` memory guard hook (`hooks/agy_limit_background.py`) denies a new background shell or `invoke_subagent` call when less than 4 GB of memory is available. When it refuses, wait for a running job to finish or stop one; do not work around it.
"""

HOOK_SESSION_START = '''#!/usr/bin/env python3
"""Antigravity SessionStart adapter for HeyEddi session setup and context recall."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def _scripts_dir(skill: str, marker: str) -> Path:
    env_dir = os.environ.get("HEYEDDI_SKILLS_DIR", "").strip()
    bases: list[Path] = []
    if env_dir:
        bases.append(Path(env_dir).expanduser())
    home = Path.home()
    bases.extend([
        home / ".agents" / "skills",
        home / ".claude" / "skills",
        home / ".cursor" / "skills",
    ])
    for base in bases:
        candidate = base / skill / "scripts"
        if (candidate / marker).is_file():
            return candidate
    return home / ".agents" / "skills" / skill / "scripts"


def _run_hook(cmd: list[str], payload: str, timeout: int) -> str:
    try:
        proc = subprocess.run(
            cmd,
            input=payload,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""
    if proc.returncode != 0 or not proc.stdout.strip():
        return ""
    try:
        data = json.loads(proc.stdout)
    except ValueError:
        return ""
    if not isinstance(data, dict):
        return ""
    specific = data.get("hookSpecificOutput")
    if isinstance(specific, dict):
        ctx = specific.get("additionalContext")
        if isinstance(ctx, str) and ctx.strip():
            return ctx.strip()
    return ""


def main() -> int:
    try:
        raw = sys.stdin.read()
        event = json.loads(raw) if raw.strip() else {}
    except (ValueError, OSError):
        event = {}
    if not isinstance(event, dict):
        event = {}

    cwd = event.get("cwd") or ""
    if not cwd:
        workspace_paths = event.get("workspacePaths")
        if isinstance(workspace_paths, list) and workspace_paths:
            cwd = str(workspace_paths[0])
    if not cwd:
        cwd = str(Path.cwd())

    conversation_id = str(event.get("conversationId") or "")
    child_payload = json.dumps({"cwd": cwd, "session_id": conversation_id})

    scripts_dir = _scripts_dir("heyeddi", "heyeddi_session_start.py")
    session_start = scripts_dir / "heyeddi_session_start.py"
    context_index = scripts_dir / "context_index.py"

    parts: list[str] = []
    if conversation_id:
        parts.append(
            f"Antigravity session ID: {conversation_id} "
            f"(pass `--session {conversation_id}` to `session_worktree.py`)."
        )

    if session_start.is_file():
        setup_ctx = _run_hook([sys.executable, str(session_start)], child_payload, timeout=25)
        if setup_ctx:
            parts.append(setup_ctx)

    if context_index.is_file():
        index_ctx = _run_hook([sys.executable, str(context_index), "--hook"], child_payload, timeout=10)
        if index_ctx:
            parts.append(index_ctx)

    if not parts:
        json.dump({}, sys.stdout)
    else:
        json.dump(
            {"injectSteps": [{"systemMessage": {"systemMessage": "\\n\\n".join(parts)}}]},
            sys.stdout,
        )
    sys.stdout.write("\\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''

HOOK_BEFORE_SHELL = '''#!/usr/bin/env python3
"""Antigravity PreToolUse (run_command) adapter for heyeddi-local-first permission gate."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _scripts_dir(skill: str, marker: str) -> Path:
    env_dir = os.environ.get("HEYEDDI_SKILLS_DIR", "").strip()
    bases: list[Path] = []
    if env_dir:
        bases.append(Path(env_dir).expanduser())
    home = Path.home()
    bases.extend([
        home / ".agents" / "skills",
        home / ".claude" / "skills",
        home / ".cursor" / "skills",
    ])
    for base in bases:
        candidate = base / skill / "scripts"
        if (candidate / marker).is_file():
            return candidate
    return home / ".agents" / "skills" / skill / "scripts"


def main() -> int:
    scripts_dir = _scripts_dir("heyeddi-local-first", "check_permission.py")
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))

    from check_permission import check
    from classify_command import ACTION_PLAN, classify
    from permission_policy import ASK, DENY

    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except (ValueError, OSError):
        payload = {}
    if not isinstance(payload, dict):
        payload = {}

    tool_call = payload.get("toolCall") or {}
    args = tool_call.get("args") or {}
    command = args.get("CommandLine") or ""
    if not isinstance(command, str) or not command.strip():
        json.dump({"decision": "allow"}, sys.stdout)
        sys.stdout.write("\\n")
        return 0

    cwd_raw = payload.get("cwd")
    cwd = Path(cwd_raw) if isinstance(cwd_raw, str) and cwd_raw.strip() else None

    verdict = check(command, cwd=cwd)
    if verdict.decision == DENY:
        out = {
            "decision": "deny",
            "reason": (
                f"Blocked: {verdict.reason}. "
                "Live prod changes run in the deploy pipeline or in a terminal the user runs themselves. "
                "terraform plan is allowed. "
                "Do not retry through bash -c, a script, or an API write."
            ),
        }
    elif verdict.decision == ASK:
        out = {
            "decision": "ask",
            "reason": (
                f"HeyEddi local-first gate: {verdict.reason} "
                "(agent.preset in .heyeddi/stack.json)."
            ),
        }
    else:
        _ = classify(command, cwd=cwd).action == ACTION_PLAN
        out = {"decision": "allow"}

    json.dump(out, sys.stdout)
    sys.stdout.write("\\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''

HOOK_BEFORE_MCP = '''#!/usr/bin/env python3
"""Antigravity PreToolUse (call_mcp_tool) adapter for heyeddi-local-first MCP write gate."""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

_FIREBASE_WRITE = re.compile(
    r"firebase_(deploy|create_project|create_app|create_android_sha|update_environment|init)\\b",
    re.IGNORECASE,
)
_PROSE_KEYS = frozenset(
    {"body", "title", "description", "message", "commit_message", "summary", "notes", "comment"}
)
_RUNS_COMMANDS = re.compile(r"shell|bash|exec|run|command|terminal|ssh|script", re.IGNORECASE)


def _scripts_dir(skill: str, marker: str) -> Path:
    env_dir = os.environ.get("HEYEDDI_SKILLS_DIR", "").strip()
    bases: list[Path] = []
    if env_dir:
        bases.append(Path(env_dir).expanduser())
    home = Path.home()
    bases.extend([
        home / ".agents" / "skills",
        home / ".claude" / "skills",
        home / ".cursor" / "skills",
    ])
    for base in bases:
        candidate = base / skill / "scripts"
        if (candidate / marker).is_file():
            return candidate
    return home / ".agents" / "skills" / skill / "scripts"


def _strings(value: object, prose: frozenset[str]) -> list[str]:
    found: list[str] = []
    if isinstance(value, str):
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


def main() -> int:
    scripts_dir = _scripts_dir("heyeddi-local-first", "classify_command.py")
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))

    from classify_command import ACTION_DENY, classify

    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except (ValueError, OSError):
        payload = {}
    if not isinstance(payload, dict):
        payload = {}

    tool_call = payload.get("toolCall") or {}
    args = tool_call.get("args") or {}
    tool_name = str(args.get("ToolName") or "")
    server = str(args.get("ServerName") or "")
    mcp_args = args.get("Arguments")

    qualified = f"{server}/{tool_name}" if server else tool_name
    if _FIREBASE_WRITE.search(tool_name):
        json.dump(
            {
                "decision": "deny",
                "reason": (
                    f"Blocked live change: MCP tool {qualified} writes Firebase or Google Cloud. "
                    "Edit config locally and deploy through the reviewed pipeline."
                ),
            },
            sys.stdout,
        )
        sys.stdout.write("\\n")
        return 0

    prose = frozenset() if _RUNS_COMMANDS.search(tool_name) else _PROSE_KEYS
    for text in _strings(mcp_args, prose):
        if len(text) > 4000:
            continue
        decision = classify(text)
        if decision.action == ACTION_DENY:
            json.dump(
                {
                    "decision": "deny",
                    "reason": (
                        f"Blocked live change inside MCP arguments: {decision.reason}. "
                        "Edit config locally."
                    ),
                },
                sys.stdout,
            )
            sys.stdout.write("\\n")
            return 0

    json.dump({"decision": "allow"}, sys.stdout)
    sys.stdout.write("\\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''

HOOK_WORKTREE_GUARD = '''#!/usr/bin/env python3
"""Antigravity PreToolUse (run_command|edit_file|write_file) adapter for worktree_guard."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _scripts_dir(skill: str, marker: str) -> Path:
    env_dir = os.environ.get("HEYEDDI_SKILLS_DIR", "").strip()
    bases: list[Path] = []
    if env_dir:
        bases.append(Path(env_dir).expanduser())
    home = Path.home()
    bases.extend([
        home / ".agents" / "skills",
        home / ".claude" / "skills",
        home / ".cursor" / "skills",
    ])
    for base in bases:
        candidate = base / skill / "scripts"
        if (candidate / marker).is_file():
            return candidate
    return home / ".agents" / "skills" / skill / "scripts"


def main() -> int:
    scripts_dir = _scripts_dir("heyeddi", "worktree_guard.py")
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))

    import worktree_guard

    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except (ValueError, OSError):
        payload = {}
    if not isinstance(payload, dict):
        payload = {}

    tool_call = payload.get("toolCall") or {}
    name = str(tool_call.get("name") or "")
    args = tool_call.get("args") or {}

    if name == "run_command":
        tool_name = "Bash"
        tool_input = {"command": str(args.get("CommandLine") or "")}
    elif name == "edit_file":
        tool_name = "Edit"
        tool_input = {"file_path": str(args.get("Path") or "")}
    elif name == "write_file":
        tool_name = "Write"
        tool_input = {"file_path": str(args.get("Path") or "")}
    else:
        json.dump({"decision": "allow"}, sys.stdout)
        sys.stdout.write("\\n")
        return 0

    event = {
        "session_id": str(payload.get("conversationId") or ""),
        "cwd": str(payload.get("cwd") or "."),
        "tool_name": tool_name,
        "tool_input": tool_input,
    }

    decision, reason = worktree_guard.decide(event)
    if decision != "allow":
        reason = reason.replace(
            "~/.claude/hooks/session_worktree.py",
            "~/.agents/skills/heyeddi/scripts/session_worktree.py",
        )
        out = {"decision": decision, "reason": reason}
    else:
        out = {"decision": "allow"}

    json.dump(out, sys.stdout)
    sys.stdout.write("\\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''

HOOK_LIMIT_BACKGROUND = '''#!/usr/bin/env python3
"""Antigravity PreToolUse (run_command|invoke_subagent) memory guard."""
from __future__ import annotations

import json
import os
import sys


def _mem_available_mb() -> int | None:
    try:
        with open("/proc/meminfo", encoding="utf-8") as fh:
            for line in fh:
                if line.startswith("MemAvailable:"):
                    parts = line.split()
                    if len(parts) >= 2:
                        return int(parts[1]) // 1024
    except (OSError, ValueError):
        return None
    return None


def main() -> int:
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except (ValueError, OSError):
        payload = {}
    if not isinstance(payload, dict):
        payload = {}

    tool_call = payload.get("toolCall") or {}
    name = str(tool_call.get("name") or "")
    args = tool_call.get("args") or {}

    should_check = False
    if name == "invoke_subagent":
        should_check = True
    elif name == "run_command":
        is_daemon = args.get("IsDaemon") is True
        wait_ms = args.get("WaitMsBeforeAsync")
        short_wait = isinstance(wait_ms, int) and not isinstance(wait_ms, bool) and wait_ms <= 1000
        should_check = is_daemon or short_wait

    if not should_check:
        json.dump({"decision": "allow"}, sys.stdout)
        sys.stdout.write("\\n")
        return 0

    try:
        min_free_mb = int(os.environ.get("HEYEDDI_MIN_FREE_MB", "4096"))
    except ValueError:
        min_free_mb = 4096

    free_mb = _mem_available_mb()
    if free_mb is not None and free_mb < min_free_mb:
        out = {
            "decision": "deny",
            "reason": (
                f"Only {free_mb} MB of memory is available (minimum {min_free_mb} MB). "
                "Wait for a running job to finish, or stop one, before starting another "
                "background shell or subagent."
            ),
        }
    else:
        out = {"decision": "allow"}

    json.dump(out, sys.stdout)
    sys.stdout.write("\\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''

HOOK_FINISH_GUARD = '''#!/usr/bin/env python3
"""Antigravity Stop hook adapter for HeyEddi finish_guard."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _scripts_dir(skill: str, marker: str) -> Path:
    env_dir = os.environ.get("HEYEDDI_SKILLS_DIR", "").strip()
    bases: list[Path] = []
    if env_dir:
        bases.append(Path(env_dir).expanduser())
    home = Path.home()
    bases.extend([
        home / ".agents" / "skills",
        home / ".claude" / "skills",
        home / ".cursor" / "skills",
    ])
    for base in bases:
        candidate = base / skill / "scripts"
        if (candidate / marker).is_file():
            return candidate
    return home / ".agents" / "skills" / skill / "scripts"


def main() -> int:
    scripts_dir = _scripts_dir("heyeddi", "finish_guard.py")
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))

    import finish_guard

    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
    except (ValueError, OSError):
        payload = {}
    if not isinstance(payload, dict):
        payload = {}

    termination_reason = str(payload.get("terminationReason") or "")
    continuation_active = bool(payload.get("continuationActive"))

    if termination_reason != "NO_TOOL_CALL" or continuation_active:
        json.dump({}, sys.stdout)
        sys.stdout.write("\\n")
        return 0

    event = {
        "session_id": str(payload.get("conversationId") or ""),
        "cwd": str(payload.get("cwd") or "."),
        "stop_hook_active": continuation_active,
    }
    reason = finish_guard.decide(event)
    if reason:
        json.dump({"decision": "continue", "reason": reason}, sys.stdout)
    else:
        json.dump({}, sys.stdout)
    sys.stdout.write("\\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''


def _load_version() -> str:
    try:
        data = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        return str(data.get("version") or "1.0.0")
    except (OSError, ValueError):
        return "1.0.0"


def _render_rules() -> str:
    raw = AGENTS_TEMPLATE_PATH.read_text(encoding="utf-8")
    body = raw.replace(START_MARKER, "").replace(END_MARKER, "").strip()
    body = body.replace(
        "Managed by `@heyeddi` sync / auto-sync. Edit outside this block freely; content between the markers is replaced on sync.",
        "Managed by `install_antigravity_plugin.py`.",
    ).strip()
    rules = (
        "---\n"
        "trigger: always_on\n"
        "---\n\n"
        "# HeyEddi Global Rules (Antigravity)\n\n"
        f"{body}\n\n"
        f"{MACHINE_LIMITS_SECTION}"
    )
    encoded = rules.encode("utf-8")
    if len(encoded) >= MAX_RULES_BYTES:
        raise ValueError(f"Generated rules/AGENTS.md is {len(encoded)} bytes (limit < {MAX_RULES_BYTES})")
    return rules


def _render_hooks_json() -> str:
    config = {
        "heyeddi-session-start": {
            "SessionStart": [
                {
                    "type": "command",
                    "command": "python3 ./hooks/agy_session_start.py",
                    "timeout": 30,
                }
            ]
        },
        "heyeddi-local-first-gate": {
            "PreToolUse": [
                {
                    "matcher": "run_command",
                    "hooks": [
                        {
                            "type": "command",
                            "command": "python3 ./hooks/agy_before_shell.py",
                            "timeout": 15,
                        }
                    ],
                },
                {
                    "matcher": "call_mcp_tool",
                    "hooks": [
                        {
                            "type": "command",
                            "command": "python3 ./hooks/agy_before_mcp.py",
                            "timeout": 15,
                        }
                    ],
                },
            ]
        },
        "heyeddi-worktree-guard": {
            "PreToolUse": [
                {
                    "matcher": "run_command|edit_file|write_file",
                    "hooks": [
                        {
                            "type": "command",
                            "command": "python3 ./hooks/agy_worktree_guard.py",
                            "timeout": 15,
                        }
                    ],
                }
            ]
        },
        "heyeddi-machine-limits": {
            "PreToolUse": [
                {
                    "matcher": "run_command|invoke_subagent",
                    "hooks": [
                        {
                            "type": "command",
                            "command": "python3 ./hooks/agy_limit_background.py",
                            "timeout": 10,
                        }
                    ],
                }
            ]
        },
        "heyeddi-finish-guard": {
            "Stop": [
                {
                    "type": "command",
                    "command": "python3 ./hooks/agy_finish_guard.py",
                    "timeout": 15,
                }
            ]
        },
    }
    return json.dumps(config, indent=2) + "\n"


def build_files(plugin_name: str) -> dict[str, str]:
    manifest = {
        "name": plugin_name,
        "displayName": "HeyEddi Global Gates and Rules",
        "version": _load_version(),
        "description": (
            "Global HeyEddi always-on rules, session-start setup and context recall, "
            "local-first shell and MCP permission gates, worktree ownership guard, "
            "machine memory guard, and finish guard for Antigravity."
        ),
    }
    return {
        "plugin.json": json.dumps(manifest, indent=2) + "\n",
        "rules/AGENTS.md": _render_rules(),
        "hooks.json": _render_hooks_json(),
        "hooks/agy_session_start.py": HOOK_SESSION_START,
        "hooks/agy_before_shell.py": HOOK_BEFORE_SHELL,
        "hooks/agy_before_mcp.py": HOOK_BEFORE_MCP,
        "hooks/agy_worktree_guard.py": HOOK_WORKTREE_GUARD,
        "hooks/agy_limit_background.py": HOOK_LIMIT_BACKGROUND,
        "hooks/agy_finish_guard.py": HOOK_FINISH_GUARD,
    }


def check_plugin(plugin_dir: Path, files: dict[str, str]) -> list[str]:
    problems: list[str] = []
    for rel, expected in sorted(files.items()):
        target = plugin_dir / rel
        if not target.is_file():
            problems.append(f"missing: {rel}")
        elif target.read_text(encoding="utf-8") != expected:
            problems.append(f"stale: {rel}")
    return problems


def install_plugin(plugin_dir: Path, files: dict[str, str]) -> list[str]:
    written: list[str] = []
    for rel, content in sorted(files.items()):
        target = plugin_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.is_file() or target.read_text(encoding="utf-8") != content:
            target.write_text(content, encoding="utf-8")
            written.append(rel)
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Install or verify the HeyEddi global plugin for Antigravity"
    )
    parser.add_argument(
        "--antigravity-dir",
        default="",
        help="Override ~/.gemini/config (used by tests)",
    )
    parser.add_argument(
        "--plugin-name",
        default=DEFAULT_PLUGIN_NAME,
        help="Plugin folder and manifest name (default: heyeddi-global)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit 1 if any managed plugin file is missing or stale",
    )
    args = parser.parse_args(argv)

    if not PLUGIN_NAME_RE.fullmatch(args.plugin_name):
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": f"invalid plugin name {args.plugin_name!r}; expected lowercase kebab-case",
                }
            )
        )
        return 2

    root = Path(args.antigravity_dir).expanduser() if args.antigravity_dir else Path.home() / ".gemini" / "config"
    plugin_dir = root / "plugins" / args.plugin_name
    files = build_files(args.plugin_name)

    if args.check:
        problems = check_plugin(plugin_dir, files)
        print(
            json.dumps(
                {
                    "ok": not problems,
                    "pluginDir": str(plugin_dir),
                    "problems": problems,
                },
                indent=2,
            )
        )
        return 1 if problems else 0

    written = install_plugin(plugin_dir, files)
    print(
        json.dumps(
            {
                "ok": True,
                "pluginDir": str(plugin_dir),
                "written": written,
                "files": sorted(files),
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
