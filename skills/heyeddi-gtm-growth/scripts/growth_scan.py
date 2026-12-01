#!/usr/bin/env python3
"""Map a product repo for an activation audit: routes, signup and onboarding
files, analytics providers, and the event names the code sends.

Read-only. The agent still traces the flow by reading the files it lists.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

SKIP_DIRS = {"node_modules", ".git", ".venv", "venv", "__pycache__", "dist", "build", ".nuxt", ".output", "coverage", ".dart_tool", "ios", "android"}
CODE_SUFFIXES = {".vue", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".py", ".dart", ".svelte", ".astro"}
FLOW_WORDS = re.compile(r"sign[-_]?up|register|onboard|welcome|getting[-_]?started|first[-_]?run|invite|trial|checkout|pricing|login|sign[-_]?in|verify[-_]?email|setup[-_]?wizard", re.I)

ROUTE_PATTERNS = [
    re.compile(r"""\bpath\s*:\s*['"](/[^'"]*)['"]"""),  # vue-router, react-router objects
    re.compile(r"""@(?:app|router|api)\.(?:get|post|put|patch|delete|route)\(\s*['"](/[^'"]*)['"]"""),  # FastAPI, Flask
    re.compile(r"""<Route[^>]*\bpath=['"](/[^'"]*)['"]"""),
    re.compile(r"""GoRoute\([^)]*path:\s*['"](/[^'"]*)['"]"""),
]
EVENT_PATTERNS = [
    re.compile(r"""\b(?:analytics|posthog|mixpanel|amplitude|segment|rudderanalytics|umami|heap)\??\.(?:track|capture|logEvent)\(\s*['"]([^'"]+)['"]"""),
    re.compile(r"""\b(?:track|capture|trackEvent)\(\s*['"]([^'"]+)['"]"""),
    re.compile(r"""\blogEvent\(\s*[\w.]+\s*,\s*['"]([^'"]+)['"]"""),
    re.compile(r"""\bgtag\(\s*['"]event['"]\s*,\s*['"]([^'"]+)['"]"""),
    re.compile(r"""\bplausible\(\s*['"]([^'"]+)['"]"""),
]
PROVIDERS = {
    "posthog": re.compile(r"posthog", re.I),
    "mixpanel": re.compile(r"mixpanel", re.I),
    "amplitude": re.compile(r"amplitude", re.I),
    "segment": re.compile(r"analytics\.load|@segment/", re.I),
    "google-analytics": re.compile(r"gtag\(|googletagmanager", re.I),
    "plausible": re.compile(r"plausible", re.I),
    "umami": re.compile(r"umami", re.I),
    "firebase-analytics": re.compile(r"firebase/analytics|getAnalytics\(|firebase_analytics"),
}
NOT_FLOW_ROUTE = re.compile(r"^/(api/)?(ops|admin|internal)(/|$)", re.I)
TEST_FILE = re.compile(r"(^|/)(tests?|__tests__|e2e|spec)/|(^|/)test_[^/]*$|\.(spec|test)\.[a-z]+$", re.I)
PARAM = re.compile(r"\{[^}]*\}|:[A-Za-z_]\w*\*?|\[[^\]]*\]")


def is_flow_route(route: str) -> bool:
    """Admin routes and path parameters (such as {github_login}) are not signup steps."""
    return not NOT_FLOW_ROUTE.search(route) and bool(FLOW_WORDS.search(PARAM.sub("", route)))


PAGE_DIRS = ("pages", "src/pages", "app/routes", "src/routes", "src/app")


def code_files(root: Path):
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS or part.startswith(".") and part != "." for part in rel.parts[:-1]):
            continue
        if path.is_file() and path.suffix in CODE_SUFFIXES:
            yield path, str(rel)


def scan(root: Path) -> dict:
    routes: dict[str, list[str]] = {}
    events: dict[str, list[str]] = {}
    providers: set[str] = set()
    flow_files: list[str] = []
    for path, rel in code_files(root):
        try:
            text = path.read_text(errors="ignore")
        except OSError:
            continue
        if FLOW_WORDS.search(rel) and not TEST_FILE.search(rel):
            flow_files.append(rel)
        for pattern in ROUTE_PATTERNS:
            for match in pattern.finditer(text):
                routes.setdefault(match.group(1), []).append(rel)
        for pattern in EVENT_PATTERNS:
            for match in pattern.finditer(text):
                events.setdefault(match.group(1), []).append(rel)
        for name, pattern in PROVIDERS.items():
            if pattern.search(text):
                providers.add(name)
    for folder in PAGE_DIRS:
        base = root / folder
        if base.is_dir():
            for page in sorted(base.rglob("*")):
                if page.is_file() and page.suffix in CODE_SUFFIXES:
                    route = "/" + str(page.relative_to(base).with_suffix("")).replace("index", "").strip("/")
                    routes.setdefault(route, []).append(str(page.relative_to(root)))
    flow_routes = sorted(r for r in routes if is_flow_route(r))
    gaps = []
    if not providers:
        gaps.append("No analytics provider found: activation cannot be measured yet.")
    elif not events:
        gaps.append("An analytics provider is loaded but no named events were found: only page views are tracked.")
    if not flow_routes and not flow_files:
        gaps.append("No signup or onboarding route or file found by name: trace the first screen by hand.")
    return {
        "root": str(root),
        "providers": sorted(providers),
        "routes": {route: sorted(set(files)) for route, files in sorted(routes.items())},
        "flow_routes": flow_routes,
        "flow_files": flow_files,
        "events": {name: sorted(set(files)) for name, files in sorted(events.items())},
        "gaps": gaps,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dir", "--project-root", default=".", help="Product repo root.")
    args = parser.parse_args(argv)
    root = Path(args.dir).resolve()
    if not root.is_dir():
        parser.error(f"not a folder: {root}")
    print(json.dumps(scan(root), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
