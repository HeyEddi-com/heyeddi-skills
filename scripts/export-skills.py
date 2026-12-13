#!/usr/bin/env python3
"""Copy a package's skills into a folder for a submission or a standalone repo.

  ./scripts/export-skills.py --package core --out /tmp/heyeddi-core --spec-clean

--package   a package id from packs/ (`core`, `ci`, `all`, ...): its bundle, required packages included
--spec-clean  move every field the spec does not list (version, product-version, author, paths) under `metadata:` so a strict Agent Skills
              validator accepts the file; the SSOT in skills/ is never changed
Writes <out>/skills/<name>/..., LICENSE, and a README that names the package and its requirements.
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "lib"))
import packages as pk  # noqa: E402

SPEC_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}


def spec_clean(text: str) -> str:
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.DOTALL)
    if not m:
        return text
    kept, moved = [], []
    for line in m.group(1).splitlines():
        key = line.split(":", 1)[0] if ":" in line and not line[:1].isspace() else None
        (moved if key is not None and key not in SPEC_KEYS else kept).append(line)
    if moved and not any(line.startswith("metadata:") for line in kept):
        kept.append("metadata:")
        kept += [f"  {line.split(':', 1)[0]}: \"{line.split(':', 1)[1].strip()}\"" for line in moved]
    return "---\n" + "\n".join(kept) + "\n---\n" + m.group(2)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--package", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--spec-clean", action="store_true")
    args = ap.parse_args()
    packs = pk.load_packs()
    if args.package not in packs:
        print(f"unknown package {args.package}; ids: {', '.join(packs)}", file=sys.stderr)
        return 1
    out = Path(args.out)
    if out.exists() and any(out.iterdir()):
        print(f"{out} is not empty: pick a new folder", file=sys.stderr)
        return 1
    pack = packs[args.package]
    for name in pk.bundle(packs, args.package):
        dest = out / "skills" / name
        shutil.copytree(pk.ROOT / "skills" / name, dest, ignore=shutil.ignore_patterns("node_modules", "__pycache__", "*.pyc", "evals"))
        if args.spec_clean:
            md = dest / "SKILL.md"
            md.write_text(spec_clean(md.read_text(encoding="utf-8")), encoding="utf-8")
    shutil.copyfile(pk.ROOT / "LICENSE", out / "LICENSE")
    (out / "README.md").write_text(
        f"# {pack['displayName']}\n\n{pack['description']}\n\nRequires: {', '.join(pack['requires']) or 'nothing'}. "
        f"Source: https://github.com/HeyEddi-com/heyeddi-skills (package `{args.package}`, v{pack['version']}).\n",
        encoding="utf-8",
    )
    print(f"exported {len(pk.bundle(packs, args.package))} skills to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
