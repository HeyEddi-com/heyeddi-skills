"""Find skills that do the same job, and say which one should win.

A skill gets a capability from the table in reference/capabilities.json: its
name is listed there, or its name and description match a capability's phrases.
Two or more skills on one capability is an overlap. The same skill folder
installed twice under different paths is a duplicate install.
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any

from _inventory import load_capabilities

POLICIES = ("heyeddi", "third_party", "explicit")


def bare(name: str) -> str:
    return name.rsplit(":", 1)[-1]


def capabilities_of(skill: dict[str, Any], table: dict[str, Any]) -> list[str]:
    name = bare(skill["name"])
    out: list[str] = []
    for cid, cap in table["capabilities"].items():
        if name in cap["owners"] or name in cap["known"] or skill["qualified"] in cap["known"]:
            out.append(cid)
    if out or skill["origin"] == "heyeddi":
        return out
    # Unknown third-party skill: name hit counts double, and it needs three points, so one stray word is not enough.
    text = skill["description"].lower()
    name_text = name.replace("-", " ").lower()
    for cid, cap in table["capabilities"].items():
        score = sum(2 for k in cap["keywords"] if k in name_text) + sum(1 for k in cap["keywords"] if k in text)
        if score >= 3:
            out.append(cid)
    return out


def duplicates(skills: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Same skill name from different folders: pick one."""
    by_name: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for s in skills:
        by_name[s["qualified"]].append(s)
    out = []
    for name, group in sorted(by_name.items()):
        if len(group) < 2:
            continue
        project = [g for g in group if any(loc["scope"] == "project" for loc in g["seen_in"])]
        keep = (project or group)[0]
        out.append({
            "kind": "duplicate-install",
            "skill": name,
            "paths": [g["path"] for g in group],
            "versions": sorted({g["version"] or "unversioned" for g in group}),
            "keep": keep["path"],
            "action": f"keep {keep['path']}; remove the other {len(group) - 1} so the agent cannot load the wrong one",
        })
    return out


def one_per_name(skills: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Installed copies only (the hub's own folder is the source, not an install), one entry per skill name."""
    out: dict[str, dict[str, Any]] = {}
    for s in skills:
        if s.get("source") == "hub":
            continue
        out.setdefault(s["qualified"], s)
    return list(out.values())


def overlaps(skills: list[dict[str, Any]], policy: str = "heyeddi", prefer: dict[str, str] | None = None,
             disabled: list[str] | None = None, include_third_party_only: bool = False) -> dict[str, Any]:
    table = load_capabilities()
    all_skills = skills
    skills = one_per_name(skills)
    prefer = prefer or {}
    disabled = set(disabled or [])
    aliases = table.get("aliases", {})
    by_cap: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for s in skills:
        if s["name"] in disabled:
            continue
        for cid in capabilities_of(s, table):
            by_cap[cid].append(s)

    found = []
    for cid, group in sorted(by_cap.items()):
        # A deprecated alias and the skill it points to are one skill, not an overlap.
        names = {bare(s["name"]) for s in group}
        group = [s for s in group if not (aliases.get(bare(s["name"])) in names)]
        if len(group) < 2:
            continue
        cap = table["capabilities"][cid]
        mine = [s for s in group if s["origin"] == "heyeddi"]
        theirs = [s for s in group if s["origin"] != "heyeddi"]
        if mine and theirs:
            mix = "heyeddi-vs-third-party"
        elif theirs:
            if not include_third_party_only:
                continue
            mix = "third-party-only"
        else:
            continue  # HeyEddi skills that share a topic are a designed family, not a clash
        order = cap["owners"]
        mine.sort(key=lambda s: order.index(bare(s["name"])) if bare(s["name"]) in order else len(order))
        names_q = [s["qualified"] for s in mine + theirs]
        chosen = prefer.get(cid)
        if chosen and chosen in names_q + [bare(n) for n in names_q]:
            winner, why = chosen, "skills.prefer"
        elif cap["always_on"] and mine:
            winner, why = mine[0]["qualified"], "always-on HeyEddi capability"
        elif policy == "third_party" and theirs:
            winner, why = theirs[0]["qualified"], "skills.overlap_policy is third_party"
        elif policy == "heyeddi" and mine:
            winner, why = mine[0]["qualified"], "skills.overlap_policy is heyeddi"
        else:
            winner, why = None, "no rule decides this: pick one"
        losers = [n for n in names_q if winner and n != winner and bare(n) != bare(winner)]
        rec: dict[str, Any] = {
            "capability": cid,
            "label": cap["label"],
            "kind": "behavior-conflict" if cap.get("conflict") and mine and theirs else "overlap",
            "mix": mix,
            "skills": names_q,
            "winner": winner,
            "why": why,
        }
        if cap.get("conflict") and mine and theirs:
            rec["conflict"] = cap["conflict"]
        if winner and why != "skills.prefer":
            rec["stack_patch"] = {f"skills.prefer.{cid}": bare(winner)}
        if losers:
            rec["keep_for_explicit_use"] = losers
        found.append(rec)
    return {
        "overlaps": found,
        "duplicates": duplicates([s for s in all_skills if s.get("source") != "hub"]),
        "unresolved": [o["capability"] for o in found if o["winner"] is None],
    }
