"""Capture a running web app as clips and stills, with a visible pointer and click ripples.

    video.py capture <url> --steps steps.json --out <dir> [--viewport desktop|phone] [--allow TEXT]

Works for any page a browser can open: a local web app, or a Flutter web build
(`flutter run -d web-server --web-port 8080`) shown at the phone size.
Steps file: a JSON list of {"do": "goto|click|type|wait|scroll|shot", ...}.
The clip is filmed at the viewport size (390x844 on a phone), so use the stills, which are 3x, where
sharpness matters. Writes <out>/capture.webm, <out>/events.json (every click with time and position)
and <out>/<name>.png for each `shot`. Exits 1 when a page shows an email, a token or a key.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

VIEWPORTS = {
    "desktop": {"width": 1920, "height": 1080, "scale": 1, "touch": False},
    "phone": {"width": 390, "height": 844, "scale": 3, "touch": True},
}
ACTIONS = {
    "goto": ("url",),
    "click": ("selector",),
    "type": ("selector", "text"),
    "wait": ("ms",),
    "scroll": ("y",),
    "shot": ("name",),
}
SENSITIVE = {
    "email address": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}"),
    "JWT or bearer token": re.compile(r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}"),
    "AWS access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "secret key": re.compile(r"\b(?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]{10,}"),
    "long hex secret": re.compile(r"\b[0-9a-f]{40,}\b"),
}
NAME = re.compile(r"^[A-Za-z0-9._-]+$")

POINTER = """
(() => {
  const add = () => {
    if (document.getElementById('__ptr')) return;
    const css = document.createElement('style');
    css.textContent = '#__ptr{position:fixed;z-index:2147483647;left:0;top:0;width:26px;height:26px;margin:-4px 0 0 -4px;'
      + 'pointer-events:none;transition:transform .55s cubic-bezier(.4,0,.2,1);'
      + 'background:url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 24 24%27%3E%3Cpath d=%27M3 2l7 19 3-8 8-3z%27 fill=%27white%27 stroke=%27black%27 stroke-width=%271.6%27 stroke-linejoin=%27round%27/%3E%3C/svg%3E") no-repeat}'
      + '.__rip{position:fixed;z-index:2147483646;width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%;'
      + 'border:3px solid #3b82f6;pointer-events:none;animation:__rip .6s ease-out forwards}'
      + '@keyframes __rip{to{transform:scale(4.5);opacity:0}}';
    document.documentElement.append(css);
    const p = document.createElement('div'); p.id = '__ptr';
    p.style.transform = 'translate(' + (innerWidth / 2) + 'px,' + (innerHeight + 40) + 'px)';
    document.documentElement.append(p);
    window.__ptrTo = (x, y) => { p.style.transform = 'translate(' + x + 'px,' + y + 'px)'; };
    window.__ripple = (x, y) => {
      const r = document.createElement('div'); r.className = '__rip';
      r.style.left = x + 'px'; r.style.top = y + 'px';
      document.documentElement.append(r); setTimeout(() => r.remove(), 700);
    };
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', add); else add();
})();
"""


class CaptureError(Exception):
    pass


def validate_steps(steps) -> list[str]:
    """Return what is wrong with a steps list, before a browser is opened."""
    if not isinstance(steps, list) or not steps:
        return ["steps must be a non-empty JSON list"]
    found = []
    names = set()
    for number, step in enumerate(steps, 1):
        action = step.get("do") if isinstance(step, dict) else None
        if action not in ACTIONS:
            found.append(f"step {number}: `do` must be one of {', '.join(ACTIONS)}")
            continue
        missing = [key for key in ACTIONS[action] if key not in step]
        if missing:
            found.append(f"step {number} ({action}): missing {', '.join(missing)}")
        if action == "shot" and "name" in step:
            if not NAME.fullmatch(str(step["name"])):
                found.append(f"step {number}: shot name `{step['name']}` may only use letters, digits, . _ -")
            elif step["name"] in names:
                found.append(f"step {number}: shot name `{step['name']}` is used twice")
            names.add(step["name"])
    if steps and isinstance(steps[0], dict) and steps[0].get("do") != "goto":
        found.append("step 1 must be `goto`")
    return found


def scan_sensitive(text: str, allow: list[str] | None = None) -> list[str]:
    """Return one line per sensitive match in the visible text, minus the allowed strings."""
    skip = set(allow or [])
    found = []
    for label, pattern in SENSITIVE.items():
        for match in pattern.findall(text):
            if match not in skip:
                shown = match if len(match) <= 12 else match[:6] + "..." + match[-3:]
                found.append(f"{label}: {shown}")
    return sorted(set(found))


def visible_text(page) -> str:
    return page.evaluate(
        "() => document.body.innerText + '\\n' + [...document.querySelectorAll('input,textarea')]"
        ".filter(e => e.type !== 'password').map(e => e.value).join('\\n')"
    )


def point_at(page, selector: str, clock, events: list, kind: str) -> tuple[float, float]:
    target = page.locator(selector).first
    target.scroll_into_view_if_needed()
    box = target.bounding_box()
    if not box:
        raise CaptureError(f"`{selector}` has no size on the page")
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    page.evaluate("([x, y]) => window.__ptrTo && window.__ptrTo(x, y)", [x, y])
    page.wait_for_timeout(650)
    events.append({"t": round(clock(), 2), "do": kind, "selector": selector, "x": round(x), "y": round(y)})
    return x, y


def run(url_steps: list, options: dict) -> dict:
    from playwright.sync_api import sync_playwright

    shape = VIEWPORTS[options["viewport"]]
    out: Path = options["out"]
    out.mkdir(parents=True, exist_ok=True)
    events: list = []
    findings: list = []
    with sync_playwright() as play:
        browser = play.chromium.launch(executable_path=options.get("chrome"), args=["--hide-scrollbars"])
        context = browser.new_context(
            viewport={"width": shape["width"], "height": shape["height"]},
            device_scale_factor=shape["scale"],
            has_touch=shape["touch"],
            is_mobile=shape["touch"],
            record_video_dir=str(out / "_video"),
            # Playwright films at CSS size: a larger size leaves the page in a corner. Stills are sharp (scale 3).
            record_video_size={"width": shape["width"], "height": shape["height"]},
        )
        context.add_init_script(POINTER)
        page = context.new_page()
        begin = time.monotonic()
        clock = lambda: time.monotonic() - begin  # noqa: E731
        for number, step in enumerate(url_steps, 1):
            action = step["do"]
            if action == "goto":
                page.goto(step["url"], wait_until="load")
                page.wait_for_timeout(500)
            elif action == "click":
                x, y = point_at(page, step["selector"], clock, events, "click")
                page.evaluate("([x, y]) => window.__ripple && window.__ripple(x, y)", [x, y])
                page.locator(step["selector"]).first.click()
                page.wait_for_timeout(int(step.get("after", 600)))
            elif action == "type":
                point_at(page, step["selector"], clock, events, "type")
                page.locator(step["selector"]).first.click()
                page.keyboard.type(str(step["text"]), delay=int(step.get("delay", 60)))
                page.wait_for_timeout(300)
            elif action == "wait":
                page.wait_for_timeout(int(step["ms"]))
            elif action == "scroll":
                page.mouse.wheel(0, int(step["y"]))
                page.wait_for_timeout(600)
            elif action == "shot":
                page.screenshot(path=str(out / f"{step['name']}.png"))
                events.append({"t": round(clock(), 2), "do": "shot", "name": step["name"]})
            for line in scan_sensitive(visible_text(page), options.get("allow")):
                findings.append(f"step {number} ({action}): {line}")
        video = page.video
        context.close()
        browser.close()
        clip = out / "capture.webm"
        Path(video.path()).replace(clip)
    (out / "_video").rmdir()
    (out / "events.json").write_text(json.dumps(events, indent=2) + "\n", encoding="utf-8")
    return {"clip": str(clip), "events": len(events), "seconds": round(clock(), 1), "sensitive": sorted(set(findings))}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="video.py capture", description=__doc__.splitlines()[0])
    parser.add_argument("url", help="the page to open first, for example http://127.0.0.1:5173")
    parser.add_argument("--steps", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--viewport", choices=sorted(VIEWPORTS), default="desktop")
    parser.add_argument("--allow", action="append", default=[], help="a visible string that is fine to show, such as a test email")
    parser.add_argument("--chrome", help="path to the headless shell (video.py fills this in)")
    args = parser.parse_args(argv)
    try:
        steps = json.loads(args.steps.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        print(f"cannot read steps: {error}", file=sys.stderr)
        return 2
    bad = validate_steps(steps)
    if bad:
        print("\n".join(bad), file=sys.stderr)
        return 2
    if steps[0].get("url") in (None, "", "-"):
        steps[0]["url"] = args.url
    elif not steps[0]["url"].startswith(("http://", "https://", "file://")):
        steps[0]["url"] = args.url.rstrip("/") + "/" + steps[0]["url"].lstrip("/")
    try:
        result = run(steps, {"viewport": args.viewport, "out": args.out.resolve(), "allow": args.allow, "chrome": args.chrome})
    except CaptureError as error:
        print(error, file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    if result["sensitive"]:
        print("the capture shows data that should not be public; use test data or pass --allow for a safe string", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
