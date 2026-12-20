"""Build the HeyEddi Code Review logo files. Run with the heyeddi-video venv python (needs fonttools, brotli).

Mark: a lowercase e that is also a magnifying lens (src/mark_lens.py). The red bar is the line under review. Wordmark: Inter 900 turned into outlines.
"""
import io
import sys
import subprocess
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

from mark_lens import mark_body

KIT = Path(__file__).resolve().parent.parent
LOGO = KIT / "logo"
INK, PAPER, RED = "#111111", "#f6f1e9", "#b75b5c"
DARK_GROUND = "#161312"
RED_ON_DARK = "#d98283"  # lifted so the red passes 4.5:1 on the dark ground


def text_path(text: str, font: TTFont, size: float, x: float, baseline: float, tracking: float = 0.0) -> tuple[str, float]:
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    upm = font["head"].unitsPerEm
    scale = size / upm
    d, cursor = [], x
    for ch in text:
        name = cmap[ord(ch)]
        pen = SVGPathPen(gs)
        tp = TransformPen(pen, (scale, 0, 0, -scale, cursor, baseline))
        gs[name].draw(tp)
        d.append(pen.getCommands())
        cursor += gs[name].width * scale + tracking * size
    return " ".join(d), cursor


def load_font() -> TTFont:
    raw = (KIT / "fonts" / "inter-latin-900-normal.woff2").read_bytes()
    return TTFont(io.BytesIO(raw))


def svg(w: int, h: int, body: str, bg: str | None = None) -> str:
    back = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ""
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{back}{body}</svg>\n'


def main() -> None:
    font = load_font()
    variants = {"": (INK, RED, None), "-dark": (PAPER, RED_ON_DARK, DARK_GROUND)}
    for suffix, (ink, red, ground) in variants.items():
        # mark alone, 400 x 400, no background so it works on any ground
        (LOGO / f"review-mark{suffix}.svg").write_text(svg(400, 400, mark_body(ink, red, True, "mk")))
        (LOGO / f"review-mark-simple{suffix}.svg").write_text(svg(400, 400, mark_body(ink, red, False, "ms")))
        # wordmark: "HeyEddi" in ink, "Code Review" in red
        size = 150
        hey, x = text_path("HeyEddi", font, size, 0, 120, -0.02)
        ci, end = text_path("Code Review", font, size, x + size * 0.22, 120, -0.02)
        word = f'<path d="{hey}" fill="{ink}"/><path d="{ci}" fill="{red}"/>'
        W = int(end) + 4
        (LOGO / f"review-wordmark{suffix}.svg").write_text(svg(W, 160, word))
        # horizontal lockup: mark scaled to 160 px tall, then the wordmark
        lock = f'<g transform="translate(-12,1) scale(0.42)">{mark_body(ink, red, False, "ml")}</g><g transform="translate(152,18)">{word}</g>'
        (LOGO / f"review-lockup{suffix}.svg").write_text(svg(152 + W, 200, lock))
        # app icon: rounded square with the mark, 1024
        icon_bg = ground or PAPER
        icon = f'<rect width="1024" height="1024" rx="224" fill="{icon_bg}"/><g transform="translate(112,112) scale(2.0)">{mark_body(ink, red, True, "mi")}</g>'
        (LOGO / f"review-icon{suffix}.svg").write_text(svg(1024, 1024, icon))
        small = f'<rect width="1024" height="1024" rx="224" fill="{icon_bg}"/><g transform="translate(112,112) scale(2.0)">{mark_body(ink, red, False, "mj")}</g>'
        (LOGO / f"review-icon-simple{suffix}.svg").write_text(svg(1024, 1024, small))

    # extra files from the updated craft-logo rules
    stack_word = lambda ink, red: (
        f'<path d="{text_path("HeyEddi", font, 120, 0, 110, -0.02)[0]}" fill="{ink}"/>'
        f'<path d="{text_path("Code Review", font, 120, 0, 240, -0.02)[0]}" fill="{red}"/>')
    for suffix, (ink, red, ground) in variants.items():
        # stacked: mark above, two lines below
        st = (f'<g transform="translate(220,0) scale(0.9)">{mark_body(ink, red, True, "ms2")}</g>'
              f'<g transform="translate(0,360)">{stack_word(ink, red)}</g>')
        (LOGO / f"review-stacked{suffix}.svg").write_text(svg(800, 620, st))
        # app icon: full square, opaque, mark inside the middle 80 percent (the system rounds corners)
        bg = ground or PAPER
        app = f'<rect width="1024" height="1024" fill="{bg}"/><g transform="translate(112,112) scale(2.0)">{mark_body(ink, red, True, "ma")}</g>'
        (LOGO / f"review-app-icon{suffix}.svg").write_text(svg(1024, 1024, app))
        # avatar: mark inside the middle 70 percent so a circle crop keeps it
        av = f'<rect width="800" height="800" fill="{bg}"/><g transform="translate(120,120) scale(1.4)">{mark_body(ink, red, True, "mv")}</g>'
        (LOGO / f"review-avatar{suffix}.svg").write_text(svg(800, 800, av))
    # one colour: black on white and white on black, no red
    (LOGO / "review-mark-black.svg").write_text(svg(400, 400, mark_body("#000000", "#000000", False, "mb").replace('stroke-width="92.0" fill="none" stroke-linecap="butt"', 'stroke-width="92.0" fill="none" stroke-linecap="butt" stroke-opacity="0.3"')))
    (LOGO / "review-mark-white.svg").write_text(svg(400, 400, mark_body("#ffffff", "#ffffff", False, "mw").replace('stroke-width="92.0" fill="none" stroke-linecap="butt"', 'stroke-width="92.0" fill="none" stroke-linecap="butt" stroke-opacity="0.3"'), "#000000"))

    # PNG exports
    for f in sorted(LOGO.glob("review-*.svg")):
        wide = "wordmark" in f.name or "lockup" in f.name
        sizes = (1600, 3200) if wide else (512, 1024)
        if "app-icon" in f.name: sizes = (1024,)
        if "avatar" in f.name: sizes = (800,)
        for w in sizes:
            out = LOGO / f"{f.stem}-{w}.png"
            subprocess.run(["rsvg-convert", "-w", str(w), str(f), "-o", str(out)], check=True)
    # favicons from the icon
    for n in (32, 180, 512):
        subprocess.run(["rsvg-convert", "-w", str(n), str(LOGO / "review-icon-simple.svg"), "-o", str(LOGO / f"favicon-{n}.png")], check=True)


if __name__ == "__main__":
    main()
