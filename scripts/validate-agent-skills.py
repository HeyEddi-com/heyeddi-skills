#!/usr/bin/env python3
"""Check every skills/<name>/SKILL.md against the Agent Skills spec (agentskills.io/specification).

errors   break the spec: a name that does not match its folder, a missing or too long description, bad characters
warnings fields the spec does not list (version, product-version, author): Claude Code and skills.sh accept them,
         the strict spec validator does not. `export-skills.py --spec-clean` moves them under `metadata:`.

Exit 1 on errors; `--strict` also fails on warnings. `--json` prints the findings.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def split(text: str) -> tuple[dict[str, str], str] | None:
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.DOTALL)
    if not m:
        return None
    meta: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if line and not line[0].isspace() and ":" in line:
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip().strip("\"'")
    return meta, m.group(2)


def check_skill(folder: Path) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    parsed = split((folder / "SKILL.md").read_text(encoding="utf-8"))
    if parsed is None:
        return ["SKILL.md has no YAML frontmatter between --- lines"], warnings
    meta, body = parsed
    name = meta.get("name", "")
    if not name:
        errors.append("name is missing")
    else:
        if name != folder.name:
            errors.append(f"name {name!r} must equal the folder name {folder.name!r}")
        if len(name) > 64 or not NAME_RE.match(name):
            errors.append(f"name {name!r} must be 1-64 chars of lowercase letters, digits and single hyphens")
    desc = meta.get("description", "")
    if not desc:
        errors.append("description is missing")
    elif len(desc) > 1024:
        errors.append(f"description is {len(desc)} chars; the limit is 1024")
    if len(meta.get("compatibility", "")) > 500:
        errors.append("compatibility is over 500 chars")
    for key in meta:
        if key not in SPEC_KEYS:
            warnings.append(f"field {key!r} is not in the spec (move it under metadata:)")
    if not body.strip():
        warnings.append("the body is empty")
    elif body.count("\n") > 600:
        warnings.append(f"SKILL.md is {body.count(chr(10))} lines; the spec suggests under 500 and moving detail to reference/")
    return errors, warnings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skills-dir", default=str(ROOT / "skills"))
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    results = {}
    for folder in sorted(Path(args.skills_dir).iterdir()):
        if (folder / "SKILL.md").is_file():
            e, w = check_skill(folder)
            results[folder.name] = {"errors": e, "warnings": w}
    n_err = sum(len(r["errors"]) for r in results.values())
    n_warn = sum(len(r["warnings"]) for r in results.values())
    if args.json:
        print(json.dumps({"skills": len(results), "errors": n_err, "warnings": n_warn, "results": results}, indent=2))
    else:
        for name, r in results.items():
            for msg in r["errors"]:
                print(f"error   {name}: {msg}")
            for msg in r["warnings"]:
                print(f"warning {name}: {msg}")
        print(f"{len(results)} skills, {n_err} errors, {n_warn} warnings")
    return 1 if n_err or (args.strict and n_warn) else 0


if __name__ == "__main__":
    sys.exit(main())
