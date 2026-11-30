#!/usr/bin/env python3
"""Auto-check outbound drafts before a human reads them (Book 05 QA rules).

Reads `.heyeddi/docs/gtm/outbound/drafts/*.jsonl`: one JSON object per line,
{"row": {...list-slice row...}, "channel": "email", "status": "draft",
 "architecture": "A", "body": "...", "evidence_used": [...],
 "personalization_claimed": false}

The opt-out lines and denylist come from `outbound/architectures.md`. Never sends.
Exit 1 with --check when any draft hard-fails.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SHORT_CHANNELS = {"linkedin", "x", "whatsapp", "dm", "sms"}
EMAIL_MAX_WORDS = 120
SHORT_MAX_CHARS = 300
SIGNAL_OPENERS = re.compile(r"\b(saw your|loved your|read your|noticed your|congrats on)\b", re.I)
PERSONAL = ("podcast", "kids", "dog", "church", "met at", "great talk")
ASK_HINTS = re.compile(r"\?|\b(worth a|open to|want me to|can i send|shall i)\b", re.I)


def section(text: str, heading: str) -> list[str]:
    match = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not match:
        return []
    items = []
    for line in match.group(1).splitlines():
        line = line.strip().lstrip("-* ").strip()
        if not line:
            continue
        line = re.sub(r"^[a-z]{2}:\s*", "", line)
        items.append(line)
    return items


def load_rules(outbound: Path) -> dict:
    path = outbound / "architectures.md"
    text = path.read_text(errors="replace") if path.is_file() else ""
    denylist = []
    for line in section(text, "Denylist"):
        denylist += [w.strip().lower() for w in line.split(",") if w.strip() and w.strip() != "..."]
    return {"opt_out": [o.lower() for o in section(text, "Opt-out line")], "denylist": denylist, "has_architectures": bool(text)}


def check_draft(draft: dict, rules: dict) -> list[tuple[str, str]]:
    """Return (severity, message) pairs. 'hard' blocks the batch."""
    problems: list[tuple[str, str]] = []
    status = draft.get("status", "")
    if status == "skip":
        return problems
    body = (draft.get("body") or "").strip()
    row = draft.get("row") or {}
    channel = (draft.get("channel") or row.get("best_channel") or "email").lower()
    if not body:
        return [("hard", "empty body")]
    if status != "draft":
        problems.append(("hard", f"agent drafts must have status 'draft' or 'skip', got '{status}'"))
    first_line = body.splitlines()[0]
    if SIGNAL_OPENERS.search(first_line) and not row.get("signal_url"):
        problems.append(("hard", "first line cites a signal but the row has no signal_url"))
    if draft.get("architecture") == "B" and not row.get("signal_url"):
        problems.append(("hard", "Architecture B needs signal_url"))
    evidence = draft.get("evidence_used") or []
    if draft.get("personalization_claimed") and not evidence:
        problems.append(("hard", "personalization claimed with no evidence_used"))
    missing = [f for f in evidence if not row.get(f)]
    if missing:
        problems.append(("hard", f"evidence_used names empty or missing fields: {', '.join(missing)}"))
    lowered = body.lower()
    hits = [w for w in (*PERSONAL, *rules["denylist"]) if w and w in lowered]
    if hits:
        problems.append(("hard", f"banned words: {', '.join(sorted(set(hits)))}"))
    sentences = [s for s in re.split(r"(?<=[.?!])\s+|\n+", body) if s.strip()]
    opt_out = set(rules["opt_out"])
    asks = sum(1 for s in sentences if ASK_HINTS.search(s) and s.strip().lower() not in opt_out)
    if asks == 0:
        problems.append(("soft", "no clear ask"))
    elif asks > 1:
        problems.append(("soft", f"{asks} asks or questions: keep one"))
    if rules["opt_out"] and not any(line in lowered for line in rules["opt_out"]):
        problems.append(("hard", "no opt-out line from architectures.md"))
    if channel in SHORT_CHANNELS:
        if len(body) > SHORT_MAX_CHARS:
            problems.append(("hard", f"{len(body)} characters, limit {SHORT_MAX_CHARS} on {channel}"))
        if channel == "whatsapp" and re.search(r"https?://", body):
            problems.append(("hard", "no links in a first WhatsApp message"))
    elif len(body.split()) > EMAIL_MAX_WORDS:
        problems.append(("hard", f"{len(body.split())} words, limit about {EMAIL_MAX_WORDS} for email"))
    if re.search(r"\d+\s?%", body) and "proof" not in (draft.get("evidence_used") or []):
        problems.append(("soft", "a percentage appears: confirm it comes from a stored source"))
    return problems


def check(project: Path) -> dict:
    outbound = project / ".heyeddi/docs/gtm/outbound"
    rules = load_rules(outbound)
    result = {"drafts": 0, "skipped": 0, "hard_fails": 0, "soft_fails": 0, "findings": []}
    if not rules["has_architectures"]:
        result["findings"].append({"file": "outbound/architectures.md", "severity": "hard", "message": "write architectures.md first: opt-out lines and denylist live there"})
        result["hard_fails"] += 1
    for path in sorted((outbound / "drafts").glob("*.jsonl")):
        for number, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
            if not line.strip():
                continue
            ref = f"{path.name}:{number}"
            try:
                draft = json.loads(line)
            except json.JSONDecodeError:
                result["findings"].append({"file": ref, "severity": "hard", "message": "not valid JSON"})
                result["hard_fails"] += 1
                continue
            if draft.get("status") == "skip":
                result["skipped"] += 1
                continue
            result["drafts"] += 1
            for severity, message in check_draft(draft, rules):
                result["findings"].append({"file": ref, "severity": severity, "message": message})
                result["hard_fails" if severity == "hard" else "soft_fails"] += 1
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project", "--project-root", default=".", help="Project root (holds .heyeddi/).")
    parser.add_argument("--check", action="store_true", help="Exit 1 on any hard fail.")
    args = parser.parse_args(argv)
    result = check(Path(args.project).resolve())
    print(json.dumps(result, indent=2))
    return 1 if args.check and result["hard_fails"] else 0


if __name__ == "__main__":
    sys.exit(main())
