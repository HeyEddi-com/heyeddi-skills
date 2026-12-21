"""Shoot the HeyEddi CI social and web images from one template. Run with plain python3.

Every line of copy is a claim the CI skills support (see ../BRAND.md, "Claims we can make").
"""
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent
IM = Path.home() / ".claude/skills/heyeddi-images/scripts/images.py"
INK, PAPER, RED, DARK, RED_DARK = "#111111", "#f6f1e9", "#b75b5c", "#161312", "#d98283"
MUTED_LIGHT, MUTED_DARK = "#5d554d", "#b4aaa0"  # 6.9:1 on paper, 8.5:1 on the dark ground


def inner(svg_file: str) -> str:
    return re.search(r"<svg[^>]*>(.*)</svg>", (KIT / "logo" / svg_file).read_text(), re.S).group(1)


# name, w, h, dark, headline, sub, foot
ASSETS = [
    ("og-card", 1200, 630, False, "A reviewer for every change your team makes.", "Reads each change, explains failed builds, and keeps builds running.", "ci.heyeddi.com"),
    ("github-social", 1280, 640, True, "A reviewer for every change your team makes.", "Reads each change, explains failed builds, and keeps builds running.", "ci.heyeddi.com"),
    ("linkedin-banner", 1584, 396, True, "A reviewer for every change your team makes.", "Code review · failed builds explained · builds that keep running", "ci.heyeddi.com"),
    ("x-header", 1500, 500, False, "A reviewer for every change your team makes.", "Code review · failed builds explained · builds that keep running", "ci.heyeddi.com"),
    ("post-1-review", 1080, 1080, False, "Every change gets a reviewer.", "It reads the change and comments on the exact lines that need a look.", "ci.heyeddi.com"),
    ("post-2-broken-build", 1080, 1080, True, "When a build breaks, you hear why.", "It reads the result, explains it, and fixes what it can.", "ci.heyeddi.com"),
    ("post-3-minutes", 1080, 1080, False, "No GitHub minutes left? Builds keep going.", "Extra build capacity takes over, for Linux builds on private repositories.", "ci.heyeddi.com"),
    ("post-4-merge", 1080, 1080, True, "It never merges to production for you.", "You say yes first.", "ci.heyeddi.com"),
    ("story", 1080, 1920, True, "A reviewer for every change your team makes.", "Reads each change, explains failed builds, and keeps builds running.", "ci.heyeddi.com"),
]


def page(w: int, h: int, dark: bool, head: str, sub: str, foot: str) -> str:
    ground, ink, red = (DARK, PAPER, RED_DARK) if dark else (PAPER, INK, RED)
    muted = MUTED_DARK if dark else MUTED_LIGHT
    suffix = "-dark" if dark else ""
    mark = inner(f"review-mark{suffix}.svg")
    word = inner(f"review-wordmark{suffix}.svg")
    tall = h > w * 0.9
    square = tall and h < w * 1.3
    # the whole mark stays visible (the handle must not be cropped); text keeps its own column
    if tall:
        pad = int(w * 0.09)
        ms = int(w * (0.56 if square else 0.84))
        mx, my = (int(w - ms - pad * 0.6), int(h - ms - pad * 0.6)) if square else (int((w - ms) / 2), int(h - ms - pad * 2.0))
        hs = int(w * (0.078 if square else 0.105))
        hy = int(h * (0.06 if square else 0.12)) + int(w * 0.09)
        ss = int(w * (0.034 if square else 0.036))
        textw = int(w * (0.84 if square else 0.80))
    else:
        pad = int(min(w, h) * 0.10)
        ms = int(h * 0.82)
        mx, my = int(w - ms - pad * 0.9), int((h - ms) / 2)
        hs = int(h * (0.118 if w / h > 2.5 else 0.110) * (1.0 if len(head) < 40 else 0.86))
        hy = int(h * 0.26) if w / h < 2.5 else int(h * 0.22)
        ss = max(28, int(h * 0.046))
        textw = int(w * 0.46)
    wvb = int(re.search(r'viewBox="0 0 (\d+) ', (KIT / "logo" / "review-wordmark.svg").read_text()).group(1))
    wm_h = max(40, int(min(w, h) * (0.05 if tall else 0.075)))
    wm_w = int(wm_h * wvb / 160)
    ws = 160  # wordmark viewbox height
    fpos = f'right:{pad}px;top:{pad + max(0, (wm_h - max(28, ss)) // 2)}px' if tall else f'left:{pad}px;bottom:{pad}px'
    return f"""<!doctype html><html><head><meta charset="UTF-8"/>
<style>
@font-face{{font-family:Inter;font-weight:700;src:url(assets/inter-latin-700-normal.woff2)}}
@font-face{{font-family:Inter;font-weight:900;src:url(assets/inter-latin-900-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:{w}px;height:{h}px;overflow:hidden;background:{ground}}}
#root{{position:relative;width:{w}px;height:{h}px;overflow:hidden;background:{ground};font-family:Inter,sans-serif;color:{ink}}}
#mark{{position:absolute;left:{mx}px;top:{my}px;width:{ms}px;height:{ms}px}}
#wm{{position:absolute;left:{pad}px;top:{pad}px;height:{wm_h}px;width:{wm_w}px}}
#h{{position:absolute;left:{pad}px;top:{hy + wm_h}px;width:{textw}px;font-weight:900;font-size:{hs}px;line-height:1.04;letter-spacing:-0.02em}}
#s{{position:absolute;left:{pad}px;width:{textw}px;font-weight:700;font-size:{ss}px;line-height:1.3;color:{muted}}}
#f{{position:absolute;{fpos};font-weight:700;font-size:{max(28, ss)}px;color:{red}}}
</style></head><body>
<div id="root" data-composition-id="main" data-no-timeline data-start="0" data-duration="1" data-width="{w}" data-height="{h}">
<svg id="mark" viewBox="0 0 400 400">{mark}</svg>
<svg id="wm" viewBox="0 0 {int(wm_w / wm_h * ws)} {ws}" preserveAspectRatio="xMinYMid meet">{word}</svg>
<div id="h">{head}</div>
<div id="s">{sub}</div>
<div id="f">{foot}</div>
<script>
const h=document.getElementById('h'), s=document.getElementById('s');
s.style.top=(h.offsetTop+h.offsetHeight+{int(ss * 0.7)})+'px';
if ({'true' if tall else 'false'}) {{
  const m=document.getElementById('mark'), padB={int(pad * (0.6 if square else 1.4))};
  const free={h}-(s.offsetTop+s.offsetHeight+{int(ss * 0.9)})-padB;
  const size=Math.max(220, Math.min({ms}, free));
  m.style.width=m.style.height=size+'px';
  m.style.left=({'true' if square else 'false'} ? {w}-size-{int(pad * 0.6)} : ({w}-size)/2)+'px';
  m.style.top=({h}-size-padB)+'px';
}}
</script>
</div></body></html>"""


def main() -> None:
    out = KIT / "social"
    out.mkdir(exist_ok=True)
    for name, w, h, dark, head, sub, foot in ASSETS:
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td) / name
            (proj / "assets").mkdir(parents=True)
            for f in ("inter-latin-700-normal.woff2", "inter-latin-900-normal.woff2"):
                shutil.copy(KIT / "fonts" / f, proj / "assets" / f)
            (proj / "index.html").write_text(page(w, h, dark, head, sub, foot))
            subprocess.run(["python3", str(IM), "shot", str(proj), "-o", str(out / f"{name}.png"), "--size", f"{w}x{h}"], check=True)
        print("shot", name)


if __name__ == "__main__":
    main()
