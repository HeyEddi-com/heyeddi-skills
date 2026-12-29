"""The video brief: written down and confirmed before any video is built.

A project holds BRIEF.md (one `key: value` per line) and, once the user said yes,
brief.json with the hash of the text they confirmed. Rendering refuses without both,
and refuses again if BRIEF.md changed after the confirmation.

    video.py brief init <project> [--from <ticket-or-doc>]
    video.py brief check <project>
    video.py brief confirm <project>
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

BRIEF = "BRIEF.md"
RECORD = "brief.json"
PLACEHOLDER = "TODO"
ASPECTS = ("16:9", "9:16", "1:1")
KINDS = (
    "app-demo",
    "launch",
    "explainer",
    "channel-explainer",
    "data-story",
    "vertical-clip",
    "cartoon",
    "kinetic-type",
)
SECONDS = (5, 180)
FIELDS = {
    "purpose": "what the video is for: launch, social post, sales demo, tutorial, release notes",
    "audience": "who watches it, and what they know already",
    "where": "where it is shown: the platform or the room",
    "aspect": "one or more of " + ", ".join(ASPECTS),
    "seconds": "length in seconds, %d to %d" % SECONDS,
    "message": "the one thing the viewer remembers",
    "material": "what we already have: app URL, repo, brand files, data, or `none`",
    "kind": "one of " + ", ".join(KINDS),
    "brief_source": "`user`, a file path, or an https link to the ticket or doc this came from",
}


class BriefError(Exception):
    pass


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def parse(text: str) -> dict[str, str]:
    found: dict[str, str] = {}
    for line in text.splitlines():
        key, sep, value = line.partition(":")
        key = key.strip().lower()
        if sep and key in FIELDS:
            found[key] = value.strip()
    return found


def problems(values: dict[str, str], root: Path | None = None) -> list[str]:
    """Check each value. A value passes by being real, not by matching words."""
    found = []
    for key in FIELDS:
        value = values.get(key, "")
        if not value or value.upper().startswith(PLACEHOLDER):
            found.append(f"{key}: not filled in")
    if found:
        return found
    for aspect in re.split(r"[,\s]+", values["aspect"].strip()):
        if aspect not in ASPECTS:
            found.append(f"aspect: `{aspect}` is not one of {', '.join(ASPECTS)}")
    try:
        seconds = int(values["seconds"])
    except ValueError:
        found.append(f"seconds: `{values['seconds']}` is not a whole number")
    else:
        if not SECONDS[0] <= seconds <= SECONDS[1]:
            found.append(f"seconds: {seconds} is outside {SECONDS[0]} to {SECONDS[1]}")
    if values["kind"] not in KINDS:
        found.append(f"kind: `{values['kind']}` is not one of {', '.join(KINDS)}")
    source = values["brief_source"]
    if source != "user" and not source.startswith("https://"):
        base = root or Path.cwd()
        if not (base / source).exists() and not Path(source).exists():
            found.append(f"brief_source: `{source}` is not `user`, an https link, or a file that exists")
    return found


def stub(prefill: dict[str, str] | None = None) -> str:
    prefill = prefill or {}
    lines = ["# Video brief", "", "Fill every line, then run `video.py brief confirm`.", ""]
    for key, hint in FIELDS.items():
        lines.append(f"{key}: {prefill.get(key) or PLACEHOLDER + ' ' + hint}")
    return "\n".join(lines) + "\n"


def init(project: Path, source: Path | None) -> Path:
    path = project / BRIEF
    if path.exists():
        raise BriefError(f"{path} already exists; edit it instead")
    if source and not source.is_file():
        raise BriefError(f"source file not found: {source}")
    prefill = parse(source.read_text(encoding="utf-8")) if source else {}
    if source and "brief_source" not in prefill:
        prefill["brief_source"] = str(source)
    project.mkdir(parents=True, exist_ok=True)
    path.write_text(stub(prefill), encoding="utf-8")
    return path


def check(project: Path) -> list[str]:
    path = project / BRIEF
    if not path.exists():
        return [f"{BRIEF} is missing: run `video.py brief init {project}`"]
    return problems(parse(path.read_text(encoding="utf-8")), project)


def confirm(project: Path) -> dict:
    found = check(project)
    if found:
        raise BriefError("the brief is not ready:\n  " + "\n  ".join(found))
    text = (project / BRIEF).read_text(encoding="utf-8")
    record = {"sha256": sha256(text), "confirmed_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    (project / RECORD).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    return record


def require_confirmed(project: Path) -> dict[str, str]:
    """Raise unless BRIEF.md is complete and is the text the user confirmed."""
    found = check(project)
    if found:
        raise BriefError("no video without a brief:\n  " + "\n  ".join(found))
    record = project / RECORD
    if not record.exists():
        raise BriefError(f"the brief is not confirmed: show {BRIEF} to the user, then run `video.py brief confirm {project}`")
    text = (project / BRIEF).read_text(encoding="utf-8")
    if json.loads(record.read_text(encoding="utf-8")).get("sha256") != sha256(text):
        raise BriefError(f"{BRIEF} changed after it was confirmed: show it to the user again, then confirm again")
    return parse(text)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="video.py brief", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    new = sub.add_parser("init", help="write a BRIEF.md stub, filled from a ticket or doc when given")
    new.add_argument("project", type=Path)
    new.add_argument("--from", dest="source", type=Path, help="a file with `key: value` lines for the brief fields")
    for name in ("check", "confirm"):
        sub.add_parser(name).add_argument("project", type=Path)
    args = parser.parse_args(argv)
    project = args.project.resolve()
    try:
        if args.command == "init":
            print(init(project, args.source))
            return 0
        if args.command == "check":
            found = check(project)
            print("\n".join(found) if found else "brief is complete")
            return 1 if found else 0
        print(json.dumps(confirm(project)))
        return 0
    except BriefError as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
