#!/usr/bin/env python3
"""HeyEddi package orchestrator: what is installed, what overlaps, what this project should have.

  scan        every installed skill (project, user, plugins), HeyEddi or not, with its package
  overlaps    skills that do the same job, with a winner and a stack.json patch
  recommend   packages to install, overlaps to settle, and stack.json blocks for this project
  check       cross-field problems in .heyeddi/stack.json (deploy, testing, environments, skills)
  tools       research tools and skills: what, cost, where to get, state here; --job picks the best
  connectors  which business apps are connected (CRM, mail, analytics ...) and what each skill does with them
  suggest     other people's plugins worth installing next to HeyEddi packages (sales, marketing, ...)
  brief       a short summary of the project for the start of a session
  apply       write the proposed blocks into stack.json (only keys not set yet; --write to save)

Output is JSON; `--md` prints the same as a short report. Nothing is installed or deleted.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import _inventory
import _index
import _overlap
import _profile
import _connectors
import _tools
import _data_routes
import _suggest
import _skill_settings as settings
from _skill_cli import emit, fail

PRODUCT_KINDS = ("web-app", "mobile-app", "site")


def load_stack(root: Path) -> tuple[dict[str, Any], Path | None]:
    path = settings.find_stack(root)
    data, err = settings._read(path)  # noqa: SLF001: shared reader, same errors as every skill
    if err:
        fail(err)
    return data, path


def inventory(args: argparse.Namespace, root: Path) -> dict[str, Any]:
    home = None if args.scope == "project" else Path(args.home).expanduser() if args.home else Path.home()
    return _inventory.scan(root, home, args.scope)


def wanted_packages(profile: dict[str, Any], deploy_seen: bool) -> dict[str, str]:
    """package id -> why. Rules read the profile; each reason names what was found."""
    stacks = set(profile["project"]["stacks"])
    kind = profile["project"]["kind"]
    ev = profile["evidence"]
    want: dict[str, str] = {"core": "every HeyEddi project", "review": "every code project gets PR review and response"}
    if kind in PRODUCT_KINDS:
        want["product"] = f"project kind is {kind}"
        want["design"] = f"project kind is {kind}"
    if "vue" in stacks:
        want["vue-ui"] = f"vue found in {ev.get('vue', 'package.json')}"
    if "vue" in stacks and stacks & {"fastapi", "firebase"} or {"fastapi", "firebase"} <= stacks:
        want["web-engineering"] = "Vue, FastAPI or Firebase found together"
    if "flutter" in stacks:
        want["flutter"] = f"flutter found in {ev.get('flutter', 'pubspec.yaml')}"
        want["design"] = "flutter apps use the design and handoff skills"
    if "heyeddi-ci" in stacks:
        want["ci"] = f"eddi-ci.yaml found at {ev.get('heyeddi-ci')}"
    if "terraform" in stacks or "docker" in stacks or deploy_seen:
        want["ops"] = "infrastructure or a deploy path found: runbooks and rollback belong with it"
    return want


def install_plan(want: dict[str, str], inv: dict[str, Any], packages: dict[str, Any], agents: list[str]) -> dict[str, Any]:
    have = {s["name"] for s in inv["skills"] if s["origin"] == "heyeddi"}
    missing: list[str] = []
    for pid in want:
        for skill in packages[pid]["bundle"]:
            if skill not in have and skill not in missing:
                missing.append(skill)
    flags = " ".join(f"--skill {s}" for s in missing)
    targets = agents or ["claude-code"]
    return {
        "missing_skills": missing,
        "commands": {a: f"npx skills add HeyEddi-com/heyeddi-skills -a {a} -y {flags}" for a in targets} if missing else {},
        "claude_plugins": [packages[pid]["install"]["claude-plugin"] for pid in want if inv["packages"].get(pid, {}).get("status") != "complete"],
    }


def recommend(args: argparse.Namespace, root: Path) -> dict[str, Any]:
    stack, stack_path = load_stack(root)
    index = _inventory.load_packages()
    packages = index["packages"]
    inv = inventory(args, root)
    profile = _profile.detect(root, stack)
    want = wanted_packages(profile, bool(profile["deploy_hits"]))
    skills_cfg = stack.get("skills", {}) if isinstance(stack.get("skills"), dict) else {}
    policy = skills_cfg.get("overlap_policy", "heyeddi")
    ov = _overlap.overlaps(inv["skills"], policy, skills_cfg.get("prefer"), skills_cfg.get("disabled"))
    agents = [a for a in inv["agents"] if a != "agents"] or ["claude-code"]
    plan = install_plan(want, inv, packages, agents)

    proposal: dict[str, Any] = {}
    for key in ("project", "environments", "testing", "commands", "map", "deploy"):
        if profile.get(key) and key not in stack:
            proposal[key] = profile[key]
    confirmed = _data_routes.confirmed_kinds(stack, _connectors.detect(root, None), getattr(args, "connected", None) or [])
    declared_conn = stack.get("connectors") if isinstance(stack.get("connectors"), dict) else {}
    new_conn = {k: {"app": v["app"], "access": "read"} for k, v in confirmed.items() if v["app"] and k not in declared_conn and v["how"] != "stack.json connectors"}
    if new_conn:
        proposal["connectors"] = new_conn
    redo = bool(getattr(args, "redo_data", False))
    routes = _data_routes.propose({**stack, "connectors": {**declared_conn, **new_conn}, **({"data": {}} if redo else {})}, confirmed)
    if routes:
        proposal["data"] = _data_routes.as_block(routes)
    declared = skills_cfg.get("packages")
    if declared is None:
        proposal["skills"] = {"packages": sorted(want, key=lambda p: list(packages).index(p))}
    prefer = {k: v for o in ov["overlaps"] for k, v in o.get("stack_patch", {}).items() if o["kind"] == "behavior-conflict"}
    if prefer:
        proposal.setdefault("skills", {"packages": declared or []})["prefer"] = {k.split(".", 2)[2]: v for k, v in prefer.items()}

    notes: list[str] = []
    if "react" in profile["project"]["stacks"]:
        notes.append("React found: HeyEddi has no React UI package. core, review and design still apply.")
    if not stack_path:
        notes.append("No .heyeddi/stack.json: run @heyeddi-setup write_setup.py --defaults first.")
    return {
        "project": profile["project"], "evidence": profile["evidence"],
        "packages": {pid: {"status": inv["packages"][pid]["status"], "why": why} for pid, why in want.items()},
        "install": plan,
        "overlaps": ov["overlaps"], "duplicates": ov["duplicates"], "unresolved": ov["unresolved"],
        "connectors": confirmed, "data_routes": routes,
        "suggested": _suggest.suggest(inv["skills"], set(want), only_relevant=True),
        "stack_proposal": proposal, "notes": notes,
        "inventory": {"counts": inv["counts"], "agents": inv["agents"]},
    }


def check(root: Path, inv: dict[str, Any] | None = None) -> dict[str, Any]:
    stack, path = load_stack(root)
    problems: list[str] = []
    warnings: list[str] = []
    envs = stack.get("environments", {}) or {}
    git_envs = (stack.get("git") or {}).get("environments", {}) or {}
    for key in settings.OBJECT_KEYS:
        if key in stack and (err := settings.validate(key, stack[key])):
            problems.append(err)
    for name, target in ((stack.get("deploy") or {}).get("targets") or {}).items():
        if name not in envs:
            warnings.append(f"deploy.targets.{name}: no environments.{name}; add it so tests and permissions know what it is")
        elif envs[name].get("kind") == "prod" and target.get("approval") == "auto":
            problems.append(f"deploy.targets.{name}.approval is auto on a prod environment: a production deploy waits for the user")
        if target.get("method") == "ci" and not target.get("trigger"):
            warnings.append(f"deploy.targets.{name}: method ci without a trigger (for example merge:main)")
        if envs.get(name, {}).get("kind") == "prod" and not target.get("rollback"):
            warnings.append(f"deploy.targets.{name}: no rollback written down (heyeddi-ops runbook has a Rollback section)")
    layers = (stack.get("testing") or {}).get("layers") or {}
    for name, row in ((stack.get("testing") or {}).get("environments") or {}).items():
        if name not in envs:
            warnings.append(f"testing.environments.{name}: no environments.{name}")
            continue
        for layer in row.get("layers", []):
            if layer not in layers and envs[name].get("kind") == "local":
                warnings.append(f"testing.environments.{name}: layer {layer} has no command in testing.layers")
        if envs[name].get("access") != "full" and {"e2e", "integration", "load"} & set(row.get("layers", [])):
            warnings.append(f"testing.environments.{name}: e2e, integration and load run against a read-only environment; they may only look and navigate (reference/testing.md)")
    problems += _index.problems(root, stack)
    for name, branch in git_envs.items():
        if name in envs and envs[name].get("branch") not in (None, branch):
            warnings.append(f"environments.{name}.branch is {envs[name]['branch']} but git.environments.{name} is {branch}")
    if isinstance(stack.get("data"), dict):
        data_errs, data_warns = _data_routes.problems(stack)
        problems += data_errs
        warnings += data_warns
    skills_cfg = stack.get("skills") or {}
    known = _inventory.load_packages()["packages"]
    for pid in skills_cfg.get("packages", []):
        if pid not in known:
            problems.append(f"skills.packages: unknown package {pid}; ids are {', '.join(p for p in known if p != 'all')}")
    if inv is not None:
        names = {s["name"] for s in inv["skills"]}
        for pid in skills_cfg.get("packages", []):
            if pid in known and inv["packages"].get(pid, {}).get("status") != "complete":
                warnings.append(f"skills.packages lists {pid} but it is {inv['packages'].get(pid, {}).get('status', 'unknown')} here")
        for cap, skill in (skills_cfg.get("prefer") or {}).items():
            if skill not in names:
                warnings.append(f"skills.prefer.{cap}: {skill} is not installed")
        for skill in skills_cfg.get("disabled", []):
            if skill not in names:
                warnings.append(f"skills.disabled: {skill} is not installed")
    warnings += [f"stack.json has no {gap}" for gap in _index.gaps(stack)]
    return {"stack_json": str(path) if path else None, "ok": not problems, "problems": problems, "warnings": warnings}


def brief(args: argparse.Namespace, root: Path) -> dict[str, Any]:
    stack, path = load_stack(root)
    inv = inventory(args, root)
    skills_cfg = stack.get("skills") or {}
    ov = _overlap.overlaps(inv["skills"], skills_cfg.get("policy", skills_cfg.get("overlap_policy", "heyeddi")),
                           skills_cfg.get("prefer"), skills_cfg.get("disabled"))
    envs = {n: f"{e['kind']}{'/' + e['access'] if e.get('access') else ''}" for n, e in (stack.get("environments") or {}).items()}
    deploy = {n: f"{t['method']}{'/' + t['approval'] if t.get('approval') else ''}" for n, t in ((stack.get("deploy") or {}).get("targets") or {}).items()}
    tests = {n: ",".join(r["layers"]) for n, r in ((stack.get("testing") or {}).get("environments") or {}).items()}
    testing = stack.get("testing") or {}
    return {
        "project": stack.get("project") or None,
        "commands": stack.get("commands") or None,
        "test_commands": {n: r["command"] for n, r in (testing.get("layers") or {}).items()} or None,
        "map": stack.get("map") or None,
        "test_logins": {n: r["login"] for n, r in (testing.get("environments") or {}).items() if r.get("login")} or None,
        "gaps": _index.gaps(stack),
        "packages": {pid: s["status"] for pid, s in inv["packages"].items() if s["status"] != "none"},
        "skills": inv["counts"],
        "environments": envs or None, "deploy": deploy or None, "tests": tests or None,
        "layers": sorted(((stack.get("testing") or {}).get("layers") or {})) or None,
        "tools": {r["name"]: r["state"] for r in _tools.merged(stack) if r["state"] != "off" and (r["in_stack"] or r["state"] == "ready")} or None,
        "overlaps": [o["capability"] for o in ov["overlaps"]], "unresolved": ov["unresolved"],
        "stack_json": str(path) if path else None,
    }


def apply(args: argparse.Namespace, root: Path) -> dict[str, Any]:
    stack, path = load_stack(root)
    if path is None:
        fail("No .heyeddi/stack.json: run @heyeddi-setup write_setup.py --defaults first.")
    rec = recommend(args, root)
    merged = json.loads(json.dumps(stack))
    added: list[str] = []
    for key, value in rec["stack_proposal"].items():
        if key == "skills":
            cur = merged.setdefault("skills", {})
            for sub, val in value.items():
                if sub not in cur and sub != "prefer":
                    cur[sub] = val
                    added.append(f"skills.{sub}")
                elif sub == "prefer" and args.accept_overlaps:
                    cur.setdefault("prefer", {}).update(val)
                    added.append("skills.prefer")
        elif key == "data" and getattr(args, "redo_data", False):
            if merged.get("data") != value:
                merged["data"] = value
                added.append("data")
        elif key in ("connectors", "data", "commands", "map") and isinstance(merged.get(key), dict):
            for sub_key, val in value.items():
                if sub_key not in merged[key]:
                    merged[key][sub_key] = val
                    added.append(f"{key}.{sub_key}")
        elif key not in merged:
            merged[key] = value
            added.append(key)
    for key in settings.OBJECT_KEYS:
        if key in merged and (err := settings.validate(key, merged[key])):
            fail(f"refusing to write: {err}")
    if args.write and added:
        path.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
    return {"stack_json": str(path), "wrote": bool(args.write and added), "added": added, "result": {k: merged[k] for k in added if k in merged}}


def suggested_md(data: dict[str, Any], only_available: bool = False) -> list[str]:
    rows = [s for s in data["suggestions"] if not only_available or s["status"] == "available"]
    if not rows:
        return []
    lines = ["", "Also worth installing (other people's plugins, not part of HeyEddi):", ""]
    for s in rows:
        pair = f" pairs with {', '.join(s['pairs_with'])}" if s["pairs_with"] else " covers an area HeyEddi does not"
        lines.append(f"- {s['plugin']} ({s['relation']}, {s['status']},{pair}): {s['adds']}")
        lines += [f"    {c}" for c in s["install"][:2]] if s["status"] == "available" else []
    lines += ["", data["winner_rule"]]
    return lines


def to_md(cmd: str, data: dict[str, Any]) -> str:
    lines = [f"# skill_packages {cmd}", ""]
    if cmd == "scan":
        c = data["counts"]
        lines += [f"{c['total']} skills: {c['heyeddi']} HeyEddi, {c['third_party']} other. Agents: {', '.join(data['agents']) or 'none'}.", ""]
        lines += [f"- {pid}: {s['status']}" + (f" (missing {', '.join(s['missing'])})" if s["status"] == "partial" else "") for pid, s in data["packages"].items()]
    elif cmd == "overlaps":
        for o in data["overlaps"]:
            lines.append(f"- **{o['capability']}** ({o['kind']}): {', '.join(o['skills'])} → {o['winner'] or 'decide'} ({o['why']})")
        lines += [f"- duplicate: {d['skill']}: {d['action']}" for d in data["duplicates"]]
    elif cmd == "recommend":
        lines += [f"Project: {data['project']['kind']} ({', '.join(data['project']['stacks']) or 'no stacks found'})", ""]
        lines += [f"- {pid}: {v['status']}, {v['why']}" for pid, v in data["packages"].items()]
        for a, cmdline in data["install"]["commands"].items():
            lines += ["", f"Install for {a}:", "", f"    {cmdline}"]
        lines += [""] + [f"- overlap {o['capability']}: use {o['winner'] or '(decide)'}" for o in data["overlaps"]]
        lines += [f"- {n}" for n in data["notes"]]
        lines += suggested_md(data["suggested"], only_available=True)
    elif cmd == "tools":
        lines += [f"Pick: {data['pick'] or 'none ready'}" + (f" (job {data['job']})" if data["job"] else ""), ""]
        for r in data["tools"]:
            lines.append(f"- {r['name']} [{r.get('job', '?')}, {r['state']}, {r.get('account', '?')}]: {r.get('use_when', '')} Get: {r.get('get', 'n/a')}. Next: {r['next']}" + (f" Key {r['key_env']}: {r['key']}." if r.get("key_env") else ""))
        lines += [""] + [f"- {r}" for r in data["rules"]]
    elif cmd == "suggest":
        lines += suggested_md(data)
    elif cmd == "connectors":
        lines += ["Configured apps (confirm each one has tools in your tool list before using it):", ""]
        for kind, k in data["kinds"].items():
            if k["configured"]:
                lines.append(f"- {kind}: {k['app']} configured, access {k['access']}" + (f", used by {', '.join(k['used_by'])}" if k["used_by"] else ""))
        lines += ["", "Rules:", ""] + [f"- {r}" for r in data["rules"]] + ["", data["note"]]
    else:
        lines.append("```json\n" + json.dumps(data, indent=2) + "\n```")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["scan", "overlaps", "recommend", "suggest", "connectors", "tools", "check", "brief", "apply"])
    ap.add_argument("--project-root", default=".")
    ap.add_argument("--scope", choices=["project", "user", "all"], default="all", help="where to look for installed skills (default all)")
    ap.add_argument("--home", default=None, help="home folder to read user and plugin skills from (default ~)")
    ap.add_argument("--md", action="store_true", help="short report instead of JSON")
    ap.add_argument("--write", action="store_true", help="apply: save the merged stack.json (default is a dry run)")
    ap.add_argument("--connected", action="append", default=[], metavar="KIND=APP", help="an app you found in your own tool list, for example crm=hubspot (repeatable)")
    ap.add_argument("--job", default=None, help="tools: only tools for this job (competitor-ads, market-voice, video-data, ...)")
    ap.add_argument("--redo-data", action="store_true", help="recompute stack.json data routes from the current connectors (replaces the data block)")
    ap.add_argument("--accept-overlaps", action="store_true", help="apply: also write skills.prefer for behavior conflicts")
    args = ap.parse_args()
    root = Path(args.project_root).resolve()
    if not root.is_dir():
        fail(f"project_root not found: {root}")

    if args.command == "scan":
        out = inventory(args, root)
    elif args.command == "overlaps":
        stack, _ = load_stack(root)
        cfg = stack.get("skills") or {}
        out = _overlap.overlaps(inventory(args, root)["skills"], cfg.get("overlap_policy", "heyeddi"), cfg.get("prefer"), cfg.get("disabled"))
    elif args.command == "recommend":
        out = recommend(args, root)
    elif args.command == "connectors":
        stack, _ = load_stack(root)
        home = None if args.scope == "project" else Path(args.home).expanduser() if args.home else Path.home()
        out = _connectors.status(stack, _connectors.detect(root, home))
    elif args.command == "tools":
        stack, _ = load_stack(root)
        out = _tools.status(stack, args.job)
    elif args.command == "suggest":
        inv = inventory(args, root)
        stack, _ = load_stack(root)
        want = set(wanted_packages(_profile.detect(root, stack), False))
        out = _suggest.suggest(inv["skills"], want)
    elif args.command == "check":
        out = check(root, inventory(args, root))
    elif args.command == "brief":
        out = brief(args, root)
    else:
        out = apply(args, root)
    emit(to_md(args.command, out) if args.md else out)
    return 1 if args.command == "check" and not out["ok"] else 0


if __name__ == "__main__":
    sys.exit(main())
