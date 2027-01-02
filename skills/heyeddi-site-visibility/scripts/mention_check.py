#!/usr/bin/env python3
"""Which third-party pages mention the brand, and which mention only a competitor.

Read-only: one GET per URL you give it. Collect the URLs from web searches
(see reference/mentions.md). Pages that cannot be read are reported as
`unread`, never as `absent`.
"""
from __future__ import annotations

import argparse
import ipaddress
import json
import re
import socket
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path

USER_AGENT = "heyeddi-mention-check/1.0 (+read-only visibility check)"
MIN_TEXT_WORDS = 80
MAX_BYTES = 3_000_000
# Easiest work first: ask for a link, then ask to be added.
ORDER = ("unlinked", "gap", "absent", "linked", "unread", "competitor_site", "own")
KIND_BY_HOST = {
    "community": ("reddit.com", "news.ycombinator.com", "stackoverflow.com", "stackexchange.com", "quora.com", "dev.to", "lobste.rs"),
    "video": ("youtube.com", "youtu.be"),
    "review-or-directory": ("g2.com", "capterra.com", "trustpilot.com", "producthunt.com", "alternativeto.net", "yelp.com", "bbb.org", "crunchbase.com", "tripadvisor.com", "sourceforge.net", "slashdot.org"),
    "encyclopedia": ("wikipedia.org", "wikidata.org"),
}
CONTACT_PATH = re.compile(r"/(contact|contact-us|write-for-us|tips|contribute|pitch)/?$", re.I)
LIST_PATH = re.compile(r"(awesome|\bbest\b|\btop\b|alternatives|[-/]vs[-/]|compar)", re.I)


def host_of(value: str) -> str:
    netloc = urllib.parse.urlparse(value if "//" in value else f"//{value}").hostname or ""
    return netloc.removeprefix("www.")


def on_domain(host: str, domain: str) -> bool:
    return host == domain or host.endswith(f".{domain}")


def kind_of(url: str) -> str:
    host = host_of(url)
    for kind, domains in KIND_BY_HOST.items():
        if any(on_domain(host, d) for d in domains):
            return kind
    return "list" if LIST_PATH.search(urllib.parse.urlparse(url).path) else "article"


def json_ld_author(node) -> tuple[str, str]:
    """First author name (and URL) anywhere in a JSON-LD tree."""
    if isinstance(node, dict):
        authors = node.get("author")
        for author in authors if isinstance(authors, list) else [authors]:
            if isinstance(author, dict) and isinstance(author.get("name"), str):
                return author["name"], str(author.get("url") or "")
        node = list(node.values())
    if isinstance(node, list):
        for child in node:
            found = json_ld_author(child)
            if found[0]:
                return found
    return "", ""


class Text(HTMLParser):
    """Visible text, meta description, link targets and who wrote the page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.links: list[str] = []
        self._skip = 0
        self.author = ""
        self.author_url = ""
        self._ld: list[str] | None = None
        self._byline: list[str] | None = None

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag in ("script", "style"):
            self._skip += 1
            if a.get("type", "").lower() == "application/ld+json":
                self._ld = []
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
            if "author" in a.get("rel", "").lower().split():
                self.author_url = self.author_url or a["href"]
                self._byline = []
        elif tag == "meta" and (a.get("name") or "").lower() == "author":
            self.author = self.author or a.get("content", "").strip()
        elif tag == "link" and a.get("itemprop") == "name":
            self.author = self.author or a.get("content", "").strip()
        elif tag == "meta" and (a.get("name") or a.get("property") or "").lower() in ("description", "og:description", "og:title"):
            self.parts.append(a.get("content", ""))

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        if tag == "script" and self._ld is not None:
            try:
                name, url = json_ld_author(json.loads("".join(self._ld)))
            except (ValueError, RecursionError):
                name, url = "", ""
            self.author, self.author_url, self._ld = self.author or name.strip(), self.author_url or url, None
        elif tag == "a" and self._byline is not None:
            self.author, self._byline = self.author or " ".join("".join(self._byline).split()), None

    def handle_data(self, data):
        if self._ld is not None:
            self._ld.append(data)
        if not self._skip:
            self.parts.append(data)
            if self._byline is not None:
                self._byline.append(data)


def named(text: str, names: list[str]) -> bool:
    return any(re.search(rf"(?<!\w){re.escape(n)}(?!\w)", text, re.I) for n in names)


def named_as_written(text: str, name: str) -> bool:
    """Competitor names are often words (Notion, Linear): require the given capitals, or all caps."""
    return any(re.search(rf"(?<!\w){re.escape(n)}(?!\w)", text) for n in (name, name.upper()))


def contacts_of(url: str, links: list[str]) -> list[str]:
    """Only what the page itself publishes: mailto links and its own site's contact pages."""
    found = []
    for href in links:
        if href.lower().startswith("mailto:"):
            found.append(href[7:].split("?")[0])
            continue
        target = urllib.parse.urljoin(url, href)
        if host_of(target) == host_of(url) and CONTACT_PATH.search(urllib.parse.urlparse(target).path):
            found.append(target)
    return list(dict.fromkeys(c for c in found if c))[:3]


def people_of(rows: list[dict], rivals: list[str] | None = None) -> list[dict]:
    """Writers and channels behind pages you could act on, most pages first."""
    people: dict[tuple[str, str], dict] = {}
    for row in rows:
        if not row.get("author") or row["author"].casefold() in {r.casefold() for r in rivals or []} or row["status"] not in ("unlinked", "gap", "absent"):
            continue
        # A video site hosts everyone, so the channel name alone identifies the person.
        site = host_of(row["url"])
        person = people.setdefault((row["author"], site), {"name": row["author"], "site": site, "pages": [], "profile": "", "contacts": []})
        person["pages"].append(row["url"])
        person["profile"] = person["profile"] or row.get("author_url", "")
        person["contacts"] = list(dict.fromkeys(person["contacts"] + row.get("contacts", [])))
    return sorted(people.values(), key=lambda p: -len(p["pages"]))


def check_page(
    url: str, status: int, html: str, names: list[str], domain: str, competitors: list[tuple[str, str]], rival_domains: list[str] | None = None
) -> dict:
    host = host_of(url)
    row = {"url": url, "kind": kind_of(url), "competitors": []}
    if on_domain(host, domain):
        return {**row, "status": "own"}
    if any(on_domain(host, d) for d in [*(d for _, d in competitors), *(rival_domains or [])] if d):
        return {**row, "status": "competitor_site"}
    if status != 200:
        return {**row, "status": "unread", "why": f"GET returned {status or 'no response'}"}
    parser = Text()
    parser.feed(html)
    text = " ".join(parser.parts)
    if parser.author:
        row["author"] = parser.author
        if parser.author_url:
            row["author_url"] = urllib.parse.urljoin(url, parser.author_url)
    if contacts := contacts_of(url, parser.links):
        row["contacts"] = contacts
    linked_hosts = [host_of(h) for h in parser.links if h.startswith(("http://", "https://", "//"))]
    row["competitors"] = [n for n, d in competitors if named_as_written(text, n) or (d and any(on_domain(h, d) for h in linked_hosts))]
    if any(on_domain(h, domain) for h in linked_hosts):
        return {**row, "status": "linked"}
    if named(text, names):
        return {**row, "status": "unlinked"}
    if row["competitors"]:
        return {**row, "status": "gap"}
    if len(text.split()) < MIN_TEXT_WORDS:
        return {**row, "status": "unread", "why": "almost no text without JavaScript"}
    return {**row, "status": "absent"}


def public_url(url: str) -> bool:
    """URLs come from search results: only http(s) to public addresses."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return False
    try:
        infos = socket.getaddrinfo(parsed.hostname, None)
    except OSError:
        return False
    return all(ipaddress.ip_address(i[4][0].split("%")[0]).is_global for i in infos)


class PublicRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urljoin(req.full_url, newurl)
        if not public_url(target):
            raise urllib.error.HTTPError(req.full_url, code, "redirect to a non-public address refused", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, target)


def fetch(url: str, timeout: int = 15) -> tuple[int, str]:
    if not public_url(url):
        return 0, ""
    opener = urllib.request.build_opener(PublicRedirects)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="GET")
    try:
        with opener.open(request, timeout=timeout) as response:
            return response.status, response.read(MAX_BYTES).decode("utf-8", "replace")
    except urllib.error.HTTPError as exc:
        return exc.code, ""
    except (urllib.error.URLError, OSError, ValueError):
        return 0, ""


def run(urls: list[str], names: list[str], domain: str, competitors: list[tuple[str, str]], fetcher=None, rival_domains=None) -> dict:
    fetcher = fetcher or fetch
    rows = [check_page(u, *fetcher(u), names, domain, competitors, rival_domains) for u in urls]
    rows.sort(key=lambda r: ORDER.index(r["status"]))
    return {"brand": names[0], "domain": domain, "counts": dict(Counter(r["status"] for r in rows)), "pages": rows, "people": people_of(rows, [n for n, _ in competitors])}


def format_text(data: dict) -> str:
    lines = [f"Mentions of {data['brand']}: " + ", ".join(f"{v} {k}" for k, v in data["counts"].items())]
    for row in data["pages"]:
        extra = f"  (names: {', '.join(row['competitors'])})" if row["competitors"] else ""
        lines.append(f"{row['status']:<16}{row['kind']:<21}{row['url']}{extra}")
    if data.get("people"):
        lines.append("People who wrote these pages:")
        for p in data["people"]:
            reach = p["contacts"] or [p["profile"] or "no contact on the page"]
            lines.append(f"  {p['name']} ({p['site']}): {len(p['pages'])} page(s), {', '.join(reach)}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--brand", required=True, action="append", help="Brand or product name (repeat for other spellings)")
    parser.add_argument("--domain", required=True, help="Your site, for example acme.dev")
    parser.add_argument("--competitor", action="append", default=[], help="Name=domain (repeatable; domain optional)")
    parser.add_argument("--rival-domain", action="append", default=[], help="Another seller's site: its pages are not targets (repeatable)")
    parser.add_argument("--urls", required=True, help="File with one URL per line, or - for stdin")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    source = sys.stdin.read() if args.urls == "-" else Path(args.urls).read_text()
    urls = list(dict.fromkeys(line.strip() for line in source.splitlines() if line.strip() and not line.startswith("#")))
    competitors = [(name.strip(), host_of(d.strip()) if d.strip() else "") for name, _, d in (c.partition("=") for c in args.competitor)]
    data = run(urls, args.brand, host_of(args.domain), competitors, rival_domains=[host_of(d) for d in args.rival_domain])
    print(json.dumps(data, indent=2) if args.json else format_text(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
