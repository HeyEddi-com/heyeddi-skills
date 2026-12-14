#!/usr/bin/env python3
"""heyeddi init: set a project up in one fixed order, then say what it decided and why.

  1. workspace   .heyeddi/ index, AGENTS.md and the Cursor rule (sync.py)
  2. setup       .heyeddi/stack.json with defaults when it is missing (heyeddi-setup)
  3. skills      every installed skill, which package it is in, who wins an overlap
  4. project     stack, kind, test layers, deploy hints, environments (from repo files)
  5. apps        which business apps are configured, and which are confirmed
  6. data        for each kind of data: read from the repo or an app, write to the repo or an app
  7. save        write only the stack.json keys that are not set yet
  8. docs        write the docs map and its instructions (no doc is created empty: owners write them from real content)
  9. verify      validate stack.json and the cross-checks

Same files in, same answer out. Nothing is installed or deleted, nothing is sent anywhere,
and no write is routed to an app unless stack.json already gives that app write access.
`--dry-run` writes nothing at all. Run it again any time: it only fills what is missing.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import _connectors
import docs_sync
import _overlap
import _profile
import skill_packages as sp
from _skill_cli import emit, fail

SKILLS = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TOTAL = 9


def run(script: Path, *args: str) -> tuple[int, str]:
    if not script.is_file():
        return 127, f"not installed: {script}"
    proc = subprocess.run([sys.executable, str(script), *args], capture_output=True, text=True, timeout=120)
    return proc.returncode, (proc.stdout or proc.stderr).strip()


def step(n: int, name: str, status: str, summary: str, **details: Any) -> dict[str, Any]:
    return {"step": n, "of": TOTAL, "name": name, "status": status, "summary": summary, **details}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project-root", default=".")
    ap.add_argument("--scope", choices=["project", "user", "all"], default="all")
    ap.add_argument("--home", default=None)
    ap.add_argument("--dry-run", action="store_true", help="write nothing: show what init would do")
    ap.add_argument("--connected", action="append", default=[], metavar="KIND=APP",
                    help="an app whose tools you found in your own tool list, for example crm=hubspot (repeatable)")
    ap.add_argument("--redo-data", action="store_true", help="recompute data routes from the current connectors and replace the data block (use after raising connectors.<kind>.access)")
    ap.add_argument("--accept-overlaps", action="store_true", help="also write skills.prefer for behavior conflicts")
    ap.add_argument("--md", action="store_true", help="short report instead of JSON")
    args = ap.parse_args()
    root = Path(args.project_root).resolve()
    if not root.is_dir():
        fail(f"project_root not found: {root}")
    for item in args.connected:
        if "=" not in item or item.split("=", 1)[0] not in _connectors.load()["kinds"]:
            fail(f"--connected {item}: use KIND=APP with a kind from {', '.join(_connectors.load()['kinds'])}")
    args.write = not args.dry_run
    steps: list[dict[str, Any]] = []

    # 1 workspace
    if args.dry_run:
        steps.append(step(1, "workspace", "skipped", "dry run: would refresh .heyeddi/, AGENTS.md and .cursor/rules/heyeddi-always-on.mdc"))
    else:
        code, out = run(HERE / "sync.py", "--project-root", str(root), "--skip-update-check")
        steps.append(step(1, "workspace", "ok" if code == 0 else "failed", ".heyeddi/ index, AGENTS.md and the Cursor rule are current" if code == 0 else out[-300:]))

    # 2 setup
    setup = SKILLS / "heyeddi-setup" / "scripts"
    stack_file = root / ".heyeddi" / "stack.json"
    if args.dry_run:
        steps.append(step(2, "setup", "skipped", "stack.json exists" if stack_file.is_file() else "dry run: would write stack.json with defaults"))
    else:
        code, out = run(setup / "verify_setup.py", "--project-root", str(root), "--check")
        if code != 0:
            code, out = run(setup / "write_setup.py", "--project-root", str(root), "--defaults")
            steps.append(step(2, "setup", "ok" if code == 0 else "failed", "wrote stack.json with defaults" if code == 0 else out[-300:]))
        else:
            steps.append(step(2, "setup", "ok", "stack.json is complete"))

    # 3 skills
    stack, stack_path = sp.load_stack(root)
    inv = sp.inventory(args, root)
    skills_cfg = stack.get("skills", {}) if isinstance(stack.get("skills"), dict) else {}
    ov = _overlap.overlaps(inv["skills"], skills_cfg.get("overlap_policy", "heyeddi"), skills_cfg.get("prefer"), skills_cfg.get("disabled"))
    c = inv["counts"]
    pk = {pid: s["status"] for pid, s in inv["packages"].items() if pid != "all"}
    steps.append(step(
        3, "skills", "ok",
        f"{c['total']} skills: {c['heyeddi']} HeyEddi, {c['third_party']} from others; {len(ov['overlaps'])} overlaps, {len(ov['unresolved'])} unresolved, {len(ov['duplicates'])} duplicate installs",
        packages=pk, overlaps=[{"capability": o["capability"], "winner": o["winner"], "why": o["why"]} for o in ov["overlaps"]],
        unresolved=ov["unresolved"],
    ))

    # 4 project
    profile = _profile.detect(root, stack)
    steps.append(step(
        4, "project", "ok",
        f"{profile['project']['kind']}; stacks: {', '.join(profile['project']['stacks']) or 'none found'}",
        evidence=profile["evidence"], test_layers=sorted((profile.get("testing") or {}).get("layers", {})),
    ))

    # 5 apps and 6 data routes come from the same recommendation, so they cannot disagree
    rec = sp.recommend(args, root)
    home = None if args.scope == "project" else Path(args.home).expanduser() if args.home else Path.home()
    configured = _connectors.status(stack, _connectors.detect(root, home))["kinds"]
    seen = {k: v["app"] for k, v in configured.items() if v["configured"]}
    confirmed = rec["connectors"]
    steps.append(step(
        5, "apps", "ok",
        f"{len(confirmed)} confirmed for this project, {len(seen) - len([k for k in seen if k in confirmed])} more configured elsewhere on this machine",
        confirmed=confirmed, configured_elsewhere={k: a for k, a in seen.items() if k not in confirmed},
        agent_must_check="Apps connected through Claude, ChatGPT or Cursor are not in config files. Look in your own tool list for mcp__ names that match these kinds and rerun with --connected KIND=APP for each: "
        + ", ".join(k for k in configured if k not in confirmed),
    ))
    steps.append(step(
        6, "data", "ok",
        "; ".join(f"{r['type']}: read {r['read_from']}, write {r['write_to']}" for r in rec["data_routes"][:4]) + (" ..." if len(rec["data_routes"]) > 4 else "") if rec["data_routes"] else "data routes already set in stack.json",
        routes=rec["data_routes"],
    ))

    # 7 save
    if stack_path is None:
        steps.append(step(7, "save", "skipped", "no stack.json to write to (dry run, or setup failed)"))
        saved: dict[str, Any] = {"added": []}
    else:
        saved = sp.apply(args, root)
        steps.append(step(7, "save", "ok" if saved["wrote"] or not saved["added"] else "failed",
                          (f"wrote {len(saved['added'])} keys: {', '.join(saved['added'][:8])}" if saved["wrote"]
                           else "dry run: would write " + ", ".join(saved["added"][:8]) if saved["added"] else "nothing to add: every key is already set"),
                          added=saved["added"]))

    # 8 docs: built from the stack.json that step 7 just saved
    if args.dry_run:  # preview what step 7 would have saved, so the docs list matches a real run
        stack_now = json.loads(json.dumps(stack))
        for key, value in rec["stack_proposal"].items():
            if key == "skills":
                stack_now.setdefault("skills", {}).setdefault("packages", value.get("packages", []))
            elif key not in stack_now:
                stack_now[key] = value
    else:
        stack_now, _ = sp.load_stack(root)
    docs = docs_sync.sync(root, stack_now, write=not args.dry_run)
    verdict = docs_sync.check(root, stack_now, None) if not args.dry_run else {"stubs": [], "index": {"gaps": [], "problems": []}}
    todo = [f"write or delete {p}" for p in verdict["stubs"]] + [f"fill stack.json: {g}" for g in verdict["index"]["gaps"]]
    steps.append(step(
        8, "docs", "ok",
        f"{docs['docs']} docs in the map; instructions in {docs_sync.README_REL}" + (f"; still to write: {len(todo)}" if todo else ""),
        updated=docs.get("updated") or docs.get("would_update") or [], todo=todo,
    ))

    # 9 verify
    checked = sp.check(root, inv)
    steps.append(step(9, "verify", "ok" if checked["ok"] else "failed",
                      "stack.json is valid" if checked["ok"] else "; ".join(checked["problems"][:3]),
                      problems=checked["problems"], warnings=checked["warnings"]))

    out: dict[str, Any] = {
        "dry_run": args.dry_run, "project_root": str(root), "steps": steps,
        "suggested_plugins": [s["plugin"] for s in rec["suggested"]["suggestions"] if s["status"] == "available"],
        "next": next_step(steps, saved, args),
    }
    emit(to_md(out) if args.md else out)
    return 1 if any(s["status"] == "failed" for s in steps) else 0


def next_step(steps: list[dict[str, Any]], saved: dict[str, Any], args: argparse.Namespace) -> str:
    if any(s["status"] == "failed" for s in steps):
        failed = next(s for s in steps if s["status"] == "failed")
        return f"Fix step {failed['step']} ({failed['name']}): {failed['summary']}"
    if args.dry_run:
        return "Run init again without --dry-run to write these."
    apps = steps[4]
    if apps.get("agent_must_check"):
        return "Check your own tool list for connected apps and rerun with --connected KIND=APP for each. Then raise connectors.<kind>.access in .heyeddi/stack.json only where you want a skill to draft or write."
    return "Done. Raise connectors.<kind>.access in .heyeddi/stack.json only where you want a skill to draft or write."


def to_md(out: dict[str, Any]) -> str:
    lines = [f"# heyeddi init{' (dry run)' if out['dry_run'] else ''}", ""]
    for s in out["steps"]:
        lines.append(f"Step {s['step']} of {s['of']}: {s['name']} [{s['status']}]")
        lines.append(f"  {s['summary']}")
    apps = out["steps"][4]
    if apps.get("confirmed"):
        lines += ["", "Apps confirmed here:"] + [f"- {k}: {v['app']} ({v['how']})" for k, v in apps["confirmed"].items()]
    routes = out["steps"][5].get("routes") or []
    if routes:
        lines += ["", "Data decisions (read from, write to):"]
        for r in routes:
            lines.append(f"- {r['type']}: read {r['read_from']}, write {r['write_to']}. {r['why_write']}")
    docs = out["steps"][7]
    if docs.get("created"):
        lines += ["", "Docs created:"] + [f"- {p}" for p in docs["created"][:8]]
    warns = out["steps"][8].get("warnings") or []
    if warns:
        lines += ["", "Warnings:"] + [f"- {w}" for w in warns[:6]]
    if out["suggested_plugins"]:
        lines += ["", "Other publishers' plugins that pair with this project (not installed): " + ", ".join(out["suggested_plugins"][:8])]
    lines += ["", f"Next: {out['next']}"]
    return "\n".join(lines)


if __name__ == "__main__":
    sys.exit(main())
