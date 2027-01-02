"""The lead row schema and the normalizers that import_list and check_leads share.

Keep COLUMNS equal to `lead_columns` in reference/templates.md and the csv block
in artifacts.json: a test fails when they drift.
"""
from __future__ import annotations

import csv
import re
import unicodedata
from pathlib import Path

COLUMNS = [
    "full_name", "title", "company", "company_domain", "location", "ring", "linkedin_url",
    "email", "email_status", "signals", "signal_status", "funding_stage", "source",
    "last_enriched_at", "customer_flag", "do_not_contact", "icp_score", "why_score",
    "contact_complete", "status", "contacted_at", "outcome", "notes",
]
# Optional extra column: the fields whose values came from a list the user gave.
# Enrichment may fill other cells; it never overwrites these.
PROVIDED = "provided_fields"
# Optional extra column: a public profile URL (a code host or the person's own site)
# for someone who works alone. It is the person key when no linkedin_url is set, and
# the account key when `company` is INDEPENDENT and there is no company domain.
PROFILE = "profile_url"
INDEPENDENT = "Independent"
UNKNOWN = "UNKNOWN"

EMAIL_STATUS = {"valid", "invalid", "catch-all", "unknown"}
SIGNAL_STATUS = {"verified", "unverified", "stale"}
STATUS = {"new", "reviewed", "rejected", "do-not-contact", "sent-to-seller"}
OUTCOME = {"no reply", "reply", "meeting", "not a fit"}
CLOSED_STATUS = {"rejected", "do-not-contact"}

FREE_MAIL = re.compile(
    r"^(gmail|googlemail|yahoo|ymail|hotmail|outlook|live|msn|icloud|me|mac|aol|proton|protonmail|pm|gmx|"
    r"mail|yandex|qq|163|126|zoho|fastmail|hey|tutanota|web|t-online|orange|free|libero|naver|daum)\.",
    re.I,
)
DOMAIN = re.compile(r"^(?=.{4,253}$)([a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}")


def fold(text: str) -> str:
    """Lowercase, accents removed, spaces collapsed: for keys, never for display."""
    text = unicodedata.normalize("NFKD", text or "")
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    return " ".join(text.lower().split())


def known(value: str | None) -> bool:
    return bool(value and value.strip() and value.strip().upper() != UNKNOWN)


def domain(value: str | None) -> str:
    """`https://www.Acme.com/about` -> `acme.com`. Empty when it is not a domain."""
    text = (value or "").strip().lower()
    if not text or " " in text:
        return ""
    text = re.sub(r"^[a-z][a-z0-9+.-]*://", "", text)
    text = re.split(r"[/?#]", text, maxsplit=1)[0].split("@")[-1].split(":")[0].rstrip(".")
    text = re.sub(r"^www\d?\.", "", text)
    return text if DOMAIN.match(text) else ""


def domain_from_email(email: str | None) -> str:
    """The company domain of a work email; empty for free mailboxes."""
    text = (email or "").strip().lower()
    if text.count("@") != 1:
        return ""
    host = domain(text.split("@")[1])
    return "" if not host or FREE_MAIL.match(host) else host


def profile_url(value: str | None) -> str:
    text = (value or "").strip().lower()
    if not text.startswith(("http://", "https://")):
        return ""
    text = re.sub(r"^https?://(www\.)?", "", text).split("?")[0].rstrip("/")
    return text


def independent(row: dict) -> bool:
    """The person works alone: `company` is Independent, so a profile may stand in for a domain."""
    return fold(row.get("company", "")) == fold(INDEPENDENT)


def person_key(row: dict) -> str:
    """`url:<profile>` from linkedin_url or profile_url, else `name:<name>@<domain>`; empty when none."""
    for field in ("linkedin_url", PROFILE):
        if url := profile_url(row.get(field)):
            return f"url:{url}"
    name, host = row.get("full_name", ""), domain(row.get("company_domain"))
    if known(name) and host:
        return f"name:{fold(name)}@{host}"
    return ""


def email_key(row: dict) -> str:
    email = (row.get("email") or "").strip().lower()
    return f"email:{email}" if known(email) and "@" in email else ""


def account_key(row: dict) -> str:
    if host := domain(row.get("company_domain")):
        return f"domain:{host}"
    if independent(row) and (url := profile_url(row.get(PROFILE))):
        return f"url:{url}"
    company = fold(re.sub(r"[,.]?\s+(inc|llc|ltd|gmbh|sa de cv|s\.?a\.?|corp|co)\.?$", "", row.get("company", ""), flags=re.I))
    return f"company:{company}" if known(company) else ""


def row_keys(row: dict) -> list[str]:
    """Every key that marks the same lead. A row with no person keeps only its account key."""
    if not known(row.get("full_name")):
        return [k for k in (account_key(row),) if k]
    return [k for k in (person_key(row), email_key(row)) if k]


def load_suppress(path: Path | None) -> tuple[set[str], set[str]]:
    """Domains, and emails or profile URLs (`url:` prefix), from suppress.csv (`value,reason,added_at`). Missing file: empty sets."""
    domains: set[str] = set()
    emails: set[str] = set()
    if not path or not path.is_file():
        return domains, emails
    with path.open(newline="", encoding="utf-8-sig", errors="replace") as handle:
        for row in csv.DictReader(handle):
            value = (row.get("value") or "").strip().lower()
            if "@" in value:
                emails.add(value)
            elif (url := profile_url(value)) and "/" in url:
                # A profile URL blocks that one profile, never the whole host (github.com).
                emails.add(f"url:{url}")
            elif host := domain(value):
                domains.add(host)
    return domains, emails


def suppressed(row: dict, domains: set[str], emails: set[str]) -> str:
    """The suppress entry the row hits, or empty. Subdomains match their parent."""
    email = (row.get("email") or "").strip().lower()
    if email and email in emails:
        return email
    for field in ("linkedin_url", PROFILE):
        if (url := profile_url(row.get(field))) and f"url:{url}" in emails:
            return url
    for host in {domain(row.get("company_domain")), domain_from_email(email)} - {""}:
        for blocked in domains:
            if host == blocked or host.endswith("." + blocked):
                return blocked
    return ""


def read_rows(path: Path) -> tuple[list[str], list[dict]]:
    with path.open(newline="", encoding="utf-8-sig", errors="replace") as handle:
        reader = csv.DictReader(handle)
        rows = [dict(row) for row in reader]
        return list(reader.fieldnames or []), rows
