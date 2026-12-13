#!/usr/bin/env python3
"""Generate everything derived from packs/*.json. `--check` fails on drift instead of writing.

Writes:
  packs/<pack>.json                      `skills` (the bundle) and, for the umbrella, `requires`
  skills/heyeddi/reference/packages.json what the orchestrator reads offline (packages, bundles, presets, install commands)
  .claude-plugin/marketplace.json        Claude Code plugin marketplace
  .cursor-plugin/marketplace.json        Cursor marketplace
  plugins/<pack>/.claude-plugin/plugin.json, plugins/<pack>/.cursor-plugin/plugin.json, README.md, assets/logo.svg
Then run ./scripts/sync-plugins.sh to link the skill folders.
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import packages as pk  # noqa: E402

ROOT = pk.ROOT
REPO_URL = "https://github.com/HeyEddi-com/heyeddi-skills"
MARKET = "heyeddi-skills"
OWNER = {"name": "HeyEddi", "email": "eddi@heyeddi.com"}
AGENTS = ("claude-code", "cursor", "codex", "gemini-cli", "github-copilot")

# What a person wants, in one word. `recommend_setup` and the README use these.
PRESETS = {
    "web-app": {"about": "Vue + FastAPI + Firebase product, built end to end", "packages": ["core", "product", "design", "vue-ui", "web-engineering", "review"]},
    "flutter-app": {"about": "Flutter + FastAPI + Firebase product", "packages": ["core", "product", "design", "flutter", "review"]},
    "ci-only": {"about": "HeyEddi CI on any repo", "packages": ["core", "product", "review", "ci"]},
    "design-studio": {"about": "Design identity, Vue UI and visual QA", "packages": ["core", "design", "vue-ui"]},
    "marketing": {"about": "Go-to-market, site visibility and video", "packages": ["gtm", "video"]},
    "everything": {"about": "All packages", "packages": ["all"]},
}


def write(path: Path, text: str, check: bool, drift: list[str]) -> None:
    if path.is_file() and path.read_text(encoding="utf-8") == text:
        return
    if check:
        drift.append(str(path.relative_to(ROOT)))
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def dump(data: object) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False) + "\n"


def install_cmd(skills: list[str], agent: str) -> str:
    flags = " ".join(f"--skill {s}" for s in skills)
    return f"npx skills add HeyEddi-com/heyeddi-skills -a {agent} -y {flags}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="exit 1 if a generated file is stale")
    args = ap.parse_args()
    drift: list[str] = []

    registry = json.loads((ROOT / "skills-registry.json").read_text(encoding="utf-8"))
    packs = pk.load_packs()
    # The umbrella requires every other package, so "install everything" stays one id.
    for pid, pack in packs.items():
        if pack["role"] == "umbrella":
            pack["requires"] = [p for p in packs if p != pid]
            pack["version"] = registry["version"]
    bad = pk.problems(packs)
    if bad:
        print("\n".join(f"- {b}" for b in bad), file=sys.stderr)
        return 1

    for pid, pack in packs.items():
        pack["skills"] = pk.bundle(packs, pid)
        body = {k: v for k, v in pack.items() if k != "_file"}
        write(pk.PACKS / pack["_file"], dump(body), args.check, drift)

    index = {
        "schema": 1,
        "hub": {"repository": REPO_URL, "version": registry["version"], "marketplace": MARKET},
        "packages": {},
        "presets": PRESETS,
    }
    for pid, pack in packs.items():
        skills = pack["skills"]
        index["packages"][pid] = {
            "pack": pack["pack"], "version": pack["version"], "role": pack["role"],
            "description": pack["description"], "stacks": pack["stacks"],
            "requires": pack["requires"], "recommends": pack["recommends"],
            "own": pack["own"], "bundle": skills,
            "install": {
                "claude-plugin": f"/plugin install {pack['plugin']}@{MARKET}",
                **{a: install_cmd(skills, a) for a in AGENTS},
            },
        }
    write(ROOT / "skills/heyeddi/reference/packages.json", dump(index), args.check, drift)

    entries = []
    for pid, pack in packs.items():
        entries.append({
            "name": pack["plugin"],
            "source": f"./plugins/{pack['plugin']}",
            "description": pack["description"],
            "version": pack["version"],
            "category": "developer-tools" if pack["role"] != "domain" else "productivity",
            "keywords": sorted({pid, "agent-skills", "heyeddi", *pack["stacks"]}),
        })
    desc = "HeyEddi open agent toolkit as installable packages: core spine, product, design, Vue UI, web and Flutter engineering, review, CI, ops, GTM and video."
    write(ROOT / ".claude-plugin/marketplace.json", dump({
        "name": MARKET, "owner": OWNER, "metadata": {"description": desc, "version": registry["version"]},
        "plugins": entries,
    }), args.check, drift)
    write(ROOT / ".cursor-plugin/marketplace.json", dump({
        "name": MARKET, "owner": OWNER,
        "metadata": {"description": desc, "version": registry["version"], "pluginRoot": "plugins"},
        "plugins": [{"name": e["name"], "source": e["name"], "description": e["description"]} for e in entries],
        "version": registry["version"],
    }), args.check, drift)

    logo = ROOT / "plugins/heyeddi-skills/assets/logo.svg"
    for pid, pack in packs.items():
        pdir = ROOT / "plugins" / pack["plugin"]
        keywords = sorted({pid, "agent-skills", "heyeddi", *pack["stacks"]})
        cursor_path = pdir / ".cursor-plugin/plugin.json"
        cursor = json.loads(cursor_path.read_text(encoding="utf-8")) if cursor_path.is_file() else {
            "author": OWNER, "homepage": REPO_URL, "repository": REPO_URL, "license": "MIT",
            "logo": "assets/logo.svg", "keywords": keywords, "category": "developer-tools", "tags": ["skills", "heyeddi"],
            "skills": "./skills/",
        }
        cursor.update(name=pack["plugin"], displayName=pack["displayName"], version=pack["version"], description=pack["description"])
        write(cursor_path, dump(cursor), args.check, drift)
        write(pdir / ".claude-plugin/plugin.json", dump({
            "name": pack["plugin"], "version": pack["version"], "description": pack["description"],
            "author": OWNER, "homepage": cursor.get("homepage", REPO_URL), "repository": REPO_URL,
            "license": "MIT", "keywords": keywords,
        }), args.check, drift)
        requires = ", ".join(f"`{pack_id}`" for pack_id in pack["requires"]) or "nothing"
        readme = (
            f"# {pack['displayName']}\n\n{pack['description']}\n\n"
            f"Package id `{pid}` ({pack['role']}). Requires: {requires}. {len(pack['skills'])} skills.\n\n"
            f"Install in Claude Code:\n\n```\n/plugin install {pack['plugin']} --marketplace HeyEddi-com/heyeddi-skills\n```\n\n"
            f"Generated from [`packs/{pack['_file']}`](../../packs/{pack['_file']}) by `scripts/build-packages.py`:\n\n"
            "```bash\n./scripts/build-packages.py && ./scripts/sync-plugins.sh\n```\n\n"
            "See [docs/packages.md](../../docs/packages.md).\n"
        )
        if pid != "ci":  # keep the hand-written CI README
            write(pdir / "README.md", readme, args.check, drift)
        elif not args.check:
            ci_readme = pdir / "README.md"
            line = f"/plugin install {pack['plugin']} --marketplace HeyEddi-com/heyeddi-skills"
            if line not in ci_readme.read_text(encoding="utf-8"):
                ci_readme.write_text(ci_readme.read_text(encoding="utf-8").rstrip("\n") + f"\n\nInstall in Claude Code:\n\n```\n{line}\n```\n", encoding="utf-8")
        if not args.check and logo.is_file() and not (pdir / "assets/logo.svg").is_file():
            (pdir / "assets").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(logo, pdir / "assets/logo.svg")

    if drift:
        print("stale generated files (run ./scripts/build-packages.py):\n" + "\n".join(f"- {d}" for d in drift), file=sys.stderr)
        return 1
    print(f"ok: {len(packs)} packages")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
