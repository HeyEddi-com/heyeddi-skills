#!/usr/bin/env python3
"""Finish check on a rendered page: does it move, do buttons react, is text short, is anything cut off or empty.

It measures pixels, so movement made with CSS, JavaScript, canvas or video all count. It cannot tell
whether the movement or the words are good: a person or the agent looks at the page for that.
"""
from __future__ import annotations

import argparse
import base64
import importlib.util
import io
import json
import os
import sys
from datetime import date
from pathlib import Path

from _heyeddi_paths import visual_audit_dir
from _skill_cli import emit, fail, resolve_project_root

PROBE_JS = (Path(__file__).parent / "premium_probe.js").read_text(encoding="utf-8")
DESKTOP, PHONE = (1440, 900), (390, 844)
SCROLL_STEP, MAX_STOPS = 700, 5
MOVED_PCT = 1.0      # share of the screen that must change
MOVED_FRAMES = 3     # one late image or font swap is a single change, not movement
MAX_BUTTONS = 12
# Persuade text budgets. Measured on 12 product sites; see reference/premium-audit.md.
FIRST_SCREEN_WORDS, BLOCK_WORDS, PAGE_WORDS = 45, 40, 450
EMPTY_PCT = 10.0     # largest empty rectangle on an app screen


def changed_pct(a, b) -> float:
    """Percent of pixels that differ by more than 14 of 255 between two equal-size grey images."""
    from PIL import ImageChops

    hist = ImageChops.difference(a, b).histogram()
    return 100.0 * sum(hist[14:]) / (a.width * a.height)


def movement(frames: list) -> dict:
    """Movement in a run of frames: how far it got from the last frame, and how many steps changed."""
    if len(frames) < 2:
        return {"moved": False, "pct": 0.0, "steps": 0}
    pct = max(changed_pct(f, frames[-1]) for f in frames[:-1])
    steps = sum(1 for a, b in zip(frames, frames[1:]) if changed_pct(a, b) > 0.02)
    return {"moved": pct >= MOVED_PCT and steps >= MOVED_FRAMES, "pct": round(pct, 1), "steps": steps}


def largest_empty_pct(image, cols: int = 72, rows: int = 45) -> float:
    """Largest rectangle with nothing drawn in it, as a percent of the image."""
    grey = image.convert("L").resize((cols * 8, rows * 8))
    flat = []
    for r in range(rows):
        row = []
        for c in range(cols):
            lo, hi = grey.crop((c * 8, r * 8, c * 8 + 8, r * 8 + 8)).getextrema()
            row.append(hi - lo <= 4)
        flat.append(row)
    best, heights = 0, [0] * cols
    for r in range(rows):
        heights = [h + 1 if flat[r][c] else 0 for c, h in enumerate(heights)]
        for c in range(cols):
            low = heights[c]
            for w in range(c, cols):
                low = min(low, heights[w])
                if not low:
                    break
                best = max(best, low * (w - c + 1))
    return round(100.0 * best / (cols * rows), 1)


class Camera:
    """Frames from Chrome's screencast, which sends one only when the page repaints."""

    def __init__(self, page):
        self.raw: list[str] = []
        self.cdp = page.context.new_cdp_session(page)
        self.cdp.on("Page.screencastFrame", self._on)
        self.cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 60, "maxWidth": 720, "maxHeight": 450})

    def _on(self, event) -> None:
        self.raw.append(event["data"])
        try:
            self.cdp.send("Page.screencastFrameAck", {"sessionId": event["sessionId"]})
        except Exception:  # the page closed while a frame was in flight
            pass

    def since(self, start: int) -> list:
        from PIL import Image

        raw = self.raw[start:]
        step = max(1, len(raw) // 16)
        picked = raw[::step] + raw[-1:]
        return [Image.open(io.BytesIO(base64.b64decode(r))).convert("L").resize((360, 225)) for r in picked]

    def stop(self) -> None:
        self.cdp.send("Page.stopScreencast")


def _motion(browser, url: str, reduced: bool) -> dict:
    ctx = browser.new_context(
        viewport={"width": DESKTOP[0], "height": DESKTOP[1]}, reduced_motion="reduce" if reduced else "no-preference"
    )
    page = ctx.new_page()
    cam = Camera(page)
    page.goto(url, wait_until="domcontentloaded", timeout=25000)
    start = len(cam.raw)
    page.wait_for_timeout(2500)
    load = movement(cam.since(start))
    # A still picture after load: anything that moves now never stops on its own.
    start = len(cam.raw)
    page.wait_for_timeout(900)
    loop = movement(cam.since(start))
    height = page.evaluate("document.documentElement.scrollHeight")
    stops = []
    for _ in range(min(MAX_STOPS, max(0, height - DESKTOP[1]) // SCROLL_STEP)):
        page.evaluate(f"scrollBy({{top:{SCROLL_STEP},behavior:'instant'}})")
        page.wait_for_timeout(60)
        start = len(cam.raw)
        page.wait_for_timeout(900)
        stops.append(movement(cam.since(start)))
    cam.stop()
    ctx.close()
    return {"load": load, "loop": loop, "stops": stops, "stops_moved": sum(s["moved"] for s in stops)}


def _reactions(page, count: int) -> dict:
    tested = hover = press = 0
    still = []
    for i in range(min(count, MAX_BUTTONS)):
        el = page.locator(f'[data-premium-i="{i}"]')
        try:
            page.mouse.move(1, 1)
            el.scroll_into_view_if_needed(timeout=4000)
            page.wait_for_timeout(250)
            before = page.evaluate("i => premiumLook(i)", i)
            el.hover(timeout=4000)
            page.wait_for_timeout(320)
            over = page.evaluate("i => premiumLook(i)", i)
            page.mouse.down()
            page.wait_for_timeout(160)
            down = page.evaluate("i => premiumLook(i)", i)
            page.mouse.move(1, 1)  # leave before releasing, so nothing is clicked
            page.mouse.up()
        except Exception:  # covered or moved away: not a button a person can reach right now
            continue
        tested += 1
        hover += before != over
        press += over != down
        if before == over:
            still.append((el.inner_text() or el.get_attribute("aria-label") or "?").strip()[:40])
    return {"tested": tested, "hover": hover, "press": press, "no_hover": still}


def measure(browser, url: str) -> dict:
    from PIL import Image

    motion = _motion(browser, url, reduced=False)
    if not (motion["load"]["moved"] or motion["loop"]["moved"]) or not motion["stops_moved"]:
        again = _motion(browser, url, reduced=False)  # a busy computer drops frames: look twice before saying "still"
        motion = max(motion, again, key=lambda m: (m["load"]["moved"] + m["loop"]["moved"], m["stops_moved"]))
    reduced = _motion(browser, url, reduced=True)

    out = {"motion": motion, "reduced": reduced}
    for label, (w, h) in (("desktop", DESKTOP), ("phone", PHONE)):
        ctx = browser.new_context(viewport={"width": w, "height": h})
        ctx.add_init_script(PROBE_JS)
        page = ctx.new_page()
        page.goto(url, wait_until="load", timeout=25000)
        page.wait_for_timeout(1500)
        out[label] = page.evaluate("premiumProbe()")
        if label == "desktop":
            shot = Image.open(io.BytesIO(page.screenshot()))
            out["empty_pct"] = largest_empty_pct(shot)
            out["reactions"] = _reactions(page, out[label]["buttons"])
        ctx.close()
    return out


def judge(m: dict, mode: str) -> tuple[list[str], list[str]]:
    """Errors and warnings for a mode. Pure: takes the measured values only."""
    errors, warns = [], []
    desk, phone, motion, react = m["desktop"], m["phone"], m["motion"], m["reactions"]
    shows = mode in {"persuade", "experience"}

    if shows and not (motion["load"]["moved"] or motion["loop"]["moved"]):
        errors.append("the first screen stands still: nothing moves on load. Give it its one big moment, playing by itself")
    if shows and len(motion["stops"]) >= 2 and not motion["stops_moved"]:
        errors.append(f"nothing moves on scroll: 0 of {len(motion['stops'])} stops")
    if m["reduced"]["loop"]["moved"] or m["reduced"]["stops_moved"]:
        errors.append("still moves when the person asked for reduced motion")
    expected = min(desk["buttons"], MAX_BUTTONS)
    if expected and not react["tested"]:
        errors.append(f"none of the {desk['buttons']} buttons could be reached to test: the page is too slow, or something covers them")
    elif react["tested"] < expected:
        warns.append(f"only {react['tested']} of {expected} buttons could be reached to test")
    if react["tested"] and react["hover"] / react["tested"] < 0.8:
        errors.append(f"{react['tested'] - react['hover']} of {react['tested']} buttons do not react to the pointer: " + ", ".join(react["no_hover"][:5]))
    if react["tested"] and react["press"] / react["tested"] < 0.5:
        warns.append(f"{react['tested'] - react['press']} of {react['tested']} buttons do not react to a press")

    for label, d in (("1440", desk), ("390", phone)):
        hard = [c for c in d["cut_text"] if not c["full_text_available"]]
        if hard:
            errors.append(f"text cut off at {label}px: " + "; ".join(f"{c['at']} \"{c['text']}\"" for c in hard[:4]))
        soft = [c for c in d["cut_text"] if c["full_text_available"]]
        if soft:
            warns.append(f"text shortened at {label}px, full text only in a tooltip: " + "; ".join(c["text"] for c in soft[:4]))
        if d["sideways_overflow_px"] > 1:
            errors.append(f"page is {d['sideways_overflow_px']}px wider than the screen at {label}px")

    if mode == "persuade":
        if desk["first_screen_words"] > FIRST_SCREEN_WORDS:
            errors.append(f"{desk['first_screen_words']} words to read on the first screen (at most {FIRST_SCREEN_WORDS})")
        if desk["longest"]["words"] > BLOCK_WORDS:
            errors.append(f"a text block has {desk['longest']['words']} words (at most {BLOCK_WORDS}): \"{desk['longest']['text']}\"")
        if desk["total_words"] > PAGE_WORDS:
            warns.append(f"{desk['total_words']} words on the page (aim for {PAGE_WORDS} or fewer)")
        for label, d in (("1440", desk), ("390", phone)):
            if not d["button_in_first_screen"]:
                errors.append(f"no button on the first screen at {label}px")
    if mode == "operate" and m["empty_pct"] >= EMPTY_PCT:
        warns.append(f"one empty area covers {m['empty_pct']}% of the screen: use it or resize the layout")
    return errors, warns


SITE_AUDIT = Path(__file__).resolve().parents[2] / "heyeddi-site-visibility" / "scripts" / "site_audit.py"


def seo(html: str, mode: str, rendered_words: int) -> tuple[list[str], list[str]]:
    """Can search engines and AI answers read this page? Errors when it sells, warnings on other public pages."""
    if mode == "operate":
        return [], []
    if not SITE_AUDIT.is_file():
        return [], ["SEO not checked: heyeddi-site-visibility is not installed next to this skill"]
    spec = importlib.util.spec_from_file_location("heyeddi_site_audit", SITE_AUDIT)
    site = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = site
    spec.loader.exec_module(site)
    report = site.Report()
    site.audit_page(html, "page", report, rendered_words)
    say = lambda s: [f"SEO {f.id}: {f.message} {f.fix}".strip() for f in report.findings if f.severity == s]  # noqa: E731
    errors, warns = say("error"), say("warn")
    return (errors, warns) if mode == "persuade" else ([], errors + warns)


def _page_html(browser, url: str) -> str:
    """The page after scripts ran, for a dev server that sends an empty shell."""
    page = browser.new_page()
    page.goto(url, wait_until="load", timeout=25000)
    page.wait_for_timeout(800)
    html = page.content()
    page.close()
    return html


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--route", default="/")
    parser.add_argument("--mode", required=True, choices=["persuade", "operate", "read", "experience"])
    parser.add_argument("--project-root", default=None)
    parser.add_argument("--fixture", default=None, help="Local HTML file, such as .heyeddi/designs/<feature>/hifi.html")
    parser.add_argument("--check", action="store_true", help="Exit 1 on an error")
    args = parser.parse_args()
    root = resolve_project_root(args.project_root)

    try:
        import PIL  # noqa: F401
        from playwright.sync_api import sync_playwright
    except ImportError:
        fail("Playwright or Pillow is not installed, so the page was not checked. Run: pip install playwright pillow && playwright install chromium")

    if args.fixture:
        fixture = Path(args.fixture).resolve()
        if not fixture.is_file():
            fail(f"fixture not found: {fixture}")
        url, slug = fixture.as_uri(), fixture.stem
    else:
        base = os.environ.get("DEV_SERVER_URL", os.environ.get("FLUTTER_WEB_URL", "http://localhost:5173"))
        url, slug = base.rstrip("/") + args.route, args.route.strip("/").replace("/", "_") or "home"

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(headless=True)
        except Exception:
            try:
                browser = p.chromium.launch(headless=True, channel="chrome")
            except Exception as exc:
                fail(f"no browser to check the page with: {exc}")
        try:
            measured = measure(browser, url)
            html = fixture.read_text(encoding="utf-8", errors="replace") if args.fixture else _page_html(browser, url)
        except Exception as exc:
            browser.close()
            fail(f"finish check failed for {url}: {exc}")
        browser.close()

    errors, warns = judge(measured, args.mode)
    seo_errors, seo_warns = seo(html, args.mode, measured["desktop"]["total_words"])
    errors, warns = errors + seo_errors, warns + seo_warns
    payload = {
        "status": "fail" if errors else "ok", "mode": args.mode, "url": url, "errors": errors, "warnings": warns,
        "measured": measured,
        "not_measured": "Whether the movement and the words are good, and whether the big moment is easy to find. Look at the page. "
        "On a --route, whether the text is in the HTML before scripts run: check the build with site_audit.py --dir.",
    }
    out_dir = visual_audit_dir(root)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{slug}-premium-{date.today().isoformat()}.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    emit(payload)
    if args.check and errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
