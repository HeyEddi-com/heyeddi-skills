#!/usr/bin/env python3
"""Check GTM artifacts in a project against this skill's artifacts.json.

The same file ships in every heyeddi-gtm* skill; only artifacts.json differs.
It reads files under <project>/.heyeddi/docs/gtm/ and never writes.

Exit 0: no errors. Exit 1 with --check: a required file, heading, column, or
draft rule failed.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

SPEC = Path(__file__).with_name("artifacts.json")
PLACEHOLDER = re.compile(r"\b(TODO|TBD|FIXME|XXX|lorem ipsum)\b", re.I)
SOURCE = re.compile(r"https?://|\b\d{4}-\d{2}-\d{2}\b|[\w.-]+/[\w./-]+|\b[\w.-]+\.md#[\w-]+", re.I)
PREFIX = re.compile(r"(?:^|\|)\s*(?:[-*]\s+)?(Evidence|Assumption):(.*?)(?=\||$)")
DASHES = re.compile("[–—]")
DRAFT_STATUS = {"draft", "revise", "killed", "qa_passed", "approved", "scheduled", "published", "sent"}


def headings(text: str) -> dict[str, str]:
    """Map each '## Heading' (lowercase) to the text under it."""
    sections: dict[str, str] = {}
    current = None
    body: list[str] = []
    for line in text.splitlines():
        match = re.match(r"^##\s+(.+?)\s*#*\s*$", line)
        if match:
            if current is not None:
                sections[current] = "\n".join(body).strip()
            current, body = match.group(1).strip().lower(), []
        elif current is not None:
            if re.match(r"^#\s", line):
                sections[current] = "\n".join(body).strip()
                current, body = None, []
            else:
                body.append(line)
    if current is not None:
        sections[current] = "\n".join(body).strip()
    return sections


def front_matter(text: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---"):
        return {}, text
    end = text.find("\n---", 3)
    if end == -1:
        return {}, text
    data: dict[str, str] = {}
    key = None
    for line in text[3:end].splitlines():
        item = re.match(r"^\s+-\s*(.+)$", line)
        if item and key:
            data[key] = (data[key] + " " + item.group(1).strip()).strip()
        elif ":" in line and not line.startswith((" ", "\t")):
            key, value = line.split(":", 1)
            key = key.strip().lower()
            data[key] = value.strip().strip("\"'")
    return data, text[end + 4 :]


def check_markdown(path: Path, rel: str, required: list[str], out: dict, status_line: bool = False) -> None:
    text = path.read_text(errors="replace")
    lines = text.splitlines()
    if status_line and (len(lines) < 2 or not lines[1].startswith("Status:")):
        out["findings"].append({"severity": "warn", "file": rel, "line": 2, "message": "line 2 should be the status line: Status: ... | Updated: YYYY-MM-DD | Owner: ..."})
    sections = headings(text)
    for heading in required:
        if heading.lower() not in sections:
            out["findings"].append({"severity": "error", "file": rel, "message": f"missing '## {heading}'"})
        elif not sections[heading.lower()]:
            out["findings"].append({"severity": "warn", "file": rel, "message": f"'## {heading}' is empty"})
    scan_text(text, rel, out)


def scan_text(text: str, rel: str, out: dict) -> None:
    for number, line in enumerate(text.splitlines(), 1):
        for kind, rest in PREFIX.findall(line.strip()):
            if kind == "Assumption":
                out["assumptions"] += 1
            else:
                out["evidence"] += 1
                if not SOURCE.search(rest):
                    out["findings"].append({"severity": "warn", "file": rel, "line": number, "message": "Evidence names no source (link, path with a slash, file.md#row, or date)"})
        if PLACEHOLDER.search(line) and "Assumption:" not in line:
            out["findings"].append({"severity": "warn", "file": rel, "line": number, "message": "placeholder text"})
        if DASHES.search(line):
            out["findings"].append({"severity": "warn", "file": rel, "line": number, "message": "em or en dash: use a colon, comma, or period"})


def expand(root: Path, pattern: str) -> list[Path]:
    return sorted(root.glob(pattern.replace("<name>", "*")))


def check_csv(path: Path, rel: str, columns: list[str], out: dict) -> None:
    with path.open(newline="", errors="replace") as handle:
        reader = csv.reader(handle)
        header = next(reader, [])
        rows = sum(1 for _ in reader)
    missing = [c for c in columns if c not in header]
    if missing:
        out["findings"].append({"severity": "error", "file": rel, "message": f"missing columns: {', '.join(missing)}"})
    out["rows"][rel] = rows


def check_drafts(root: Path, rule: dict, out: dict) -> None:
    for path in expand(root, rule["glob"]):
        rel = str(path.relative_to(root))
        text = path.read_text(errors="replace")
        meta, body = front_matter(text)
        out["drafts"] += 1
        for key in rule.get("front_matter", []):
            if not meta.get(key):
                out["findings"].append({"severity": "error", "file": rel, "message": f"front matter needs '{key}'"})
        if rule.get("source_required") and not re.search(r"https?://", meta.get("source", "")):
            out["findings"].append({"severity": "error", "file": rel, "message": "source must link the PR, release, or page each claim comes from"})
        status = meta.get("status", "").lower()
        if status and status not in DRAFT_STATUS:
            out["findings"].append({"severity": "warn", "file": rel, "message": f"unknown status '{status}'"})
        limit = rule.get("max_words")
        words = len(body.split())
        if limit and words > limit:
            out["findings"].append({"severity": "error", "file": rel, "message": f"{words} words, limit is {limit}"})
        scan_text(body, rel, out)


def check(project: Path, spec: dict, present_only: bool = False) -> dict:
    root = project / spec.get("root", ".heyeddi/docs/gtm")
    out = {"skill": spec.get("skill", ""), "root": str(root), "assumptions": 0, "evidence": 0, "drafts": 0, "rows": {}, "files": {}, "findings": []}
    for item in spec.get("files", []):
        matches = expand(root, item["file"])
        if not matches:
            out["files"][item["file"]] = "missing"
            if not present_only and not item.get("optional"):
                out["findings"].append({"severity": "error", "file": item["file"], "message": "file not written yet"})
            continue
        for path in matches:
            rel = str(path.relative_to(root))
            out["files"][rel] = "present"
            check_markdown(path, rel, item.get("required_headings", []), out, spec.get("status_line", False))
    for item in spec.get("csv", []):
        matches = expand(root, item["file"])
        if not matches and not present_only and not item.get("optional"):
            out["findings"].append({"severity": "error", "file": item["file"], "message": "file not written yet"})
        for path in matches:
            check_csv(path, str(path.relative_to(root)), item.get("columns", []), out)
    for rule in spec.get("drafts", []):
        check_drafts(root, rule, out)
    out["errors"] = sum(1 for f in out["findings"] if f["severity"] == "error")
    out["warnings"] = sum(1 for f in out["findings"] if f["severity"] == "warn")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project", "--project-root", default=".", help="Project root (holds .heyeddi/).")
    parser.add_argument("--spec", default=str(SPEC), help="artifacts.json to check against.")
    parser.add_argument("--present-only", action="store_true", help="Check only files that exist.")
    parser.add_argument("--check", action="store_true", help="Exit 1 on any error.")
    args = parser.parse_args(argv)
    spec = json.loads(Path(args.spec).read_text())
    result = check(Path(args.project).resolve(), spec, args.present_only)
    print(json.dumps(result, indent=2))
    return 1 if args.check and result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
