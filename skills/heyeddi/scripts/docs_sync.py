#!/usr/bin/env python3
"""Keep a project's docs scaffolded, mapped and current.

  sync    create the docs that are missing (never overwrite), then write
          .heyeddi/docs/README.md (the instructions) and .heyeddi/docs/docs-map.json
  check   what is missing, still a stub, out of step with the map, or probably stale
  map     print the map

The map is built from the installed skills and the packages the project wants
(`skills.packages` in stack.json), so a project only gets the docs it has an owner for.
Each entry says who owns the doc, when it must change, and which data it holds
(`data.<type>` in stack.json: read from and written to the repo or an app).
Everything here is deterministic: no dates, no random order. Nothing is deleted.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

import _inventory
import _skill_settings as settings
from _skill_cli import emit, fail

HERE = Path(__file__).resolve().parent
SKILLS = HERE.parents[1]
MAP = json.loads((HERE.parent / "reference" / "docs-map.json").read_text(encoding="utf-8"))
MARKER = MAP["marker"]
START, END = "<!-- docs-map:start -->", "<!-- docs-map:end -->"
README_REL, MAP_REL = ".heyeddi/docs/README.md", ".heyeddi/docs/docs-map.json"
# Sub-skill packets are created when that skill first runs; only these are scaffolded at init.
SCAFFOLD_REGISTRIES = {"heyeddi-gtm"}


def installed(skill: str) -> bool:
    return (SKILLS / skill / "SKILL.md").is_file()


def package_of(skill: str, packages: dict[str, Any]) -> str | None:
    for pid, spec in packages.items():
        if pid != "all" and skill in spec.get("own", []):
            return pid
    return None


def _data_row(stack: dict[str, Any], dtype: str | None) -> dict[str, str] | None:
    if not dtype:
        return None
    row = (stack.get("data") or {}).get(dtype) if isinstance(stack.get("data"), dict) else None
    row = row if isinstance(row, dict) else {}
    return {"type": dtype, "read_from": row.get("read_from", "repo"), "write_to": row.get("write_to", "repo")}


def _registry_entries(skill: str, stack: dict[str, Any]) -> list[dict[str, Any]]:
    path = SKILLS / skill / "scripts" / "artifacts.json"
    if not path.is_file():
        return []
    reg = json.loads(path.read_text(encoding="utf-8"))
    by_file = MAP["registries"]["data"].get(skill, {})
    out = []
    for f in reg["files"]:
        name = f["file"]
        if "<" in name:  # agents/<name>/job.md: one per agent, made by the skill
            continue
        dtype = by_file.get(name) or by_file.get("*")
        out.append({
            "path": f"{reg['root']}/{name}",
            "owner": skill,
            "purpose": f"{Path(name).stem.replace('-', ' ').capitalize()} from the {skill} packet.",
            "update_when": f"{skill} runs, or the facts behind it change.",
            "watch": [],
            "scaffold": "stub" if skill in SCAFFOLD_REGISTRIES else "none",
            "headings": f.get("required_headings", []),
            **({"data": dtype} if dtype else {}),
        })
    return out


def build(root: Path, stack: dict[str, Any]) -> list[dict[str, Any]]:
    packages = _inventory.load_packages().get("packages", {})
    declared = (stack.get("skills") or {}).get("packages") if isinstance(stack.get("skills"), dict) else None
    wanted = (set(declared) | {"core"}) if declared else None
    raw = list(MAP["docs"])
    for skill in MAP["registries"]["skills"]:
        raw += _registry_entries(skill, stack) if installed(skill) else []
    out: list[dict[str, Any]] = []
    for e in raw:
        pkg = package_of(e["owner"], packages)
        if not installed(e["owner"]) or (wanted is not None and pkg not in wanted):
            continue
        row = {k: v for k, v in e.items() if k not in ("data",)}
        row["package"] = pkg
        row["data"] = _data_row(stack, e.get("data"))
        out.append(row)
    return sorted(out, key=lambda r: r["path"])


def stub_text(e: dict[str, Any]) -> str:
    title = Path(e["path"]).stem.replace("-", " ").capitalize()
    lines = [MARKER, f"# {title}", "", f"Owner: @{e['owner']}. Update when: {e['update_when']}",
             "Not started. The owner skill fills this in and deletes the first line.", ""]
    for h in e.get("headings", []):
        lines += [f"## {h}", "", "_Not started._", ""]
    return "\n".join(lines)


def _doc_path(root: Path, e: dict[str, Any]) -> Path:
    return root / e["path"]


def render_block(entries: list[dict[str, Any]]) -> str:
    rows = []
    for e in entries:
        if e["data"]:
            d = e["data"]
            data = f"{d['type']}: read {d['read_from']}, write {d['write_to']}"
        else:
            data = ""
        made = {"stub": "init", "script": "init", "workflow": "init", "none": f"@{e['owner']} when it first runs"}[e["scaffold"]]
        rows.append(f"| `{e['path']}` | @{e['owner']} | {e['purpose']} | {e['update_when']} | {data} | {made} |")
    return "\n".join([
        START,
        "## Docs map",
        "",
        "Generated by `docs_sync.py sync` from the installed skills and `skills.packages` in `.heyeddi/stack.json`. Do not edit between the markers: edit the owner skill's doc, or run `docs_sync.py sync` after changing packages, connectors or data routes.",
        "",
        "| Doc | Owner | Holds | Update it when | Data | Created by |",
        "|-----|-------|-------|----------------|------|------------|",
        *rows,
        "",
        "## How to keep these current",
        "",
        "1. After you run a skill in the Owner column, update that skill's docs in the same change. A doc your change makes wrong is part of the work.",
        "2. Before you finish, run `python .agents/skills/heyeddi/scripts/docs_sync.py check`. Fix what it lists under `missing` and `drift`. Look at `maybe_stale`: those docs sit next to files you changed.",
        "3. A doc that starts with `" + MARKER + "` is a stub. The first skill that fills it in deletes that line. A stub holds no facts: never read one as evidence.",
        "4. The Data column says where that data lives. `repo` means the file itself. An app name means the owner skill reads (and, if `write`, writes) there; keep a note of the source in the doc as `Evidence:` with the app and date.",
        "5. After you change `skills.packages`, `connectors` or `data` in `stack.json`, run `heyeddi_init.py` (it fills only what is missing, add `--redo-data` to recompute routes) and then `docs_sync.py sync`.",
        "6. New docs from a skill belong in the map: add them to the owner skill's `artifacts.json` or to `reference/docs-map.json`, then run `docs_sync.py sync`.",
        END,
        "",
    ])


def map_json(entries: list[dict[str, Any]]) -> str:
    return json.dumps({"generated_by": "heyeddi docs_sync.py sync", "docs": entries}, indent=2, ensure_ascii=False) + "\n"


def _merge_block(old: str | None, block: str) -> str:
    if old is None:
        return "# Project docs\n\nEvery doc here has an owner skill. Read the map, keep the docs current as you work.\n\n" + block
    if START in old and END in old:
        return re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", lambda _m: block, old, flags=re.S)
    return old.rstrip("\n") + "\n\n" + block


def _run_script(skill: str, script: str, root: Path) -> None:
    path = SKILLS / skill / "scripts" / script
    if path.is_file():
        subprocess.run([sys.executable, str(path), "--project-root", str(root)], capture_output=True, text=True, timeout=120)


def sync(root: Path, stack: dict[str, Any], write: bool) -> dict[str, Any]:
    entries = build(root, stack)
    created: list[str] = []
    scripts: set[tuple[str, str]] = set()
    workflow = False
    for e in entries:
        target = _doc_path(root, e)
        if target.exists() or e["scaffold"] == "none":
            continue
        created.append(e["path"])
        if e["scaffold"] == "stub" and write:
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(stub_text(e), encoding="utf-8")
        elif e["scaffold"] == "script":
            scripts.add((e["owner"], e["script"]))
        elif e["scaffold"] == "workflow":
            workflow = True
    if write:
        for skill, script in sorted(scripts):
            _run_script(skill, script, root)
        if workflow:
            from init_workflow_sync import scaffold_workflow
            scaffold_workflow(root)
    block, mapped = render_block(entries), map_json(entries)
    readme, mapfile = root / README_REL, root / MAP_REL
    old = readme.read_text(encoding="utf-8") if readme.is_file() else None
    new = _merge_block(old, block)
    updated = [p for p, cur, nxt in ((README_REL, old, new), (MAP_REL, mapfile.read_text(encoding="utf-8") if mapfile.is_file() else None, mapped)) if cur != nxt]
    if write:
        readme.parent.mkdir(parents=True, exist_ok=True)
        readme.write_text(new, encoding="utf-8")
        mapfile.write_text(mapped, encoding="utf-8")
    return {"docs": len(entries), "wrote": write, "created" if write else "would_create": created, "updated" if write else "would_update": updated}


def changed_files(root: Path, since: str | None) -> list[str]:
    def git(*args: str) -> str:
        try:
            return subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, timeout=30).stdout
        except (OSError, subprocess.TimeoutExpired):
            return ""
    base = since or git("merge-base", "HEAD", "origin/main").strip() or "HEAD~1"
    names = set(git("diff", "--name-only", f"{base}...HEAD").split()) | set(git("diff", "--name-only", "HEAD").split())
    names |= {line[3:].strip() for line in git("status", "--porcelain", "-uall").splitlines() if len(line) > 3}
    return sorted(n for n in names if n)


def _headings(text: str) -> set[str]:
    return {m.group(1).strip().lower() for m in re.finditer(r"^#{1,6}\s+(.+?)\s*$", text, re.M)}


def check(root: Path, stack: dict[str, Any], since: str | None) -> dict[str, Any]:
    entries = build(root, stack)
    changed = changed_files(root, since)
    missing: list[str] = []
    not_created: list[str] = []
    stubs: list[str] = []
    incomplete: list[dict[str, Any]] = []
    maybe_stale: list[dict[str, Any]] = []
    for e in entries:
        target = _doc_path(root, e)
        if not target.exists():
            (not_created if e["scaffold"] == "none" else missing).append(e["path"])
            continue
        if target.is_file():
            text = target.read_text(encoding="utf-8", errors="replace")
            if text.lstrip().startswith(MARKER):
                stubs.append(e["path"])
            elif e.get("headings"):
                lacking = [h for h in e["headings"] if h.lower() not in _headings(text)]
                if lacking:
                    incomplete.append({"path": e["path"], "missing_headings": lacking})
        touched = any(c == e["path"] or c.startswith(e["path"].rstrip("/") + "/") for c in changed)
        hits = [c for c in changed if any(fnmatch.fnmatch(c, g) for g in e["watch"])]
        if hits and not touched:
            maybe_stale.append({"path": e["path"], "owner": e["owner"], "because": hits[:5]})
    drift: list[str] = []
    readme = root / README_REL
    if not (root / MAP_REL).is_file() or (root / MAP_REL).read_text(encoding="utf-8") != map_json(entries):
        drift.append(MAP_REL)
    if not readme.is_file() or render_block(entries) not in readme.read_text(encoding="utf-8"):
        drift.append(README_REL)
    return {
        "ok": not missing and not drift, "docs": len(entries), "missing": missing, "drift": drift,
        "stubs": stubs, "incomplete": incomplete, "maybe_stale": maybe_stale, "not_created": not_created,
        "fix": "python .agents/skills/heyeddi/scripts/docs_sync.py sync" if (missing or drift) else None,
    }


def to_md(cmd: str, data: dict[str, Any]) -> str:
    lines = [f"# docs_sync {cmd}", ""]
    if cmd == "check":
        lines.append(f"{data['docs']} docs in the map. " + ("In order." if data["ok"] else "Needs sync."))
        for key, label in (("missing", "Missing"), ("drift", "Out of step with the map"), ("stubs", "Stubs (not started)"), ("not_created", "Not created yet (the owner skill makes them)")):
            if data[key]:
                shown = data[key] if key != "not_created" else data[key][:5]
                lines += ["", f"{label} ({len(data[key])}):"] + [f"- {p}" for p in shown]
                if len(shown) < len(data[key]):
                    lines.append(f"- ... and {len(data[key]) - len(shown)} more (docs_sync.py map lists all)")
        if data["incomplete"]:
            lines += ["", "Missing headings:"] + [f"- {i['path']}: {', '.join(i['missing_headings'])}" for i in data["incomplete"]]
        if data["maybe_stale"]:
            lines += ["", "May be stale (files next to them changed):"] + [f"- {m['path']} (@{m['owner']}): {', '.join(m['because'])}" for m in data["maybe_stale"]]
        if data["fix"]:
            lines += ["", f"Fix: {data['fix']}"]
    elif cmd == "sync":
        lines.append(f"{data['docs']} docs in the map.")
        for key in ("created", "would_create", "updated", "would_update"):
            if data.get(key):
                lines += ["", f"{key.replace('_', ' ').capitalize()}:"] + [f"- {p}" for p in data[key]]
    else:
        lines += [f"- `{e['path']}` @{e['owner']}: {e['purpose']}" for e in data["docs"]]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", nargs="?", default="check", choices=["sync", "check", "map"])
    ap.add_argument("--project-root", default=".")
    ap.add_argument("--since", default=None, help="check: compare changed files against this git ref (default: merge base with origin/main)")
    ap.add_argument("--dry-run", action="store_true", help="sync: write nothing")
    ap.add_argument("--md", action="store_true")
    args = ap.parse_args()
    root = Path(args.project_root).resolve()
    if not root.is_dir():
        fail(f"project_root not found: {root}")
    path = settings.find_stack(root)
    stack, err = settings._read(path)  # noqa: SLF001: shared reader, same errors as every skill
    if err:
        fail(err)
    if args.command == "sync":
        out = sync(root, stack, write=not args.dry_run)
    elif args.command == "check":
        out = check(root, stack, args.since)
    else:
        out = {"docs": build(root, stack)}
    emit(to_md(args.command, out) if args.md else out)
    return 1 if args.command == "check" and not out["ok"] else 0


if __name__ == "__main__":
    sys.exit(main())
