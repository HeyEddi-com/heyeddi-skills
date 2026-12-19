#!/usr/bin/env python3
"""The settings a skill reads, checked when the skill activates. Copied into each skill's scripts/.

Every key a skill reads from `.heyeddi/stack.json` (project) or `~/.heyeddi/preferences.json`
(person) is listed once in KEYS below. A skill names the keys it reads in its manifest.json
`settings` list. On activation it runs:

    python3 scripts/_skill_settings.py --project-root .

and gets each value with where it came from:

    {"skill": "pre-merge-gate", "stack_json": "/abs/.heyeddi/stack.json",
     "settings": {"git.pr_base": {"value": "main", "source": "project"}, ...},
     "invalid": [], "unknown": []}

Order: the project's stack.json, then preferences.json (person keys only), then what git says,
then the default. A missing key is never an error. Exit 1 only when a value is invalid, naming
the key, the file, and what is allowed. Nothing is written: `@heyeddi-setup` write_setup changes values.

`--all` checks every key present in stack.json instead of one skill's list. Inside a linked
worktree without its own stack.json, the main checkout's copy is read.

The template is templates/skill/scripts/_skill_settings.py; every copy must match it byte for byte.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from datetime import date
from pathlib import Path
from typing import Any

# kind: enum (choices), str, bool, int_port, str_list, permissions, targets, workflow, date, version, ai.
# scope: project keys live in stack.json; person keys may also come from preferences.json.
# default: a value, or "@<key>" to reuse another key's resolved value.
KEYS: dict[str, dict[str, Any]] = {
    "git.preset": {"kind": "enum", "choices": ("main_staging_dev", "main_dev", "custom"), "default": "custom"},
    "git.default_branch": {"kind": "str", "default": "@detect.default_branch"},
    "git.pr_base": {"kind": "str", "default": "@git.default_branch"},
    "git.environments.production": {"kind": "str", "default": "@git.default_branch"},
    "git.environments.staging": {"kind": "str", "default": "@git.default_branch"},
    "git.environments.dev": {"kind": "str", "nullable": True, "default": None},
    "git.worktrees": {"kind": "bool", "default": False},
    "git.worktree_root": {"kind": "str", "scope": "person", "default": "~/Documents/HeyEddi/worktrees"},
    "git.custom_workflow": {"kind": "workflow", "default": None},
    "agent.preset": {"kind": "enum", "choices": ("cautious", "balanced", "autonomous"), "default": "balanced"},
    "agent.permissions": {"kind": "permissions", "default": {}},
    "targets": {"kind": "targets", "default": {}},
    "ai": {"kind": "ai", "default": {}},
    "project": {"kind": "project", "default": {}},
    "skills": {"kind": "skills", "default": {}},
    "environments": {"kind": "environments", "default": {}},
    "deploy": {"kind": "deploy", "default": {}},
    "testing": {"kind": "testing", "default": {}},
    "commands": {"kind": "commands", "default": {}},
    "map": {"kind": "map", "default": {}},
    "connectors": {"kind": "connectors", "default": {}},
    "tools": {"kind": "tools", "default": {}},
    "data": {"kind": "data", "default": {}},
    "design.penpot": {"kind": "enum", "choices": ("auto", "on", "off"), "default": "auto"},
    "communication.mode": {
        "kind": "enum", "choices": ("direct", "explain", "audhd", "caveman"), "scope": "person", "default": "direct",
    },
    "backlog.provider": {"kind": "enum", "choices": ("local", "mcp"), "default": "local"},
    "backlog.mcp.server": {"kind": "str", "default": None},
    "backlog.mcp.project": {"kind": "str", "default": None},
    "docs.provider": {"kind": "enum", "choices": ("repo", "mcp", "external"), "default": "repo"},
    "docs.keep": {"kind": "str_list", "default": ["README.md", ".heyeddi/product.md", ".heyeddi/docs/"]},
    "docs.location": {"kind": "str", "default": None},
    "docs.mcp.server": {"kind": "str", "default": None},
    "docs.mcp.space": {"kind": "str", "default": None},
    "frontend": {"kind": "enum", "choices": ("vue", "flutter"), "default": None},
    "backends": {"kind": "enum_list", "choices": ("fastapi", "firebase"), "default": []},
    "api_port": {"kind": "int_port", "default": 8090},
    "web_port": {"kind": "int_port", "default": None},
    "setup.version": {"kind": "version", "default": 1},
    "setup.updated": {"kind": "date", "default": None},
}

# Accepted so old files stay valid; nothing reads them. Never listed in a manifest.
LEGACY: dict[str, dict[str, Any]] = {
    "agent.commit": {"kind": "enum", "choices": ("ask", "auto")},
    "agent.push": {"kind": "enum", "choices": ("ask", "auto")},
    "design.taste": {"kind": "enum", "choices": ("on",)},
    "backend": {"kind": "enum", "choices": ("fastapi", "firebase")},
}

PERMISSION_ACTIONS = ("commit", "push", "push_protected", "pr", "merge", "release", "read_costly")
PERMISSION_ENVS = ("dev", "staging", "prod")
PERMISSION_LEVELS = ("auto", "ask", "deny")
AI_TIERS = ("route", "work", "plan", "deep")
AI_THINKING = ("off", "minimal", "low", "medium", "high", "xhigh", "max")
PROJECT_KINDS = ("web-app", "api", "mobile-app", "library", "cli", "site", "infra", "monorepo", "other")
OVERLAP_POLICIES = ("heyeddi", "third_party", "explicit")
ENV_KINDS = ("local", "dev", "staging", "prod")
ENV_ACCESS = ("full", "read-only")
DEPLOY_METHODS = ("ci", "git-push", "cli", "manual")
DEPLOY_APPROVALS = ("auto", "ask", "user")
CONNECTOR_KINDS = (
    "crm", "email", "calendar", "docs", "sheets", "analytics", "social", "support", "billing", "ticketing",
    "code-host", "monitoring", "warehouse", "chat", "meetings", "ads", "enrichment",
)
CONNECTOR_ACCESS = ("none", "read", "draft", "write")
TOOL_JOBS = ("competitor-ads", "market-voice", "video-data", "intent-signals", "ocr", "seo", "pricing", "copy", "trends", "archive")
TOOL_KINDS = ("source", "cli", "skill", "mcp", "service")
TOOL_ACCOUNTS = ("none", "free-tier", "free-trial", "paid")
TOOL_STATES = ("ready", "installed", "not-signed-up", "off")
DATA_TYPES = ("leads", "touches", "drafts", "evidence", "metrics", "revenue", "backlog", "incidents", "content", "documents")
DATA_PLACES = ("repo",) + CONNECTOR_KINDS
TEST_LAYERS = ("unit", "integration", "component", "e2e", "smoke", "visual", "contract", "security", "load")
# Object keys whose nested paths (deploy.targets.prod.method) validate through the parent.
OBJECT_KEYS = ("project", "skills", "environments", "deploy", "testing", "commands", "map", "connectors", "tools", "data")
PERSON_KEYS = tuple(k for k, spec in KEYS.items() if spec.get("scope") == "person")


def _nonempty(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _check_permissions(value: Any) -> str | None:
    if not isinstance(value, dict):
        return "an object of action: level"
    for key, level in value.items():
        if key in ("read", "write"):
            if not isinstance(level, dict) or any(
                env not in PERMISSION_ENVS or lv not in PERMISSION_LEVELS for env, lv in level.items()
            ):
                return f"{key} maps {', '.join(PERMISSION_ENVS)} to one of {', '.join(PERMISSION_LEVELS)}"
        elif key not in PERMISSION_ACTIONS:
            return f"actions are {', '.join(PERMISSION_ACTIONS)}, read, write (got {key})"
        elif level not in PERMISSION_LEVELS:
            return f"{key} is one of {', '.join(PERMISSION_LEVELS)}"
    return None


def _check_targets(value: Any) -> str | None:
    if not isinstance(value, dict):
        return 'an object like {"prod": ["acme-prod"], "staging": ["acme-stg"]}'
    for env, names in value.items():
        if env not in PERMISSION_ENVS:
            return f"keys are {', '.join(PERMISSION_ENVS)} (got {env})"
        if not isinstance(names, list) or not all(_nonempty(n) for n in names):
            return f"{env} is a list of non-empty names"
    return None


def _iso_date(value: Any) -> bool:
    try:
        date.fromisoformat(value)
    except (TypeError, ValueError):
        return False
    return True


def _positive(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0


def _check_ai_row(row: Any) -> str | None:
    if not isinstance(row, dict):
        return "an object with model, thinking, input_usd, output_usd and checked"
    levels = row.get("thinking")
    for key, ok, want in (
        ("model", _nonempty(row.get("model")), "a non-empty string"),
        ("thinking", isinstance(levels, list) and bool(levels) and all(v in AI_THINKING for v in levels),
         f"a non-empty list of {', '.join(AI_THINKING)}"),
        ("input_usd", _positive(row.get("input_usd")), "a number above 0"),
        ("output_usd", _positive(row.get("output_usd")), "a number above 0"),
        ("checked", _iso_date(row.get("checked")), "a date like 2026-12-07"),
        ("sunset", row.get("sunset") is None or _iso_date(row["sunset"]), "null or a date like 2026-12-31"),
        ("note", row.get("note") is None or isinstance(row["note"], str), "a string"),
    ):
        if not ok:
            return f"{key} is {want}"
    extra = sorted(set(row) - {"model", "thinking", "input_usd", "output_usd", "checked", "sunset", "note"})
    return f"{extra[0]} is not a model field" if extra else None


def _check_ai(value: Any) -> str | None:
    if not isinstance(value, dict):
        return "an object with provider, max_age_days and providers"
    extra = sorted(set(value) - {"provider", "max_age_days", "providers"})
    if extra:
        return f"an object where {extra[0]} is not an ai field"
    if "provider" in value and not _nonempty(value["provider"]):
        return "an object where provider is a non-empty string"
    days = value.get("max_age_days", 1)
    if not isinstance(days, int) or isinstance(days, bool) or days < 1:
        return "an object where max_age_days is a whole number above 0"
    providers = value.get("providers", {})
    if not isinstance(providers, dict):
        return "an object where providers maps a provider name to docs and tiers"
    for name, entry in providers.items():
        where = f"providers.{name}"
        if not _nonempty(name) or not isinstance(entry, dict) or set(entry) - {"docs", "tiers"}:
            return f"an object where {where} has only docs and tiers"
        docs = entry.get("docs")
        if docs is not None and not (isinstance(docs, str) and docs.startswith("https://")):
            return f"an object where {where}.docs is an https URL"
        tiers = entry.get("tiers", {})
        if not isinstance(tiers, dict):
            return f"an object where {where}.tiers maps a tier to a model"
        for tier, row in tiers.items():
            if tier not in AI_TIERS:
                return f"an object where {where}.tiers has {tier}; tiers are {', '.join(AI_TIERS)}"
            problem = _check_ai_row(row)
            if problem:
                return f"an object where {where}.tiers.{tier}.{problem}"
    return None


def _only(value: dict[str, Any], allowed: tuple[str, ...], what: str) -> str | None:
    extra = sorted(set(value) - set(allowed))
    return f"{what} has only {', '.join(allowed)} (got {extra[0]})" if extra else None


def _opt_str(row: dict[str, Any], key: str, what: str) -> str | None:
    return None if row.get(key) is None or _nonempty(row[key]) else f"{what}.{key} is a non-empty string"


def _opt_list(row: dict[str, Any], key: str, what: str) -> str | None:
    value = row.get(key)
    ok = value is None or (isinstance(value, list) and all(_nonempty(v) for v in value))
    return None if ok else f"{what}.{key} is a list of non-empty strings"


def _opt_enum(row: dict[str, Any], key: str, choices: tuple[str, ...], what: str) -> str | None:
    return None if row.get(key) is None or row[key] in choices else f"{what}.{key} is one of {', '.join(choices)}"


def _first(*checks: str | None) -> str | None:
    return next((c for c in checks if c), None)


def _check_project(value: Any) -> str | None:
    if not isinstance(value, dict):
        return "an object with name, about, kind and stacks"
    return _first(
        _only(value, ("name", "about", "kind", "stacks"), "project"),
        _opt_str(value, "name", "project"),
        _opt_str(value, "about", "project"),
        _opt_enum(value, "kind", PROJECT_KINDS, "project"),
        _opt_list(value, "stacks", "project"),
    )


def _check_skills(value: Any) -> str | None:
    if not isinstance(value, dict):
        return "an object with packages, disabled, prefer and overlap_policy"
    prefer = value.get("prefer", {})
    if not isinstance(prefer, dict) or not all(_nonempty(k) and _nonempty(v) for k, v in prefer.items()):
        return "an object where skills.prefer maps a capability to a skill name"
    return _first(
        _only(value, ("packages", "disabled", "prefer", "overlap_policy"), "skills"),
        _opt_list(value, "packages", "skills"),
        _opt_list(value, "disabled", "skills"),
        _opt_enum(value, "overlap_policy", OVERLAP_POLICIES, "skills"),
    )


def _check_environments(value: Any) -> str | None:
    if not isinstance(value, dict):
        return 'an object like {"staging": {"kind": "staging", "url": "https://stg.example.com"}}'
    for name, row in value.items():
        what = f"environments.{name}"
        if not _nonempty(name) or not isinstance(row, dict):
            return f"{what} is an object with kind, url, branch, access and login"
        kind = row.get("kind")
        problem = _first(
            _only(row, ("kind", "url", "branch", "access", "login"), what),
            None if kind in ENV_KINDS else f"{what}.kind is one of {', '.join(ENV_KINDS)}",
            _opt_str(row, "branch", what), _opt_str(row, "login", what),
            _opt_enum(row, "access", ENV_ACCESS, what),
            None if row.get("url") is None or (_nonempty(row["url"]) and row["url"].startswith(("http://", "https://")))
            else f"{what}.url starts with http:// or https://",
            # testing.md: a hosted environment is looked at, never written to.
            f"{what}.access is read-only: only a local environment may be full (reference/testing.md)"
            if row.get("access") == "full" and kind != "local" else None,
        )
        if problem:
            return problem
    return None


def _check_deploy(value: Any) -> str | None:
    if not isinstance(value, dict):
        return "an object with strategy and targets"
    problem = _first(_only(value, ("strategy", "targets"), "deploy"), _opt_enum(value, "strategy", DEPLOY_METHODS + ("none",), "deploy"))
    if problem:
        return problem
    targets = value.get("targets", {})
    if not isinstance(targets, dict):
        return "an object where deploy.targets maps an environment to how it is deployed"
    for env, row in targets.items():
        what = f"deploy.targets.{env}"
        if not _nonempty(env) or not isinstance(row, dict):
            return f"{what} is an object with method, trigger, command, approval, verify and rollback"
        problem = _first(
            _only(row, ("method", "trigger", "command", "approval", "verify", "rollback"), what),
            None if row.get("method") in DEPLOY_METHODS else f"{what}.method is one of {', '.join(DEPLOY_METHODS)}",
            _opt_enum(row, "approval", DEPLOY_APPROVALS, what),
            *(_opt_str(row, key, what) for key in ("trigger", "command", "verify", "rollback")),
        )
        if problem:
            return problem
    return None


def _check_testing(value: Any) -> str | None:
    if not isinstance(value, dict):
        return "an object with layers and environments"
    problem = _only(value, ("layers", "environments"), "testing")
    if problem:
        return problem
    layers = value.get("layers", {})
    if not isinstance(layers, dict):
        return "an object where testing.layers maps a layer to its command"
    for layer, row in layers.items():
        what = f"testing.layers.{layer}"
        if layer not in TEST_LAYERS or not isinstance(row, dict):
            return f"{what} is an object; layers are {', '.join(TEST_LAYERS)}"
        problem = _first(_only(row, ("command", "paths"), what), _opt_str(row, "command", what), _opt_list(row, "paths", what))
        if problem or not row.get("command"):
            return problem or f"{what}.command is a non-empty string"
    envs = value.get("environments", {})
    if not isinstance(envs, dict):
        return "an object where testing.environments maps an environment to its layers"
    for env, row in envs.items():
        what = f"testing.environments.{env}"
        if not _nonempty(env) or not isinstance(row, dict):
            return f"{what} is an object with layers and login"
        names = row.get("layers")
        problem = _first(
            _only(row, ("layers", "login"), what),
            None if isinstance(names, list) and all(n in TEST_LAYERS for n in names)
            else f"{what}.layers is a list of {', '.join(TEST_LAYERS)}",
            _opt_str(row, "login", what),
        )
        if problem:
            return problem
    return None


def _check_commands(value: Any) -> str | None:
    """commands.<name>: the shell command that does it (install, dev, build, lint, ...). Tests live in `testing`."""
    if not isinstance(value, dict):
        return 'an object like {"install": "uv sync", "lint": "ruff check ."}'
    for name, command in value.items():
        if not _nonempty(name) or name in TEST_LAYERS or not _nonempty(command):
            return (f"commands.{name} is a non-empty command string" if name not in TEST_LAYERS
                    else f"commands.{name}: test commands belong in testing.layers.{name}.command")
    return None


def _check_map(value: Any) -> str | None:
    """map.<name>: {path|url, about}, something an agent should open, and why.

    path: a file or folder, relative to the repo. url: https docs index (llms.txt style) whose host the doc reader may fetch.
    """
    if not isinstance(value, dict):
        return 'an object like {"architecture": {"path": "docs/architecture.md", "about": "modules and data flow"}}'
    for name, row in value.items():
        what = f"map.{name}"
        if not _nonempty(name) or not isinstance(row, dict):
            return f"{what} is an object with path (or url) and about"
        path, url = row.get("path"), row.get("url")
        if _nonempty(path) == _nonempty(url):
            return f"{what} has exactly one of path or url"
        problem = _first(
            _only(row, ("path", "url", "about"), what),
            None if not _nonempty(path) or not (path.startswith(("/", "~")) or ".." in Path(path).parts)
            else f"{what}.path is relative to the repo, without .. (got {path})",
            None if not _nonempty(url) or (url.startswith("https://") and " " not in url)
            else f"{what}.url is an https:// link (got {url})",
            None if _nonempty(row.get("about")) else f"{what}.about is one line saying when to open it",
        )
        if problem:
            return problem
    return None


def _check_connectors(value: Any) -> str | None:
    """connectors.<kind>: {app, access}. access defaults to read when an app of that kind is connected."""
    if not isinstance(value, dict):
        return "an object that maps a connector kind to {app, access}"
    for kind, row in value.items():
        what = f"connectors.{kind}"
        if kind not in CONNECTOR_KINDS or not isinstance(row, dict):
            return f"{what} is an object; kinds are {', '.join(CONNECTOR_KINDS)}"
        problem = _first(_only(row, ("app", "access"), what), _opt_str(row, "app", what))
        if problem:
            return problem
        if row.get("access", "read") not in CONNECTOR_ACCESS:
            return f"{what}.access is one of {', '.join(CONNECTOR_ACCESS)}"
    return None


def _check_tools(value: Any) -> str | None:
    """tools.<name>: state in this project. The hub catalog (reference/tools.json) holds what each tool is and where to get it.

    key_env is the NAME of an environment variable. A value never goes in stack.json.
    """
    if not isinstance(value, dict):
        return "an object that maps a tool name to {job, state, key_env, ...}"
    for name, row in value.items():
        what = f"tools.{name}"
        if not isinstance(row, dict):
            return f"{what} is an object"
        problem = _first(
            _only(row, ("job", "kind", "account", "state", "key_env", "get", "use_when"), what),
            _opt_enum(row, "job", TOOL_JOBS, what), _opt_enum(row, "kind", TOOL_KINDS, what),
            _opt_enum(row, "account", TOOL_ACCOUNTS, what), _opt_enum(row, "state", TOOL_STATES, what),
            _opt_str(row, "get", what), _opt_str(row, "use_when", what),
        )
        if problem:
            return problem
        key_env = row.get("key_env")
        if key_env is not None and not (isinstance(key_env, str) and re.fullmatch(r"[A-Z][A-Z0-9_]{1,63}", key_env)):
            return f"{what}.key_env is the NAME of an env var, like VIRLO_API_KEY (never the key itself)"
    return None


def _check_data(value: Any) -> str | None:
    """data.<type>: {read_from, write_to}; each is repo or a connector kind. repo is the default."""
    if not isinstance(value, dict):
        return "an object that maps a data type to {read_from, write_to}"
    for dtype, row in value.items():
        what = f"data.{dtype}"
        if dtype not in DATA_TYPES or not isinstance(row, dict):
            return f"{what} is an object; types are {', '.join(DATA_TYPES)}"
        problem = _only(row, ("read_from", "write_to"), what)
        if problem:
            return problem
        for key in ("read_from", "write_to"):
            if row.get(key, "repo") not in DATA_PLACES:
                return f"{what}.{key} is repo or a connector kind ({', '.join(CONNECTOR_KINDS)})"
    return None


def _problem(spec: dict[str, Any], value: Any) -> str | None:
    """What is wrong with `value`, or None when it is valid."""
    kind = spec["kind"]
    if value is None and (spec.get("nullable") or kind == "workflow"):
        return None
    if kind == "enum":
        return None if value in spec["choices"] else f"one of {', '.join(spec['choices'])}"
    if kind == "enum_list":
        ok = isinstance(value, list) and all(v in spec["choices"] for v in value)
        return None if ok else f"a list of {', '.join(spec['choices'])}"
    if kind == "str":
        return None if _nonempty(value) else "a non-empty string"
    if kind == "workflow":
        return None if isinstance(value, str) else "null or a short description"
    if kind == "bool":
        return None if isinstance(value, bool) else "true or false"
    if kind == "int_port":
        ok = isinstance(value, int) and not isinstance(value, bool) and 1 <= value <= 65535
        return None if ok else "a port number from 1 to 65535"
    if kind == "str_list":
        ok = isinstance(value, list) and all(_nonempty(v) for v in value)
        return None if ok else "a list of paths"
    if kind == "version":
        ok = isinstance(value, int) and not isinstance(value, bool) and value >= 1
        return None if ok else "a positive whole number"
    if kind == "date":
        return None if _nonempty(value) else "a date like 2026-12-01"
    if kind == "permissions":
        return _check_permissions(value)
    if kind == "targets":
        return _check_targets(value)
    if kind == "ai":
        return _check_ai(value)
    if kind in OBJECT_KEYS:
        return globals()[f"_check_{kind}"](value)
    raise ValueError(f"unknown kind {kind}")


def validate(path: str, value: Any) -> str | None:
    """None when `value` is valid for `path`, else a message naming the key and what it takes."""
    spec = KEYS.get(path) or LEGACY.get(path)
    if spec is None and path.startswith("targets."):
        return validate("targets", {path.split(".", 1)[1]: value})
    head = path.split(".", 1)[0]
    if spec is None and head in OBJECT_KEYS and "." in path:
        nested: Any = value
        for part in reversed(path.split(".")[1:]):
            nested = {part: nested}
        return validate(head, nested)
    if spec is None and path.startswith("agent.permissions."):
        rest = path.split(".", 2)[2]
        head, _, env = rest.partition(".")
        return validate("agent.permissions", {head: {env: value} if env else value})
    if spec is None:
        return f"unknown key: {path}"
    problem = _problem(spec, value)
    if problem is None:
        return None
    # Object checks name the exact field (deploy.targets.prod.method is ...): do not wrap that again.
    if spec["kind"] in OBJECT_KEYS and problem.startswith((f"{path}.", f"{path} ")):
        return problem
    return f"{path} must be {problem}"


def get_path(data: Any, path: str) -> Any:
    for part in path.split("."):
        if not isinstance(data, dict) or part not in data:
            return None
        data = data[part]
    return data


def _has_path(data: Any, path: str) -> bool:
    for part in path.split("."):
        if not isinstance(data, dict) or part not in data:
            return False
        data = data[part]
    return True


def leaves(data: dict[str, Any], prefix: str = "") -> list[str]:
    """Dotted paths in `data`, stopping at a registered key."""
    out: list[str] = []
    for key, value in data.items():
        path = f"{prefix}{key}"
        if path in KEYS or path in LEGACY or not isinstance(value, dict) or not value:
            out.append(path)
        else:
            out.extend(leaves(value, f"{path}."))
    return out


def _main_checkout(start: Path) -> Path | None:
    for folder in (start, *start.parents):
        marker = folder / ".git"
        if marker.is_file():
            gitdir = marker.read_text(encoding="utf-8").removeprefix("gitdir:").strip()
            linked = (folder / gitdir).resolve()
            return linked.parents[2] if linked.parent.name == "worktrees" else None
        if marker.exists():
            return None
    return None


def find_stack(root: Path) -> Path | None:
    """The nearest .heyeddi/stack.json walking up; in a linked worktree without one, the main checkout's."""
    root = root.resolve()
    for folder in (root, *root.parents):
        candidate = folder / ".heyeddi" / "stack.json"
        if candidate.is_file():
            return candidate
        if (folder / ".git").exists():
            break
    main = _main_checkout(root)
    if main is not None and (main / ".heyeddi" / "stack.json").is_file():
        return main / ".heyeddi" / "stack.json"
    return None


def prefs_path() -> Path:
    base = os.environ.get("HEYEDDI_HOME") or str(Path.home() / ".heyeddi")
    return Path(base).expanduser() / "preferences.json"


def _read(path: Path | None) -> tuple[dict[str, Any], str | None]:
    if path is None or not path.is_file():
        return {}, None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return {}, f"{path} is not valid JSON: {exc}"
    if not isinstance(data, dict):
        return {}, f"{path} must hold a JSON object"
    return data, None


def _git_default_branch(root: Path) -> str | None:
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "symbolic-ref", "--short", "refs/remotes/origin/HEAD"],
            capture_output=True, text=True, timeout=5, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    name = out.stdout.strip().removeprefix("origin/")
    return name if out.returncode == 0 and name else None


def resolve(root: Path, keys: list[str]) -> dict[str, Any]:
    """Each key's value and source, plus invalid values and unknown keys."""
    stack_file = find_stack(root)
    stack, stack_err = _read(stack_file)
    personal, prefs_err = _read(prefs_path())
    invalid: list[str] = [e for e in (stack_err,) if e]
    unknown = [k for k in keys if k not in KEYS]
    settings: dict[str, dict[str, Any]] = {}

    def one(key: str) -> dict[str, Any]:
        if key in settings:
            return settings[key]
        spec = KEYS[key]
        found: dict[str, Any] | None = None
        if _has_path(stack, key):
            value = get_path(stack, key)
            problem = validate(key, value)
            if problem:
                invalid.append(f"{problem} (got {json.dumps(value)} in {stack_file})")
            found = {"value": value, "source": "project"}
        elif spec.get("scope") == "person" and _has_path(personal, key):
            value = get_path(personal, key)
            if validate(key, value) is None:  # a broken personal value never blocks a project
                found = {"value": value, "source": "personal"}
        if found is None:
            default = spec["default"]
            if default == "@detect.default_branch":
                branch = _git_default_branch(root)
                found = {"value": branch or "main", "source": "git" if branch else "default"}
            elif isinstance(default, str) and default.startswith("@"):
                found = {"value": one(default[1:])["value"], "source": "default"}
            else:
                found = {"value": default, "source": "default"}
        settings[key] = found
        return found

    for key in keys:
        if key in KEYS:
            one(key)
    return {
        "stack_json": str(stack_file) if stack_file else None,
        "preferences_json": str(prefs_path()),
        "settings": {k: settings[k] for k in keys if k in settings},
        "invalid": invalid,
        "unknown": unknown,
        "notes": [prefs_err] if prefs_err else [],
    }


def check_all(root: Path) -> dict[str, Any]:
    """Every key present in stack.json: invalid values fail, keys nobody reads are listed."""
    stack_file = find_stack(root)
    stack, err = _read(stack_file)
    present = leaves(stack)
    result = resolve(root, [k for k in present if k in KEYS])
    unknown = [k for k in present if k not in KEYS and k not in LEGACY]
    for key in present:
        if key in LEGACY or key.startswith(("targets.", "agent.permissions.")):
            problem = validate(key, get_path(stack, key))
            if problem:
                result["invalid"].append(f"{problem} (in {stack_file})")
    result["unknown"] = unknown
    if err and err not in result["invalid"]:
        result["invalid"].insert(0, err)
    return result


def skill_keys(skill_dir: Path) -> list[str]:
    try:
        manifest = json.loads((skill_dir / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    keys = manifest.get("settings") or []
    return [k for k in keys if isinstance(k, str)]


def report(root: Path, skill_dir: Path | None) -> dict[str, Any]:
    if skill_dir is None:
        return {"skill": None, **check_all(root)}
    return {"skill": skill_dir.name, **resolve(root, skill_keys(skill_dir))}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Show and check the settings this skill reads.")
    parser.add_argument("--project-root", default=".")
    parser.add_argument("--skill-dir", default=None, help="Skill folder (default: the one holding this script)")
    parser.add_argument("--all", action="store_true", help="Check every key in stack.json instead of one skill's list")
    args = parser.parse_args(argv)
    root = Path(args.project_root).resolve()
    skill_dir = None if args.all else Path(args.skill_dir or Path(__file__).resolve().parent.parent)
    out = report(root, skill_dir)
    print(json.dumps(out, indent=2))
    if out["invalid"]:
        print("Invalid settings. Fix them with @heyeddi-setup write_setup.py:", file=sys.stderr)
        for line in out["invalid"]:
            print(f"- {line}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
