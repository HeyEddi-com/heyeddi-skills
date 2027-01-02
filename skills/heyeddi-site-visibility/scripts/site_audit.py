#!/usr/bin/env python3
"""Search and AI-answer visibility audit for a website or a site's repo.

Read-only. `--url` sends GET requests for the page, robots.txt, sitemap.xml,
llms.txt and up to `--max-pages` sitemap pages. `--dir` reads HTML and
crawler files from a folder (built output such as dist/ or public/, or a repo).
`--page` reads one HTML file that is being made, and skips the site-wide files.

Exit 0: no errors. Exit 1 with --check: at least one error.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import asdict, dataclass, field
from html.parser import HTMLParser
from pathlib import Path

USER_AGENT = "heyeddi-site-audit/1.0 (+read-only visibility check)"

# Crawlers that feed AI answers and AI training. Blocking the answer and search
# bots hides the site from assistants; blocking training bots is a choice.
AI_ANSWER_BOTS = (
    "OAI-SearchBot",
    "ChatGPT-User",
    "Claude-SearchBot",
    "Claude-User",
    "PerplexityBot",
    "Perplexity-User",
)
AI_TRAINING_BOTS = ("GPTBot", "ClaudeBot", "Google-Extended", "Applebot-Extended", "CCBot")
SEARCH_BOTS = ("Googlebot", "Bingbot")

SKIP_DIRS = {"node_modules", ".git", ".venv", "venv", "__pycache__", ".cache", "coverage", ".nuxt", ".output"}
MIN_TEXT_WORDS = 80
TITLE_RANGE = (10, 60)
DESCRIPTION_RANGE = (50, 160)
LARGE_IMAGE_BYTES = 300_000
APP_ROUTE = re.compile(r"^/(app|dashboard|account|settings|admin|login|log-in|signin|sign-in|logout|forgot-password|reset-password|verify-email|auth)(/|$)", re.I)


@dataclass
class Finding:
    id: str
    severity: str  # error | warn | info
    where: str
    message: str
    fix: str = ""


@dataclass
class Report:
    targets: list[str] = field(default_factory=list)
    pages: list[dict] = field(default_factory=list)
    findings: list[Finding] = field(default_factory=list)

    def add(self, *args, **kwargs) -> None:
        self.findings.append(Finding(*args, **kwargs))

    def to_dict(self) -> dict:
        counts = {s: sum(1 for f in self.findings if f.severity == s) for s in ("error", "warn", "info")}
        return {
            "targets": self.targets,
            "counts": counts,
            "pages": self.pages,
            "findings": [asdict(f) for f in self.findings],
        }


class PageParser(HTMLParser):
    """Collects the head tags and visible text that crawlers see without JavaScript."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.lang = ""
        self.title = ""
        self.meta: dict[str, str] = {}
        self.links: dict[str, str] = {}
        self.h1 = 0
        self.images_without_alt = 0
        self.images_without_size = 0
        self.json_ld: list[str] = []
        self.blocking_scripts = 0
        self.text_parts: list[str] = []
        self._stack: list[str] = []
        self._in_head = False
        self._script_type: str | None = None
        self._buffer: list[str] = []

    def handle_starttag(self, tag, attrs):
        a = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "head":
            self._in_head = True
        elif tag == "body":
            self._in_head = False
        elif tag == "meta":
            key = (a.get("name") or a.get("property") or "").lower()
            if key:
                self.meta[key] = a.get("content", "")
        elif tag == "link":
            for rel in a.get("rel", "").lower().split():
                self.links.setdefault(rel, a.get("href", ""))
        elif tag == "h1":
            self.h1 += 1
        elif tag == "img":
            if "alt" not in a:
                self.images_without_alt += 1
            if not (a.get("width") and a.get("height")):
                self.images_without_size += 1
        elif tag == "script":
            self._script_type = a.get("type", "").lower()
            self._buffer = []
            is_module = self._script_type == "module"
            if self._in_head and a.get("src") and not ("defer" in a or "async" in a or is_module):
                self.blocking_scripts += 1
        if tag not in ("meta", "link", "img", "br", "hr", "input", "source"):
            self._stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "script" and self._script_type == "application/ld+json":
            self.json_ld.append("".join(self._buffer))
        if tag == "script":
            self._script_type = None
        if tag == "head":
            self._in_head = False
        if tag not in self._stack:
            return
        while self._stack:
            if self._stack.pop() == tag:
                break

    def handle_data(self, data):
        current = self._stack[-1] if self._stack else ""
        if current == "title":
            self.title += data
        elif current == "script":
            self._buffer.append(data)
        elif current not in ("style", "noscript", "template") and not self._in_head:
            self.text_parts.append(data)

    @property
    def words(self) -> int:
        return len(" ".join(self.text_parts).split())


def audit_html(html: str, where: str, report: Report) -> dict:
    p = PageParser()
    p.feed(html)
    title = " ".join(p.title.split())
    description = p.meta.get("description", "").strip()
    page = {"where": where, "title": title, "description": description, "words_without_js": p.words}
    report.pages.append(page)

    if not title:
        report.add("title-missing", "error", where, "No <title>.", "Add a unique title that names the page and the product.")
    elif not TITLE_RANGE[0] <= len(title) <= TITLE_RANGE[1]:
        report.add("title-length", "warn", where, f"Title is {len(title)} characters.", f"Keep it {TITLE_RANGE[0]}-{TITLE_RANGE[1]} so results do not cut it.")
    if not description:
        report.add("description-missing", "error", where, "No meta description.", "Add one sentence that says who the page is for and what they get.")
    elif not DESCRIPTION_RANGE[0] <= len(description) <= DESCRIPTION_RANGE[1]:
        report.add("description-length", "warn", where, f"Meta description is {len(description)} characters.", f"Keep it {DESCRIPTION_RANGE[0]}-{DESCRIPTION_RANGE[1]}.")
    robots_meta = p.meta.get("robots", "").lower()
    if "noindex" in robots_meta:
        report.add("noindex", "error", where, "Page tells search engines not to index it.", "Remove noindex unless the page must stay out of search.")
    if not p.lang:
        report.add("lang-missing", "warn", where, "<html> has no lang attribute.", 'Add lang="en" (or the page language).')
    if "viewport" not in p.meta:
        report.add("viewport-missing", "warn", where, "No viewport meta tag.", "Mobile-first indexing needs a responsive viewport.")
    if "canonical" not in p.links:
        report.add("canonical-missing", "warn", where, "No canonical link.", "Add <link rel=\"canonical\"> with the page's own URL.")
    if p.h1 == 0:
        report.add("h1-missing", "warn", where, "No <h1> in the HTML.", "One h1 that states what the page offers.")
    elif p.h1 > 1:
        report.add("h1-many", "info", where, f"{p.h1} h1 tags.", "One h1 per page reads clearer to crawlers.")
    missing_og = [k for k in ("og:title", "og:description", "og:image") if k not in p.meta]
    if missing_og:
        report.add("open-graph", "warn", where, f"Missing {', '.join(missing_og)}.", "Shared links and some assistants use Open Graph tags for the card.")
    if not p.json_ld:
        report.add("schema-missing", "warn", where, "No schema.org JSON-LD.", "Add Organization plus SoftwareApplication, Product, or Article data that matches the page.")
    for raw in p.json_ld:
        try:
            json.loads(raw)
        except json.JSONDecodeError:
            report.add("schema-invalid", "error", where, "A JSON-LD block does not parse.", "Fix the JSON so crawlers can read it.")
    if p.words < MIN_TEXT_WORDS:
        report.add(
            "needs-javascript",
            "error",
            where,
            f"Only {p.words} words of text without JavaScript.",
            "Most AI crawlers do not run JavaScript. Prerender or server-render the page (SSG) so the content is in the HTML.",
        )
    if p.images_without_alt:
        report.add("img-alt", "warn", where, f"{p.images_without_alt} images without alt.", "Describe each image; use alt=\"\" for decoration.")
    if p.images_without_size:
        report.add("img-size", "info", where, f"{p.images_without_size} images without width and height.", "Set both to avoid layout shift.")
    if p.blocking_scripts:
        report.add("blocking-script", "warn", where, f"{p.blocking_scripts} scripts in <head> block rendering.", "Add defer, or type=\"module\".")
    return page


PLACEHOLDER_HOST = re.compile(r"^https?://([\w-]+\.)*(example\.(com|org|net)|localhost|127\.0\.0\.1)(?=[:/]|$)", re.I)


def audit_page(html: str, where: str, report: Report, rendered_words: int | None = None) -> dict:
    """One page that is being made. Basics are errors, and what needs the real domain is listed as info.

    `rendered_words` is the word count after scripts ran: a page is allowed to be short, and is not
    allowed to keep its text from readers that do not run scripts.
    """
    draft = Report()
    page = audit_html(html, where, draft)
    p = PageParser()
    p.feed(html)
    for f in draft.findings:
        if f.id == "canonical-missing":
            f.severity, f.fix = "info", "Add it when the public address is known. Do not invent one."
        elif f.id == "schema-missing":
            f.severity = "error"
        elif f.id == "open-graph":
            missing = [k for k in ("og:title", "og:description") if k not in p.meta]
            if "og:image" not in p.meta:
                report.add("og-image-missing", "info", where, "No og:image.", "Make a 1200x630 card. It needs the full public address.")
            if not missing:
                continue
            f.severity, f.message = "error", f"Missing {', '.join(missing)}."
        elif f.id == "needs-javascript":
            continue
        report.findings.append(f)
    if rendered_words and p.words < rendered_words * 0.5:
        report.add("needs-javascript", "error", where, f"{p.words} words in the HTML, {rendered_words} after scripts run.", "Put the text in the HTML. Most AI crawlers do not run JavaScript.")
    addresses = [p.links.get("canonical", ""), p.meta.get("og:url", ""), p.meta.get("og:image", "")]
    invented = [a for a in addresses if PLACEHOLDER_HOST.match(a)]
    if invented:
        report.add("placeholder-address", "error", where, f"Invented or local address: {invented[0]}", "Use the real public address, or leave the tag out and list it for the owner.")
    words = {w.lower() for w in re.findall(r"[^\W\d_]{4,}", page["title"])}
    body = " ".join(p.text_parts).lower()
    if words and sum(w in body for w in words) / len(words) < 0.5:
        report.add("title-not-on-page", "warn", where, "Most words of the title do not appear on the page.", "Say on the page what the title promises, in the same plain words.")
    report.pages.append(page)
    return page


# robots.txt


def parse_robots(text: str) -> dict[str, list[str]]:
    """Map lowercase user-agent to its Disallow rules."""
    groups: dict[str, list[str]] = {}
    agents: list[str] = []
    in_rules = False
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        key, value = (part.strip() for part in line.split(":", 1))
        key = key.lower()
        if key == "user-agent":
            if in_rules:
                agents, in_rules = [], False
            agents.append(value.lower())
            for agent in agents:
                groups.setdefault(agent, [])
        elif key in ("disallow", "allow"):
            in_rules = True
            if key == "disallow":
                for agent in agents:
                    groups[agent].append(value)
    return groups


def blocks_site(groups: dict[str, list[str]], bot: str) -> bool:
    rules = groups.get(bot.lower())
    if rules is None:
        rules = groups.get("*", [])
    return "/" in rules


def audit_robots(text: str | None, where: str, report: Report) -> list[str]:
    if text is None:
        report.add("robots-missing", "warn", where, "No robots.txt.", "Add one that allows search and AI answer bots and names the sitemap.")
        return []
    groups = parse_robots(text)
    for bot in SEARCH_BOTS:
        if blocks_site(groups, bot):
            report.add("robots-blocks-search", "error", where, f"robots.txt blocks {bot}.", "Search engines cannot index a blocked site.")
    blocked_answer = [b for b in AI_ANSWER_BOTS if blocks_site(groups, b)]
    if blocked_answer:
        report.add(
            "robots-blocks-ai-answers",
            "error",
            where,
            f"robots.txt blocks AI answer bots: {', '.join(blocked_answer)}.",
            "These bots fetch pages to cite them in answers. Allow them unless the owner chose otherwise.",
        )
    blocked_training = [b for b in AI_TRAINING_BOTS if blocks_site(groups, b)]
    if blocked_training:
        report.add(
            "robots-blocks-ai-training",
            "info",
            where,
            f"robots.txt blocks AI training bots: {', '.join(blocked_training)}.",
            "A valid choice. Record it as a decision so nobody undoes it by accident.",
        )
    sitemaps = re.findall(r"(?im)^\s*sitemap:\s*(\S+)", text)
    if not sitemaps:
        report.add("robots-no-sitemap", "warn", where, "robots.txt names no sitemap.", "Add a Sitemap: line with the full URL.")
    return sitemaps


def sitemap_urls(xml: str) -> list[str]:
    return [u.strip() for u in re.findall(r"<loc>\s*([^<]+?)\s*</loc>", xml)]


def audit_llms(text: str | None, where: str, report: Report) -> None:
    if text is None:
        report.add("llms-missing", "info", where, "No llms.txt.", "Optional: a short markdown map of the site for assistants. Cheap to add; few crawlers read it today.")
    elif not text.lstrip().startswith("#"):
        report.add("llms-format", "warn", where, "llms.txt does not start with a # title.", "Start with '# <Site name>', then a one-line summary and links.")


# Remote mode


def _host(netloc_or_url: str) -> tuple[str, int | None]:
    parsed = urllib.parse.urlparse(netloc_or_url if "//" in netloc_or_url else f"//{netloc_or_url}")
    host = (parsed.hostname or "").lower()
    return (host[4:] if host.startswith("www.") else host), parsed.port


def same_site(url: str, netloc: str) -> bool:
    """True only for http(s) URLs on the audited host (www. or not, same port)."""
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return False
    return _host(url) == _host(netloc)


class SameSiteRedirects(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only when it stays on the audited host."""

    def __init__(self, netloc: str) -> None:
        super().__init__()
        self.netloc = netloc

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        target = urllib.parse.urljoin(req.full_url, newurl)
        if not same_site(target, self.netloc):
            raise urllib.error.HTTPError(req.full_url, code, f"redirect to another host refused: {target}", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, target)


def fetch(url: str, timeout: int = 15) -> tuple[int, str]:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT}, method="GET")
    opener = urllib.request.build_opener(SameSiteRedirects(urllib.parse.urlparse(url).netloc))
    try:
        with opener.open(request, timeout=timeout) as response:
            body = response.read(3_000_000).decode(response.headers.get_content_charset() or "utf-8", "replace")
            return response.status, body
    except urllib.error.HTTPError as exc:
        return exc.code, ""
    except (urllib.error.URLError, TimeoutError, ValueError) as exc:
        return 0, str(exc)


def audit_url(url: str, report: Report, max_pages: int, fetcher=fetch) -> None:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        report.add("bad-url", "error", url, "Not an http(s) URL.")
        return
    origin = f"{parsed.scheme}://{parsed.netloc}"
    report.targets.append(url)
    if parsed.scheme != "https":
        report.add("no-https", "error", url, "Site is served over http.", "Serve over https and redirect http.")

    status, robots = fetcher(f"{origin}/robots.txt")
    sitemaps = audit_robots(robots if status == 200 else None, f"{origin}/robots.txt", report)
    status, llms = fetcher(f"{origin}/llms.txt")
    audit_llms(llms if status == 200 else None, f"{origin}/llms.txt", report)

    # Only URLs on the audited host are fetched: robots.txt and sitemaps are
    # remote input and could point at internal addresses.
    pages = [url]
    foreign = [s for s in sitemaps if not same_site(s, parsed.netloc)]
    if foreign:
        report.add("sitemap-off-site", "warn", f"{origin}/robots.txt", f"robots.txt names a sitemap on another host: {foreign[0]}. Not fetched.", "Name this host's own sitemap URL.")
    local = [s for s in sitemaps if same_site(s, parsed.netloc)]
    sitemap_url = local[0] if local else f"{origin}/sitemap.xml"
    status, xml = fetcher(sitemap_url)
    if status == 200 and "<loc>" in xml:
        locs = sitemap_urls(xml)
        if xml.lstrip().find("<sitemapindex") != -1 and locs:
            children = [u for u in locs if same_site(u, parsed.netloc)]
            if len(children) < len(locs):
                report.add("sitemap-off-site", "warn", sitemap_url, "The sitemap index points at another host. Those sitemaps were not fetched.", "List only this host's sitemaps.")
            status, xml = fetcher(children[0]) if children else (0, "")
            locs = sitemap_urls(xml) if status == 200 else []
        report.pages.append({"where": sitemap_url, "sitemap_urls": len(locs)})
        off_site = [u for u in locs if not same_site(u, parsed.netloc)]
        if off_site:
            report.add("sitemap-off-site", "warn", sitemap_url, f"{len(off_site)} sitemap URLs point at another host.", "List only this host's canonical URLs.")
        app_pages = [u for u in locs if APP_ROUTE.search(urllib.parse.urlparse(u).path)]
        if app_pages:
            report.add(
                "sitemap-app-pages",
                "warn",
                sitemap_url,
                f"Sitemap lists {len(app_pages)} sign-in or app pages: {', '.join(urllib.parse.urlparse(u).path for u in app_pages[:5])}.",
                "List the marketing pages people search for. Leave sign-in and signed-in routes out, and noindex them.",
            )
        # Sign-in and app pages are flagged above; the page budget goes to pages people search for.
        pages += [u for u in locs if u.rstrip("/") != url.rstrip("/") and u not in off_site and u not in app_pages]
    else:
        report.add("sitemap-missing", "error", sitemap_url, "No sitemap found.", "Generate sitemap.xml at build time and name it in robots.txt.")

    for page_url in pages[: max(1, max_pages)]:
        status, html = fetcher(page_url)
        if status != 200:
            report.add("page-status", "error", page_url, f"GET returned {status or 'no response'}.", "Every sitemap URL should return 200.")
            continue
        audit_html(html, page_url, report)


# Local mode


def detect_stack(root: Path) -> dict:
    package = root / "package.json"
    if not package.is_file():
        return {}
    try:
        data = json.loads(package.read_text())
    except (json.JSONDecodeError, OSError):
        return {}
    deps = {**data.get("dependencies", {}), **data.get("devDependencies", {})}
    known = ("nuxt", "astro", "next", "@quasar/app-vite", "quasar", "vite-ssg", "vitepress", "vue", "react", "svelte", "@sveltejs/kit")
    found = [name for name in known if name in deps]
    prerender = any(name in deps for name in ("nuxt", "astro", "next", "vite-ssg", "vitepress", "@sveltejs/kit", "vite-plugin-ssr", "vike"))
    return {"frameworks": found, "prerender_capable": prerender}


def walk(root: Path):
    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.relative_to(root).parts):
            continue
        if path.is_file():
            yield path


def find_first(root: Path, name: str) -> Path | None:
    for folder in ("", "public", "static", "dist", "build", "out", "dist/spa", "docs/.vitepress/dist"):
        candidate = root / folder / name
        if candidate.is_file():
            return candidate
    return None


def audit_dir(root: Path, report: Report, max_pages: int) -> None:
    root = root.resolve()
    report.targets.append(str(root))
    stack = detect_stack(root)
    if stack:
        report.pages.append({"where": str(root / "package.json"), **stack})
    robots = find_first(root, "robots.txt")
    audit_robots(robots.read_text(errors="replace") if robots else None, str(robots or root / "robots.txt"), report)
    llms = find_first(root, "llms.txt")
    audit_llms(llms.read_text(errors="replace") if llms else None, str(llms or root / "llms.txt"), report)

    files = list(walk(root))
    has_sitemap = any(f.name.startswith("sitemap") and f.suffix == ".xml" for f in files)
    sitemap_in_config = any(
        f.suffix in (".js", ".ts", ".mjs", ".json") and "sitemap" in f.read_text(errors="ignore").lower()
        for f in files
        if f.name.split(".")[0] in ("vite", "nuxt", "astro", "next", "quasar", "package")
    )
    if not has_sitemap and not sitemap_in_config:
        report.add("sitemap-missing", "error", str(root), "No sitemap file or sitemap plugin found.", "Generate sitemap.xml at build time.")

    html_files = [f for f in files if f.suffix == ".html"]
    if not html_files:
        report.add("no-html", "info", str(root), "No .html files found.", "Build the site, then run --dir on the build output (dist/).")
    for path in html_files[: max(1, max_pages)]:
        audit_html(path.read_text(errors="replace"), str(path), report)

    if stack.get("frameworks") and not stack.get("prerender_capable"):
        spa_pages = [p for p in report.pages if p.get("words_without_js", MIN_TEXT_WORDS) < MIN_TEXT_WORDS]
        if spa_pages:
            report.add(
                "spa-without-prerender",
                "error",
                str(root / "package.json"),
                f"Client-rendered app ({', '.join(stack['frameworks'])}) with no prerender step.",
                "For Vue: vite-ssg or Quasar SSG mode for marketing routes. Keep the app shell client-rendered if needed.",
            )
    for path in files:
        if path.suffix.lower() in (".png", ".jpg", ".jpeg") and path.stat().st_size > LARGE_IMAGE_BYTES:
            report.add("large-image", "warn", str(path), f"{path.stat().st_size // 1000} KB image.", "Serve WebP or AVIF and resize to display size.")


def format_text(data: dict) -> str:
    lines = [f"Targets: {', '.join(data['targets'])}", f"Errors {data['counts']['error']}  Warnings {data['counts']['warn']}  Info {data['counts']['info']}", ""]
    for severity in ("error", "warn", "info"):
        for f in data["findings"]:
            if f["severity"] == severity:
                lines.append(f"[{severity}] {f['id']} at {f['where']}: {f['message']}")
                if f["fix"]:
                    lines.append(f"    fix: {f['fix']}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--url", action="append", default=[], help="Public page to audit (repeatable).")
    parser.add_argument("--dir", "--project-root", action="append", default=[], help="Repo or build folder to audit (repeatable).")
    parser.add_argument("--page", action="append", default=[], help="One HTML file that is being made (repeatable). Skips robots.txt, sitemap and llms.txt.")
    parser.add_argument("--max-pages", type=int, default=20)
    parser.add_argument("--json", action="store_true", help="Print JSON instead of text.")
    parser.add_argument("--check", action="store_true", help="Exit 1 when any error is found.")
    args = parser.parse_args(argv)
    if not args.url and not args.dir and not args.page:
        parser.error("give --url, --dir or --page")

    report = Report()
    for url in args.url:
        audit_url(url, report, args.max_pages)
    for file in args.page:
        path = Path(file)
        if not path.is_file():
            parser.error(f"not a file: {file}")
        report.targets.append(str(path))
        audit_page(path.read_text(encoding="utf-8", errors="replace"), str(path), report)
    for folder in args.dir:
        path = Path(folder)
        if not path.is_dir():
            parser.error(f"not a folder: {folder}")
        audit_dir(path, report, args.max_pages)

    data = report.to_dict()
    print(json.dumps(data, indent=2) if args.json else format_text(data))
    return 1 if args.check and data["counts"]["error"] else 0


if __name__ == "__main__":
    sys.exit(main())
