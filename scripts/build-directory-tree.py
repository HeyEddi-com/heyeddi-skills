#!/usr/bin/env python3
"""Write the plugin marketplace as real files, for channels that reject symlinks.

Anthropic's directory blocks a plugin that loads skills through a symbolic link.
`main` keeps one home per skill and links to it; the release publishes this tree
to the `directory` branch.
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKIP = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", "node_modules")


def build(out: Path) -> int:
    if out.exists() and any(out.iterdir()):
        print(f"{out} is not empty. Give a new folder.", file=sys.stderr)
        return 1
    out.mkdir(parents=True, exist_ok=True)
    shutil.copy2(REPO / "LICENSE", out / "LICENSE")
    shutil.copy2(REPO / "README.md", out / "README.md")
    shutil.copytree(REPO / ".claude-plugin", out / ".claude-plugin", ignore=SKIP)

    count = 0
    for pack_file in sorted((REPO / "packs").glob("*.json")):
        pack = json.loads(pack_file.read_text(encoding="utf-8"))
        source = REPO / "plugins" / pack["plugin"]
        target = out / "plugins" / pack["plugin"]
        shutil.copytree(
            source,
            target,
            # Cursor's manifest and its logo stay out: the directory refuses an image a settings file names.
            ignore=shutil.ignore_patterns("skills", "__pycache__", ".cursor-plugin", "assets"),
        )
        shutil.copy2(source / "assets" / "logo.png", target / ".claude-plugin" / "icon.png")
        for skill in pack["skills"]:
            shutil.copytree(REPO / "skills" / skill, target / "skills" / skill, ignore=SKIP)
        count += 1

    links = [str(p.relative_to(out)) for p in out.rglob("*") if p.is_symlink()]
    if links:
        print("Symlinks left in the tree: " + ", ".join(links[:5]), file=sys.stderr)
        return 1
    print(f"{count} plugins written to {out}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--out", type=Path, required=True, help="a new or empty folder")
    return build(parser.parse_args().out.resolve())


if __name__ == "__main__":
    raise SystemExit(main())
