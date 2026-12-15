#!/usr/bin/env python3
"""Navigate docs without putting whole files in context.

The sources are the `map` entries in .heyeddi/stack.json: a `path` (file or folder in the repo) or a `url`
(an https docs index in llms.txt style). Nothing else is read: a remote host is allowed only when a map entry names it.

  doc_nav.py list                              every source: key, kind, about
  doc_nav.py outline REF                       headings with line numbers and sizes (a folder: its Markdown files)
  doc_nav.py find REF word...                  headings (local) or index entries (remote) that match every word
  doc_nav.py section REF HEADING               one section
  doc_nav.py grep REF PATTERN [--context N]    matching lines only
  doc_nav.py read REF                          the whole text, capped at --max-chars
  doc_nav.py check                             is any remote source out of date? (exit 1 when one changed)
  doc_nav.py refresh [KEY]                     rebuild a remote source's cache now

REF is a map key (`architecture`), a repo path (`docs/x.md`), a skill file (`skill:heyeddi/reference/testing.md`),
or `KEY:PAGE` for a remote source (`motion:/docs/react-animation`).

Local files are read live, so they never go stale. Remote pages are cached and re-checked with ETag / Last-Modified
once a day. A section or grep miss on a cached remote page refetches it once and retries. `refresh` does it on demand.
Cache: $XDG_CACHE_HOME/heyeddi/doc-nav (default ~/.cache/heyeddi/doc-nav).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

TTL = 86400
MAX_CHARS = 6000
ENTRY = re.compile(r"^- \[(?P<title>[^\]]+)\]\((?P<url>[^)]+)\)(?::\s*(?P<about>.*))?$")
HEADING = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
TEXT = {".md", ".mdx", ".markdown", ".txt", ".rst"}
SKIP = {".git", "node_modules", ".venv", "__pycache__", "dist", "build"}
SKILL_DIRS = (".agents/skills", ".claude/skills", "skills")


# ---------- stack.json ----------

def load_map(root: Path) -> dict[str, dict]:
    try:
        return json.loads((root / ".heyeddi" / "stack.json").read_text(encoding="utf-8")).get("map") or {}
    except (OSError, json.JSONDecodeError):
        return {}


def allowed_hosts(sources: dict[str, dict]) -> set[str]:
    return {h for r in sources.values() if r.get("url") and (h := urllib.parse.urlparse(r["url"]).hostname)}


# ---------- text helpers (pure) ----------

def headings(text: str) -> list[tuple[int, int, str]]:
    found, fenced = [], False
    for number, line in enumerate(text.splitlines(), 1):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif not fenced and (m := HEADING.match(line)):
            found.append((number, len(m[1]), m[2]))
    return found


def outline(text: str) -> str:
    lines, marks = text.splitlines(), headings(text)
    out = [f"{len(lines)} lines, {len(text)} chars" + ("" if marks else ", no headings: use grep")]
    for i, (number, level, title) in enumerate(marks):
        end = marks[i + 1][0] - 1 if i + 1 < len(marks) else len(lines)
        out.append(f"{number:>5}  {'  ' * (level - 1)}{title}  ({end - number + 1} lines)")
    return "\n".join(out)


def section(text: str, wanted: str) -> str | None:
    lines, marks = text.splitlines(), headings(text)
    for i, (number, level, title) in enumerate(marks):
        if wanted.lower() in title.lower():
            end = next((n - 1 for n, lv, _ in marks[i + 1:] if lv <= level), len(lines))
            return "\n".join(lines[number - 1:end])
    return None


def grep(text: str, pattern: str, context: int) -> str:
    lines, rx, keep = text.splitlines(), re.compile(pattern, re.IGNORECASE), set()
    for i, line in enumerate(lines):
        if rx.search(line):
            keep.update(range(max(0, i - context), min(len(lines), i + context + 1)))
    out, last = [], -2
    for i in sorted(keep):
        out += ["--"] if i != last + 1 else []
        out.append(f"{i + 1:>5}  {lines[i]}")
        last = i
    return "\n".join(out)


def capped(text: str, limit: int) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n... cut at {limit} of {len(text)} chars: narrow it with section or grep, or raise --max-chars."


def parse_index(text: str) -> list[dict]:
    rows = [m.groupdict() for line in text.splitlines() if (m := ENTRY.match(line.strip()))]
    if rows:
        return [{"title": r["title"], "url": r["url"], "about": r["about"] or ""} for r in rows]
    return [{"title": line.strip(), "url": "", "about": ""} for line in text.splitlines() if line.strip()]


def search_entries(entries: list[dict], words: list[str], limit: int) -> list[dict]:
    needles = [w.lower() for w in words]
    return [e for e in entries if all(n in f"{e['title']} {e['url']} {e['about']}".lower() for n in needles)][:limit]


# ---------- remote cache ----------

def cache_dir() -> Path:
    return Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "heyeddi" / "doc-nav"


def cache_base(url: str) -> Path:
    return cache_dir() / hashlib.sha256(url.encode()).hexdigest()[:20]


class _SameHosts(urllib.request.HTTPRedirectHandler):
    """Refuse a redirect to a host no map entry names, before any request is sent to it."""

    def __init__(self, hosts: set[str]):
        self.hosts = hosts

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urlparse(newurl)
        if target.scheme != "https" or target.hostname not in self.hosts:
            raise urllib.error.URLError(f"redirect to {newurl} refused: no map entry names that host")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _get(url: str, hosts: set[str], meta: dict | None = None) -> tuple[int, str, dict]:
    """GET with validators. Returns (status, text, headers). 304 gives empty text."""
    headers = {"Accept": "text/markdown, text/plain;q=0.9, */*;q=0.1", "User-Agent": "heyeddi-doc-nav"}
    if meta and meta.get("etag"):
        headers["If-None-Match"] = meta["etag"]
    if meta and meta.get("last_modified"):
        headers["If-Modified-Since"] = meta["last_modified"]
    try:
        opener = urllib.request.build_opener(_SameHosts(hosts))
        with opener.open(urllib.request.Request(url, headers=headers), timeout=30) as r:  # noqa: S310 - https and host checked by the caller, redirects by _SameHosts
            return r.status, r.read().decode("utf-8", "replace"), dict(r.headers)
    except urllib.error.HTTPError as e:
        if e.code == 304:
            return 304, "", dict(e.headers)
        raise


def fetch(url: str, hosts: set[str], refresh: bool = False, check_only: bool = False) -> tuple[str, str]:
    """Text and how it was got: cached, unchanged (revalidated), changed, fetched, offline."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in hosts:
        raise ValueError(f"{url} is not on a host a stack.json map entry names; add a map entry with that url first")
    base = cache_base(url)
    body, meta_file = base.with_suffix(".txt"), base.with_suffix(".json")
    meta = json.loads(meta_file.read_text()) if meta_file.is_file() and body.is_file() else None
    if meta and not refresh and not check_only and time.time() - meta["checked"] < TTL:
        return body.read_text(encoding="utf-8"), "cached"
    try:
        code, text, hdr = _get(url, hosts, None if refresh else meta)
    except (OSError, urllib.error.URLError) as e:
        if meta and not check_only:
            return body.read_text(encoding="utf-8"), "offline"
        raise OSError(f"cannot reach {url}: {e}") from e
    if code == 304:
        meta_file.write_text(json.dumps({**meta, "checked": time.time()}))
        return body.read_text(encoding="utf-8"), "unchanged"
    changed = bool(meta) and text != body.read_text(encoding="utf-8")
    if not check_only or not meta:
        body.parent.mkdir(parents=True, exist_ok=True)
        body.write_text(text, encoding="utf-8")
        meta_file.write_text(json.dumps({"url": url, "checked": time.time(), "etag": hdr.get("ETag"), "last_modified": hdr.get("Last-Modified")}))
    return text, "changed" if changed else "fetched"


def fetch_page(url: str, hosts: set[str], refresh: bool = False) -> tuple[str, str]:
    """A docs page as Markdown. A site that serves HTML at the page URL is retried with .md added."""
    text, how = fetch(url, hosts, refresh)
    if text.lstrip()[:15].lower().startswith(("<!doctype", "<html")):
        text, how = fetch(url.rstrip("/") + ".md", hosts, refresh)
    return text, how


def drop_cache(host: str) -> int:
    dropped = 0
    for meta_file in cache_dir().glob("*.json") if cache_dir().is_dir() else []:
        try:
            if urllib.parse.urlparse(json.loads(meta_file.read_text())["url"]).hostname == host:
                meta_file.unlink(missing_ok=True)
                meta_file.with_suffix(".txt").unlink(missing_ok=True)
                dropped += 1
        except (OSError, KeyError, json.JSONDecodeError):
            continue
    return dropped


# ---------- refs ----------

def skill_file(root: Path, ref: str) -> Path:
    name, _, rel = ref.partition("/")
    for d in [root / s for s in SKILL_DIRS] + [Path.home() / ".claude" / "skills", Path.home() / ".agents" / "skills"]:
        base = (d / name).resolve()
        target = (base / rel).resolve()
        if base.is_dir() and target.is_relative_to(base) and target.exists():
            return target
    raise ValueError(f"skill file not found: skill:{ref}")


def resolve(root: Path, sources: dict[str, dict], ref: str) -> tuple[str, object]:
    """('local', Path) | ('index', url) | ('page', url)."""
    if ref.startswith("skill:"):
        return "local", skill_file(root, ref[6:])
    if ref.startswith("https://"):
        return "page", ref
    key, sep, page = ref.partition(":")
    if sep and sources.get(key, {}).get("url"):
        base = urllib.parse.urlparse(sources[key]["url"])
        return "page", f"{base.scheme}://{base.netloc}/{page.lstrip('/')}"
    if ref in sources:
        row = sources[ref]
        return ("index", row["url"]) if row.get("url") else ("local", (root / row["path"]).resolve())
    target = (root / ref).resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError(f"{ref} is outside the repo")
    if not target.exists():
        raise ValueError(f"{ref} is not a map key or a path in the repo. Keys: {', '.join(sources) or 'none'}")
    return "local", target


def md_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(p for p in path.rglob("*") if p.is_file() and p.suffix in TEXT and not SKIP & set(p.relative_to(path).parts))


# ---------- commands ----------

def load(kind: str, target, hosts: set[str], refresh: bool = False) -> tuple[str, str]:
    if kind == "local":
        return Path(target).read_text(encoding="utf-8", errors="replace"), "live"
    return (fetch if kind == "index" else fetch_page)(target, hosts, refresh)


def with_retry(kind, target, hosts, use):
    """Run use(text). A remote miss refetches once: the page may have changed since it was cached."""
    text, how = load(kind, target, hosts)
    result = use(text)
    if result is None and kind != "local" and how in ("cached", "unchanged"):
        text, how = load(kind, target, hosts, refresh=True)
        result = use(text)
        if result is not None:
            print("note: the cached page was out of date and has been refetched", file=sys.stderr)
    return result


def cmd_check(sources, hosts) -> int:
    drift = False
    for key, row in sources.items():
        if not row.get("url"):
            continue
        try:
            _, how = fetch(row["url"], hosts, check_only=True)
        except (OSError, ValueError) as e:
            print(f"{key}: unreachable ({e})")
            drift = True
            continue
        print(f"{key}: " + (f"changed since it was cached: run refresh {key}" if how == "changed" else "up to date"))
        drift |= how == "changed"
    return 1 if drift else 0


def cmd_refresh(sources, hosts, key) -> int:
    for k in [key] if key else [k for k, r in sources.items() if r.get("url")]:
        if not sources.get(k, {}).get("url"):
            print(f"{k} is not a remote source in the stack.json map", file=sys.stderr)
            return 1
        dropped = drop_cache(urllib.parse.urlparse(sources[k]["url"]).hostname)
        _, how = fetch(sources[k]["url"], hosts, refresh=True)
        print(f"{k}: rebuilt (dropped {dropped} cached file(s), index {how})")
    return 0


def cmd_folder(args, root: Path, folder: Path) -> int:
    files = md_files(folder)
    read = lambda f: f.read_text(encoding="utf-8", errors="replace")  # noqa: E731
    if args.command == "outline":
        for f in files:
            first = next((t for _, _, t in headings(read(f))), "")
            print(f"{f.relative_to(folder)}  {len(read(f).splitlines())} lines  {first}")
    elif args.command == "find":
        needles = [w.lower() for w in args.words]
        hits = [f"{f.relative_to(folder)}:{n}  {t}" for f in files for n, _, t in headings(read(f)) if all(w in f"{f.name} {t}".lower() for w in needles)]
        print("\n".join(hits[:args.limit]) or "no match: try fewer or different words")
    elif args.command == "grep":
        for f in files:
            if found := grep(read(f), args.pattern, args.context):
                print(f"== {f.relative_to(folder)}\n{found}")
    else:
        print(f"{args.ref} is a folder: use outline, find or grep, or name a file inside it", file=sys.stderr)
        return 1
    return 0


def run(args, root: Path) -> int:
    sources = load_map(root)
    hosts = allowed_hosts(sources)
    if args.command == "list":
        for key, row in sources.items():
            print(f"{key}\t{'remote' if row.get('url') else 'local'}\t{row.get('url') or row['path']}\t{row['about']}")
        return 0
    if args.command == "check":
        return cmd_check(sources, hosts)
    if args.command == "refresh":
        return cmd_refresh(sources, hosts, args.key)
    kind, target = resolve(root, sources, args.ref)
    if kind == "local" and Path(target).is_dir():
        return cmd_folder(args, root, Path(target))
    if args.command == "find":
        if kind == "local":
            text = Path(target).read_text(encoding="utf-8", errors="replace")
            hits = [f"{n}  {t}" for n, _, t in headings(text) if all(w.lower() in t.lower() for w in args.words)]
            print("\n".join(hits[:args.limit]) or "no match")
            return 0
        hits = with_retry(kind, target, hosts, lambda t: search_entries(parse_index(t), args.words, args.limit) or None)
        for h in hits or []:
            print(f"{h['title']}: {h['url']}" + (f"  ({h['about'][:90]})" if h["about"] else ""))
        if not hits:
            print("no match: try fewer or different words")
    elif kind == "index" and args.command in ("outline", "read"):
        print(f"{len(parse_index(load(kind, target, hosts)[0]))} pages. Use: find {args.ref} <words>, then {args.ref}:<page> to read one.")
    elif args.command == "outline":
        print(outline(load(kind, target, hosts)[0]))
    elif args.command == "section":
        found = with_retry(kind, target, hosts, lambda t: section(t, args.heading))
        if found is None:
            print(f"no heading contains '{args.heading}'. Headings:\n{outline(load(kind, target, hosts)[0])}", file=sys.stderr)
            return 1
        print(capped(found, args.max_chars))
    elif args.command == "grep":
        found = with_retry(kind, target, hosts, lambda t: grep(t, args.pattern, args.context) or None)
        print(capped(found or "no match", args.max_chars))
    else:
        print(capped(load(kind, target, hosts)[0], args.max_chars))
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--project-root", default=".")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("list")
    sub.add_parser("check")
    sub.add_parser("refresh").add_argument("key", nargs="?")
    sub.add_parser("outline").add_argument("ref")
    f = sub.add_parser("find")
    f.add_argument("ref")
    f.add_argument("words", nargs="+")
    f.add_argument("--limit", type=int, default=15)
    s = sub.add_parser("section")
    s.add_argument("ref")
    s.add_argument("heading")
    g = sub.add_parser("grep")
    g.add_argument("ref")
    g.add_argument("pattern")
    g.add_argument("--context", type=int, default=2)
    sub.add_parser("read").add_argument("ref")
    for name in ("section", "grep", "read"):
        sub.choices[name].add_argument("--max-chars", type=int, default=MAX_CHARS)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return run(args, Path(args.project_root).resolve())
    except (ValueError, OSError) as e:
        print(f"doc_nav: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
