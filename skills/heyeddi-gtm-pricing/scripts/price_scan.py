#!/usr/bin/env python3
"""Compare competitor prices from a CSV of what you read on their pages.

Input columns: competitor, plan, price, period, url, date_read. Optional: currency (default USD).
period is month, year, week, once, or free. Everything is turned into a price per month.
It reports spread and where your price sits. It never recommends a price.

Exit 0 normally. Exit 2 when the file or a required column is missing.
"""
from __future__ import annotations

import argparse
import csv
import json
import statistics
import sys
from datetime import date, datetime
from pathlib import Path

REQUIRED = ("competitor", "plan", "price", "period", "url", "date_read")
PER_MONTH = {"month": 1.0, "monthly": 1.0, "mo": 1.0, "year": 1 / 12, "annual": 1 / 12, "yearly": 1 / 12, "week": 52 / 12, "weekly": 52 / 12}


def to_number(raw: str) -> float | None:
    text = (raw or "").strip().replace(",", "").lstrip("$€£")
    try:
        value = float(text)
    except ValueError:
        return None
    return value if value >= 0 else None


def monthly(price: float, period: str) -> float | None:
    period = period.strip().lower()
    if period == "free":
        return 0.0
    factor = PER_MONTH.get(period)
    return None if factor is None else round(price * factor, 2)


def load(path: Path, today: date, stale_days: int) -> dict:
    with path.open(newline="", encoding="utf-8", errors="replace") as handle:
        reader = csv.DictReader(handle)
        header = [h.strip().lower() for h in (reader.fieldnames or [])]
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            raise ValueError(f"missing columns: {', '.join(missing)}")
        reader.fieldnames = header
        rows, one_time, flags = [], [], []
        for number, row in enumerate(reader, 2):
            who = f"{(row.get('competitor') or '?').strip()} / {(row.get('plan') or '?').strip()}"
            price = to_number(row.get("price", ""))
            period = (row.get("period") or "").strip().lower()
            if price is None and period != "free":
                flags.append({"line": number, "row": who, "problem": "price is not a number"})
                continue
            price = price or 0.0
            if not (row.get("url") or "").strip().lower().startswith("http"):
                flags.append({"line": number, "row": who, "problem": "no URL: the price has no source"})
            try:
                read = datetime.strptime((row.get("date_read") or "").strip(), "%Y-%m-%d").date()
            except ValueError:
                flags.append({"line": number, "row": who, "problem": "date_read is not YYYY-MM-DD"})
                read = None
            if read and read > today:
                flags.append({"line": number, "row": who, "problem": "date_read is in the future"})
            elif read and (today - read).days > stale_days:
                flags.append({"line": number, "row": who, "problem": f"read {(today - read).days} days ago: read the page again"})
            currency = (row.get("currency") or "USD").strip().upper()
            if period == "once":
                one_time.append({"row": who, "price": price, "currency": currency})
                continue
            per_month = monthly(price, period)
            if per_month is None:
                flags.append({"line": number, "row": who, "problem": f"period '{period}' is not month, year, week, once, or free"})
                continue
            rows.append({"row": who, "currency": currency, "per_month": per_month})
    return {"rows": rows, "one_time": one_time, "flags": flags}


def summarize(rows: list[dict], mine: float | None, mine_currency: str) -> dict:
    by_currency: dict[str, list[float]] = {}
    for row in rows:
        by_currency.setdefault(row["currency"], []).append(row["per_month"])
    out: dict[str, dict] = {}
    for currency, values in sorted(by_currency.items()):
        paid = [v for v in values if v > 0]
        entry = {"plans": len(values), "free_plans": len(values) - len(paid)}
        if paid:
            median = statistics.median(paid)
            entry |= {"min": min(paid), "median": median, "max": max(paid)}
            if mine is not None and currency == mine_currency:
                entry["yours"] = mine
                entry["vs_median"] = round(mine / median, 2)
                entry["cheaper_than"] = f"{sum(1 for v in paid if mine < v)} of {len(paid)} paid plans"
        if len(paid) < 5:
            entry["caution"] = "fewer than 5 paid plans: a spread, not a market"
        out[currency] = entry
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("csv")
    parser.add_argument("--mine", type=float, default=None, help="Your price per month, to see where it sits.")
    parser.add_argument("--currency", default="USD", help="Currency of --mine (default USD). Currencies are never mixed.")
    parser.add_argument("--stale-days", type=int, default=90, help="Flag prices read longer ago than this (default 90).")
    parser.add_argument("--today", default=None, help="YYYY-MM-DD, for tests.")
    args = parser.parse_args(argv)
    path = Path(args.csv)
    if not path.is_file():
        print(f"no such file: {path}", file=sys.stderr)
        return 2
    today = datetime.strptime(args.today, "%Y-%m-%d").date() if args.today else date.today()
    try:
        data = load(path, today, args.stale_days)
    except ValueError as error:
        print(str(error), file=sys.stderr)
        return 2
    data["summary"] = summarize(data["rows"], args.mine, args.currency.upper())
    data["note"] = "Spread and position only. A price comes from value, cost and the buyer's words, decided by a person."
    print(json.dumps(data, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
