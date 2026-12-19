#!/usr/bin/env python3
"""Find outlier videos in a CSV: views far above the same account's median.

Input columns: account, url, views. Optional: date, hook, likes, comments.
Prints JSON (default) or CSV. Reads one file and never writes.

Exit 0 always, unless the file or a required column is missing (exit 2).
"""
from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from pathlib import Path

REQUIRED = ("account", "url", "views")


def parse_views(raw: str) -> int | None:
    """Turn '12,400', '12.4K', '1.2M' or '980' into an int. None when unreadable."""
    text = (raw or "").strip().lower().replace(",", "").replace("_", "")
    if not text:
        return None
    scale = 1
    if text[-1] in "kmb":
        scale = {"k": 1_000, "m": 1_000_000, "b": 1_000_000_000}[text[-1]]
        text = text[:-1]
    try:
        value = float(text) * scale
    except ValueError:
        return None
    return int(value) if value >= 0 else None


def load(path: Path) -> tuple[list[dict], dict]:
    with path.open(newline="", encoding="utf-8", errors="replace") as handle:
        reader = csv.DictReader(handle)
        header = [h.strip().lower() for h in (reader.fieldnames or [])]
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            raise ValueError(f"missing columns: {', '.join(missing)}")
        reader.fieldnames = header
        rows: list[dict] = []
        seen: set[str] = set()
        skipped = {"unreadable_views": 0, "duplicate_url": 0, "no_account": 0}
        for row in reader:
            account = (row.get("account") or "").strip()
            url = (row.get("url") or "").strip()
            views = parse_views(row.get("views", ""))
            if not account:
                skipped["no_account"] += 1
            elif views is None:
                skipped["unreadable_views"] += 1
            elif url and url in seen:
                skipped["duplicate_url"] += 1
            else:
                seen.add(url)
                rows.append({**row, "account": account, "url": url, "views": views})
    return rows, skipped


def find(rows: list[dict], factor: float, min_posts: int) -> dict:
    by_account: dict[str, list[dict]] = {}
    for row in rows:
        by_account.setdefault(row["account"], []).append(row)
    outliers: list[dict] = []
    thin: dict[str, int] = {}
    medians: dict[str, float] = {}
    for account, items in by_account.items():
        if len(items) < min_posts:
            thin[account] = len(items)
            continue
        median = statistics.median(r["views"] for r in items)
        medians[account] = median
        if median <= 0:
            continue
        for row in items:
            ratio = row["views"] / median
            if ratio >= factor:
                outliers.append({
                    "account": account,
                    "url": row["url"],
                    "views": row["views"],
                    "account_median": median,
                    "ratio": round(ratio, 1),
                    "date": (row.get("date") or "").strip(),
                    "hook": (row.get("hook") or "").strip(),
                })
    outliers.sort(key=lambda r: r["ratio"], reverse=True)
    return {"factor": factor, "min_posts": min_posts, "medians": medians, "too_few_posts": thin, "outliers": outliers}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv", help="CSV with account, url, views columns.")
    parser.add_argument("--factor", type=float, default=3.0, help="Outlier when views are at least this many times the account median (default 3).")
    parser.add_argument("--min-posts", type=int, default=5, help="Accounts with fewer posts have no trusted median and are listed, not scored (default 5).")
    parser.add_argument("--format", choices=("json", "csv"), default="json")
    args = parser.parse_args(argv)
    path = Path(args.csv)
    if not path.is_file():
        print(f"no such file: {path}", file=sys.stderr)
        return 2
    try:
        rows, skipped = load(path)
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 2
    result = find(rows, args.factor, args.min_posts)
    result["rows_read"] = len(rows)
    result["skipped"] = skipped
    if args.format == "csv":
        writer = csv.DictWriter(sys.stdout, fieldnames=["account", "url", "views", "account_median", "ratio", "date", "hook"])
        writer.writeheader()
        writer.writerows(result["outliers"])
    else:
        print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
