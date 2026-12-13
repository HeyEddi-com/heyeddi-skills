#!/usr/bin/env python3
"""Cut one GitHub Release per package.

Each pack in packs/*.json (all except the umbrella `heyeddi-skills`, which the hub
release covers) gets its own tag `<pack>-v<version>`, its own notes with install
lines, and two assets: the pack JSON and `<pack>-<version>.tar.gz` (the plugin folder
with every skill materialized). A tag that already exists is skipped, so running this
on every push to main only releases packages whose version changed.

  release-packages.py --repo HeyEddi-com/heyeddi-skills --sha <commit>      # release
  release-packages.py --dry-run                                              # list what would be released
  release-packages.py --notes heyeddi-core                                   # print one package's notes

Run `scripts/sync-plugins.sh --link` first: plugin skill folders are symlinks.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UMBRELLA = "heyeddi-skills"


def load_packs(root: Path) -> list[dict]:
    packs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((root / "packs").glob("*.json"))]
    return [p for p in packs if p["pack"] != UMBRELLA]


def tag_of(pack: dict) -> str:
    return f"{pack['pack']}-v{pack['version']}"


def tag_exists(root: Path, tag: str) -> bool:
    return subprocess.run(["git", "rev-parse", "-q", "--verify", f"refs/tags/{tag}"], cwd=root, capture_output=True).returncode == 0


def notes(pack: dict, packs: list[dict], repo: str) -> str:
    by_id = {p["id"]: p for p in packs}
    name, plugin, tag = pack["displayName"], pack["plugin"], tag_of(pack)
    skill_flags = " ".join(f"--skill {s}" for s in pack["skills"])
    lines = [
        f"## {name} {pack['version']}",
        "",
        pack["description"],
        "",
        f"Package `{pack['pack']}` ({pack['role']}), {len(pack['skills'])} skills: " + ", ".join(f"`{s}`" for s in pack["skills"]) + ".",
        "",
    ]
    needs = [by_id[r]["plugin"] for r in pack.get("requires", []) if r in by_id]
    lines.append("Requires: " + (", ".join(f"`{n}`" for n in needs) + ". Install those first." if needs else "nothing. It works alone."))
    rec = [by_id[r]["plugin"] for r in pack.get("recommends", []) if r in by_id]
    if rec:
        lines.append("Works well with: " + ", ".join(f"`{n}`" for n in rec) + ".")
    lines += [
        "",
        "### Install",
        "",
        "Claude Code:",
        "",
        "```",
        f"/plugin marketplace add {repo}",
        f"/plugin install {plugin}@heyeddi-skills",
        "```",
        "",
        "Cursor, Codex and other agents (skills CLI):",
        "",
        "```bash",
        f"npx skills add {repo} -a cursor -y {skill_flags}",
        "```",
        "",
        f"Pinned to this release: `https://github.com/{repo}/tree/{tag}`. The attached `{pack['pack']}-{pack['version']}.tar.gz` holds the plugin folder with every skill in it.",
        "",
        f"Source of truth: `packs/{pack['pack']}.json`. Packages are versioned on their own: this tag moves only when this package's skills change.",
    ]
    return "\n".join(lines) + "\n"


def archive(root: Path, pack: dict, out: Path) -> Path:
    plugin_dir = root / "plugins" / pack["plugin"]
    if not (plugin_dir / "skills").is_dir():
        raise SystemExit(f"{plugin_dir}/skills missing: run scripts/sync-plugins.sh --link first")
    target = out / f"{pack['pack']}-{pack['version']}.tar.gz"
    with tarfile.open(target, "w:gz", dereference=True) as tar:
        tar.add(plugin_dir, arcname=pack["pack"], filter=lambda i: None if "__pycache__" in i.name or i.name.endswith(".pyc") else i)
    return target


def release(root: Path, pack: dict, packs: list[dict], repo: str, sha: str, out: Path) -> None:
    tag = tag_of(pack)
    notes_file = out / f"{tag}.md"
    notes_file.write_text(notes(pack, packs, repo), encoding="utf-8")
    assets = [str(archive(root, pack, out))]
    pack_json = out / f"{pack['pack']}.json"
    pack_json.write_text((root / "packs" / f"{pack['pack']}.json").read_text(encoding="utf-8"), encoding="utf-8")
    assets.append(str(pack_json))
    cmd = ["gh", "release", "create", tag, "--repo", repo, "--title", f"{pack['displayName']} {pack['version']}",
           "--notes-file", str(notes_file), "--latest=false", *(["--target", sha] if sha else []), *assets]
    subprocess.run(cmd, cwd=root, check=True)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--repo", default="HeyEddi-com/heyeddi-skills")
    ap.add_argument("--sha", default="")
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--dry-run", action="store_true", help="list the packages that would be released and release nothing")
    ap.add_argument("--only", action="append", default=[], help="a pack name to release (repeatable)")
    ap.add_argument("--notes", metavar="PACK", help="print the notes for one pack and exit")
    args = ap.parse_args()
    root = Path(args.root).resolve()
    packs = load_packs(root)
    if args.notes:
        pack = next((p for p in packs if p["pack"] == args.notes), None)
        if pack is None:
            print(f"unknown pack: {args.notes}", file=sys.stderr)
            return 2
        print(notes(pack, packs, args.repo), end="")
        return 0
    todo = [p for p in packs if (not args.only or p["pack"] in args.only) and not tag_exists(root, tag_of(p))]
    for p in packs:
        print(f"{'release' if p in todo else 'exists '} {tag_of(p)}")
    if args.dry_run or not todo:
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        for p in todo:
            release(root, p, packs, args.repo, args.sha, Path(tmp))
            print(f"released {tag_of(p)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
