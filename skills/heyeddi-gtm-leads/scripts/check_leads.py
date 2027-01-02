#!/usr/bin/env python3
"""Check every row of leads.csv (or a staged list) against the write-time rules.

Required cells, keys and duplicates, signal format and freshness, email status,
closed lists, scores without a scorer, suppress hits, and provided_fields.
Reads only; prints JSON with one finding per problem and the UNKNOWN count per
field (the enrichment to-do list).

Exit 0: no errors. Exit 1 with --check: a row broke a rule. Exit 1: no file.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

from _leads_schema import (
    CLOSED_STATUS, COLUMNS, DATE, EMAIL_STATUS, INDEPENDENT, OUTCOME, PROFILE, PROVIDED, SIGNAL_STATUS, STATUS, UNKNOWN,
    domain, independent, known, load_suppress, profile_url, read_rows, row_keys, suppressed,
)

NEVER_EMPTY = ["full_name", "company", "company_domain", "ring", "source", "last_enriched_at", "status"]
UNKNOWN_OK = ["title", "location"]
FLAGS_UNKNOWN_OK = ["customer_flag", "do_not_contact"]
FLAGS = ["contact_complete"]
COUNTED = ["full_name", "title", "company_domain", "location", "email", "funding_stage"]


def parse_signals(cell: str) -> list[list[str]]:
    return [[part.strip() for part in item.split("|")] for item in cell.split(";") if item.strip()]


def check_row(row: dict, line: int, ctx: dict, add) -> None:
    staging = ctx["staging"]
    profile = (row.get(PROFILE) or "").strip()
    if profile and not profile_url(profile):
        add(line, f"{PROFILE} '{profile}' must be a full http(s) link to a public profile")
    solo = independent(row) and bool(profile_url(profile))
    for field in NEVER_EMPTY:
        value = (row.get(field) or "").strip()
        waits = staging and field in ("full_name", "company_domain")
        if field == "company_domain" and solo and value.upper() == UNKNOWN:
            continue
        if not value:
            add(line, f"{field} is empty" + ("" if field != "company_domain" else ": it is the account key, find the domain or drop the row"))
        elif value.upper() == UNKNOWN and not waits:
            if field == "company_domain":
                add(line, "company_domain is UNKNOWN: it is the account key, find the domain before the row enters leads.csv"
                    f" (someone who works alone: company {INDEPENDENT} plus a {PROFILE})")
            elif field == "full_name":
                add(line, "full_name is UNKNOWN: an account row stays in the inbox until enrichment finds a person")
            else:
                add(line, f"{field} is UNKNOWN: this field needs a value")
    if known(row.get("company_domain")) and not domain(row["company_domain"]):
        add(line, f"company_domain '{row['company_domain']}' is not a domain")
    for field in UNKNOWN_OK:
        if not (row.get(field) or "").strip():
            add(line, f"{field} is empty: write UNKNOWN when allowed sources have nothing")
    if (row.get("last_enriched_at") or "").strip() and not DATE.match(row["last_enriched_at"].strip()):
        add(line, "last_enriched_at is not YYYY-MM-DD")
    for field in FLAGS_UNKNOWN_OK + FLAGS:
        value = (row.get(field) or "").strip()
        allowed = {"true", "false"} | ({UNKNOWN} if field in FLAGS_UNKNOWN_OK else set())
        if value not in allowed:
            add(line, f"{field} '{value}' must be one of {', '.join(sorted(allowed))}")
    status = (row.get("status") or "").strip()
    if status and status not in STATUS:
        add(line, f"status '{status}' is not one of {', '.join(sorted(STATUS))}")
    if status == "sent-to-seller" and not (row.get("customer_flag") == "false" and row.get("do_not_contact") == "false"):
        add(line, "sent-to-seller needs customer_flag and do_not_contact checked in the CRM and false")
    outcome = (row.get("outcome") or "").strip()
    if outcome and outcome not in OUTCOME:
        add(line, f"outcome '{outcome}' is not one of {', '.join(sorted(OUTCOME))}")
    if outcome and not DATE.match((row.get("contacted_at") or "").strip()):
        add(line, "outcome is set but contacted_at has no date")
    check_email(row, line, add)
    check_signals(row, line, ctx, add)
    check_score(row, line, ctx, add)
    if hit := suppressed(row, *ctx["suppress"]):
        if status not in CLOSED_STATUS:
            add(line, f"on the suppress list ({hit}): set status to do-not-contact or rejected")
    provided = [f for f in (row.get(PROVIDED) or "").split(";") if f.strip()]
    for field in provided:
        if field.strip() not in COLUMNS:
            add(line, f"provided_fields names '{field}', which is not a lead column")


def check_email(row: dict, line: int, add) -> None:
    email = (row.get("email") or "").strip()
    status = (row.get("email_status") or "").strip()
    if known(email):
        if "@" not in email:
            add(line, f"email '{email}' is not an address")
        if not status:
            add(line, "email_status is empty: use unknown until a verification service checks it")
        elif status not in EMAIL_STATUS:
            add(line, f"email_status '{status}' is not one of {', '.join(sorted(EMAIL_STATUS))}")
    elif status and status != "unknown":
        add(line, f"email_status '{status}' with no email")


def check_signals(row: dict, line: int, ctx: dict, add) -> None:
    signals = parse_signals(row.get("signals") or "")
    states = [s.strip() for s in (row.get("signal_status") or "").split(";") if s.strip()]
    if len(states) != len(signals):
        add(line, f"signals has {len(signals)} items but signal_status has {len(states)}: the count must match")
    for number, parts in enumerate(signals, 1):
        if len(parts) != 3 or not parts[0]:
            add(line, f"signal {number} must read 'description | link | YYYY-MM-DD'")
            continue
        _, link, when = parts
        if not re.match(r"^https?://\S+$", link):
            add(line, f"signal {number} needs an http(s) url, not '{link}'")
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", when):
            add(line, f"signal {number} date '{when}' is not YYYY-MM-DD")
            continue
        state = states[number - 1] if number <= len(states) else ""
        if state and state not in SIGNAL_STATUS:
            add(line, f"signal {number} status '{state}' is not one of {', '.join(sorted(SIGNAL_STATUS))}")
        if when > ctx["today"]:
            add(line, f"signal {number} date {when} is in the future")
        elif state == "verified" and when < ctx["fresh_since"]:
            add(line, f"signal {number} is verified but older than {ctx['window']} days: mark it stale")


def check_score(row: dict, line: int, ctx: dict, add) -> None:
    score = (row.get("icp_score") or "").strip()
    if not score:
        return
    if not ctx["has_scorer"]:
        add(line, "icp_score is filled but scoring.md does not exist: no scorer, no score")
    if not score.isdigit() or int(score) > 100:
        add(line, f"icp_score '{score}' must be a whole number from 0 to 100")
    if not (row.get("why_score") or "").strip():
        add(line, "icp_score has no why_score: cite the ICP lines behind it")


def check_file(path: Path, today: str | None = None, staging: bool = False, window: int = 90,
               suppress: Path | None = None, scoring: Path | None = None) -> dict:
    today = today or date.today().isoformat()
    folder = path.parent if path.parent.name != "inbox" else path.parent.parent
    header, rows = read_rows(path)
    out: dict = {"file": str(path), "staging": staging, "rows": len(rows), "findings": [], "unknown": {}}

    def add(line: int, message: str, severity: str = "error") -> None:
        out["findings"].append({"severity": severity, "line": line, "message": message})

    missing = [c for c in COLUMNS if c not in header]
    if missing:
        add(1, f"missing columns: {', '.join(missing)}")
    ctx = {
        "staging": staging, "today": today, "window": window,
        "fresh_since": (date.fromisoformat(today) - timedelta(days=window)).isoformat(),
        "has_scorer": (scoring or folder / "scoring.md").is_file(),
        "suppress": load_suppress(suppress or folder / "suppress.csv"),
    }
    if not (suppress or folder / "suppress.csv").is_file():
        add(0, f"no suppress.csv at {suppress or folder / 'suppress.csv'}: customer and do-not-contact checks did not run", "warn")
    seen: dict[str, int] = {}
    for line, row in enumerate(rows, start=2):
        check_row(row, line, ctx, add)
        for key in row_keys(row):
            if key in seen:
                add(line, f"duplicate of line {seen[key]} ({key.split(':', 1)[0]} key)")
                break
        for key in row_keys(row):
            seen.setdefault(key, line)
    for field in COUNTED:
        count = sum(1 for row in rows if (row.get(field) or "").strip().upper() == UNKNOWN)
        if count:
            out["unknown"][field] = count
    out["errors"] = sum(1 for f in out["findings"] if f["severity"] == "error")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--project", "--project-root", default=".", help="Project root (holds .heyeddi/).")
    parser.add_argument("--file", default=None, help="CSV to check (default: .heyeddi/docs/gtm/leads/leads.csv).")
    parser.add_argument("--staging", action="store_true", help="A staged list in leads/inbox/: domain and name may still be UNKNOWN.")
    parser.add_argument("--freshness-days", type=int, default=90, help="Signal freshness window (default 90).")
    parser.add_argument("--today", default=None, help="YYYY-MM-DD, for tests and reruns.")
    parser.add_argument("--check", action="store_true", help="Exit 1 on any error.")
    args = parser.parse_args(argv)
    path = Path(args.file) if args.file else Path(args.project).resolve() / ".heyeddi" / "docs" / "gtm" / "leads" / "leads.csv"
    if not path.is_file():
        print(f"no lead file at {path}", file=sys.stderr)
        return 1
    # A file outside leads/ still gets the project's suppress list and scorer.
    leads = Path(args.project).resolve() / ".heyeddi" / "docs" / "gtm" / "leads"
    suppress = leads / "suppress.csv" if (leads / "suppress.csv").is_file() else None
    scoring = leads / "scoring.md" if (leads / "scoring.md").is_file() else None
    result = check_file(path, args.today, args.staging, args.freshness_days, suppress, scoring)
    print(json.dumps(result, indent=2))
    return 1 if args.check and result["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
