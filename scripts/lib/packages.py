"""Package model for the HeyEddi skills hub.

packs/<pack>.json is the SSOT for one package:

  id         short id used in stack.json (`skills.packages`), e.g. "core", "vue-ui"
  pack       published name, e.g. "heyeddi-core-skills" (also the plugin name)
  own        skills whose home is this package (each skill has exactly one home)
  requires   packages that must be installed with it (hard, acyclic)
  recommends packages that pair well with it (soft)
  stacks     tech tokens that make the package relevant (vue, flutter, ...)
  role       always-on | workflow | stack | domain | umbrella
  skills     GENERATED: the bundle = own plus every required package's own, in install order

`skills` stays the list a plugin or mirror ships, so sync-plugins.sh and the publish scripts need no change.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
PACKS = ROOT / "packs"
ROLES = ("always-on", "workflow", "stack", "domain", "umbrella")
UMBRELLA = "all"


def load_packs(packs_dir: Path = PACKS) -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for path in sorted(packs_dir.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        data["_file"] = path.name
        out[data["id"]] = data
    return out


def closure(packs: dict[str, dict[str, Any]], pid: str) -> list[str]:
    """pid and every package it requires, dependencies first."""
    order: list[str] = []

    def visit(name: str, stack: tuple[str, ...]) -> None:
        if name in stack:
            raise ValueError(f"requires cycle: {' -> '.join((*stack, name))}")
        if name in order:
            return
        for dep in packs[name].get("requires", []):
            visit(dep, (*stack, name))
        order.append(name)

    visit(pid, ())
    return order


def bundle(packs: dict[str, dict[str, Any]], pid: str) -> list[str]:
    seen: list[str] = []
    for name in closure(packs, pid):
        for skill in packs[name]["own"]:
            if skill not in seen:
                seen.append(skill)
    return seen


def problems(packs: dict[str, dict[str, Any]], skills_dir: Path = ROOT / "skills") -> list[str]:
    out: list[str] = []
    homes: dict[str, str] = {}
    for pid, pack in packs.items():
        if pack.get("role") not in ROLES:
            out.append(f"{pid}: role must be one of {', '.join(ROLES)}")
        for key in ("requires", "recommends"):
            for dep in pack.get(key, []):
                if dep not in packs:
                    out.append(f"{pid}: {key} names unknown package {dep}")
        for skill in pack["own"]:
            if skill in homes:
                out.append(f"{skill}: home in both {homes[skill]} and {pid}")
            homes[skill] = pid
            if not (skills_dir / skill / "SKILL.md").is_file():
                out.append(f"{pid}: own skill {skill} has no skills/{skill}/SKILL.md")
    for pid in packs:
        try:
            closure(packs, pid)
        except (ValueError, KeyError) as exc:
            out.append(f"{pid}: {exc}")
    on_disk = {p.name for p in skills_dir.iterdir() if (p / "SKILL.md").is_file()}
    for skill in sorted(on_disk - set(homes)):
        out.append(f"{skill}: skills/{skill} belongs to no package")
    return out
