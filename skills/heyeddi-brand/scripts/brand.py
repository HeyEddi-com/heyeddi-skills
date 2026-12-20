#!/usr/bin/env python3
"""In-house designer helper: brand files, missing facts, on-brand checks, grid math.

Commands:
  init      create .heyeddi/brand/ from templates (never overwrites) and list what the repo already has
  gaps      list the brand facts that are missing or only assumed, as at most 3 questions to ask now
  check     find colours and fonts in files (html, svg, css) that are not in the brand palette or type list
  contrast  contrast ratio for every palette pair
  css       print the palette as CSS custom properties
  grid      margins, columns, golden and thirds lines, type scale and safe zone for a size or a channel
  channels  list the channel size presets
  log       append a design decision to .heyeddi/brand/decisions.md

The script reads and checks. It never changes a brand fact: colours, fonts and logos are set by a person.
Exit 0 normally. `check --check` exits 1 on an off-palette colour or font. Exit 2 on a missing file or bad input.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

PHI = (1 + 5 ** 0.5) / 2
BRAND_DIR = Path(".heyeddi") / "brand"
TEMPLATES = Path(__file__).resolve().parents[1] / "templates" / "brand"
GENERIC_FONTS = {
    "serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-sans-serif", "ui-serif",
    "ui-monospace", "inherit", "initial", "unset", "emoji", "math", "-apple-system", "blinkmacsystemfont",
}
# Typical sizes in pixels. Platforms change them: check the platform's page before you export.
# safe = pixels kept clear of the platform's own buttons and captions (top, bottom, left, right).
CHANNELS = {
    "instagram-post": {"w": 1080, "h": 1350, "note": "4:5 portrait feed post", "safe": None},
    "instagram-square": {"w": 1080, "h": 1080, "note": "1:1 feed post", "safe": None},
    "instagram-story": {"w": 1080, "h": 1920, "note": "9:16 story or reel", "safe": [250, 340, 60, 60]},
    "linkedin-post": {"w": 1200, "h": 1200, "note": "1:1 post image", "safe": None},
    "linkedin-link": {"w": 1200, "h": 627, "note": "1.91:1 link preview", "safe": None},
    "linkedin-banner": {"w": 1584, "h": 396, "note": "profile banner", "safe": [60, 60, 300, 60]},
    "x-post": {"w": 1600, "h": 900, "note": "16:9 post image", "safe": None},
    "x-header": {"w": 1500, "h": 500, "note": "profile header", "safe": [60, 60, 300, 60]},
    "facebook-link": {"w": 1200, "h": 630, "note": "link preview", "safe": None},
    "youtube-thumbnail": {"w": 1280, "h": 720, "note": "16:9 thumbnail, timestamp covers the bottom right", "safe": [40, 90, 40, 160]},
    "youtube-banner": {"w": 2560, "h": 1440, "note": "channel art, keep text inside the centre 1546x423", "safe": [508, 509, 507, 507]},
    "og-image": {"w": 1200, "h": 630, "note": "Open Graph link preview", "safe": [60, 60, 60, 60]},
    "avatar": {"w": 800, "h": 800, "note": "profile picture, shown as a circle: keep the mark inside the middle 70%", "safe": [120, 120, 120, 120]},
    "favicon": {"w": 512, "h": 512, "note": "site icon, must read at 16 px", "safe": [40, 40, 40, 40]},
    "app-icon": {"w": 1024, "h": 1024, "note": "app store icon, square, no text, corners are cut by the system", "safe": [100, 100, 100, 100]},
    "poster-a3": {"w": 3508, "h": 4961, "note": "A3 at 300 dpi, add 3 mm bleed (36 px) for print", "safe": [59, 59, 59, 59]},
    "poster-a2": {"w": 4961, "h": 7016, "note": "A2 at 300 dpi, add 3 mm bleed (36 px) for print", "safe": [59, 59, 59, 59]},
    "email-header": {"w": 1200, "h": 400, "note": "shown at 600 px wide: design at 2x", "safe": [30, 30, 30, 30]},
}

# What to ask when a fact is missing: id -> (file, question, recommended answer, why it matters)
QUESTIONS = {
    "name": ("brand.md", "What is the exact name, with its spelling and capital letters?", "Use the name in the README or package file and say so.", "A wrong spelling ends up in every logo."),
    "what": ("brand.md", "In one sentence, what do you sell and to whom?", "Take it from product.md or the README and mark it Assumed.", "Every design choice starts from the job the brand does."),
    "audience": ("brand.md", "Who is this for? One person you can picture.", "Take the ICP from .heyeddi/docs/gtm/icp.md when it exists, else mark Assumed.", "Taste differs by audience: type, colour and tone follow it."),
    "personality": ("brand.md", "Pick 3 words for how the brand feels, and 3 it is not.", "Offer 6 pairs such as calm or loud, playful or serious, and recommend one.", "Personality decides type, colour and shape."),
    "avoid": ("brand.md", "Name 2 or 3 brands whose look you like and 2 whose look you want to avoid.", "Show 3 small visual options and ask which feels closest.", "A reference beats a description."),
    "approver": ("brand.md", "Who says yes to a design, and may the designer decide small things alone?", "The person writing to me, who decides everything the designer proposes.", "A design with no approver waits forever."),
    "palette": ("visual.md", "Which colours does the brand use? Give hex codes, or say none yet.", "None yet: propose 3 palettes from the personality words and let a person pick.", "Colour is the fastest sign of the brand."),
    "type": ("visual.md", "Which fonts does the brand use for headings and for body text?", "None yet: propose 2 open-licence pairings (Google Fonts) and let a person pick.", "Type is half of how a brand sounds."),
    "logo": ("visual.md", "Is there a logo file? Give the path, or say none yet.", "None yet: design 3 directions as SVG after palette and type are set.", "A logo drawn before the brand is set gets redrawn."),
    "channels": ("channels.md", "Where will the pieces appear (Instagram, LinkedIn, posters, site, email)?", "Instagram, LinkedIn and the website.", "Each channel has its own size and safe zone."),
}
PLACEHOLDER = re.compile(r"^\s*(todo|missing|tbd|\?+|<.*>|\[.*\])?\s*$", re.I)


# ---------- reading the brand files ----------

def brand_path(root: Path, name: str) -> Path:
    return root / BRAND_DIR / name


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except OSError:
        return ""


def key_values(text: str) -> dict[str, str]:
    """`Key: value` lines, optionally bulleted or bold. Keys are lower case."""
    out: dict[str, str] = {}
    for line in text.splitlines():
        m = re.match(r"^\s*(?:[-*]\s+)?\**([A-Za-z][A-Za-z0-9 /&-]{1,40}?)\**\s*:\s*(.*)$", line)
        if m and m.group(1).lower() not in out:
            out[m.group(1).strip().lower()] = m.group(2).strip()
    return out


def table(text: str, heading: str) -> list[dict[str, str]]:
    """Rows of the first markdown table under `## heading`, keyed by lower-case column name."""
    lines = text.splitlines()
    rows: list[list[str]] = []
    for i, ln in enumerate(lines):
        if not re.match(rf"^#+\s*{re.escape(heading)}\s*$", ln, re.I):
            continue
        rows = []
        for nxt in lines[i + 1:]:
            if re.match(r"^#+\s", nxt):
                break
            if nxt.strip().startswith("|"):
                rows.append([c.strip() for c in nxt.strip().strip("|").split("|")])
        if len(rows) >= 2:
            break
    if len(rows) < 2:
        return []
    header = [c.lower() for c in rows[0]]
    body = [r for r in rows[1:] if not all(re.fullmatch(r":?-{2,}:?", c) for c in r)]
    return [dict(zip(header, r)) for r in body]


def is_missing(value: str | None) -> bool:
    return value is None or bool(PLACEHOLDER.match(value))


def is_assumed(value: str | None) -> bool:
    return bool(value) and value.strip().lower().startswith("assumed")


HEX = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b")


def norm_hex(raw: str) -> str | None:
    m = HEX.search(raw or "")
    if not m:
        return None
    h = m.group(0)[1:].lower()
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h[:6]


def palette(root: Path) -> list[dict[str, str]]:
    rows = table(read(brand_path(root, "visual.md")), "Palette")
    out = []
    for r in rows:
        hx = norm_hex(r.get("hex", ""))
        if hx:
            out.append({"role": r.get("role", ""), "name": r.get("name", ""), "hex": hx})
    return out


def fonts(root: Path) -> list[dict[str, str]]:
    rows = table(read(brand_path(root, "visual.md")), "Type")
    return [r for r in rows if not is_missing(r.get("family"))]


# ---------- colour maths ----------

def rgb(hx: str) -> tuple[int, int, int]:
    return int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)


def luminance(hx: str) -> float:
    def lin(c: int) -> float:
        s = c / 255
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb(hx))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(a: str, b: str) -> float:
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def distance(a: str, b: str) -> float:
    return sum((x - y) ** 2 for x, y in zip(rgb(a), rgb(b))) ** 0.5


# ---------- commands ----------

def find_sources(root: Path) -> list[str]:
    """Things the repo already holds that a designer reads before asking anything."""
    found: list[str] = []
    for rel in (".heyeddi/design.md", ".heyeddi/product.md", ".heyeddi/docs/gtm/icp.md", ".heyeddi/docs/gtm/positioning.md", "README.md"):
        if (root / rel).is_file():
            found.append(rel)
    skip = {"node_modules", ".git", ".venv", "dist", "build", ".heyeddi", "worktrees"}
    pattern = re.compile(r"(logo|favicon|brand|wordmark|icon)", re.I)
    count = 0
    for p in sorted(root.rglob("*")):
        if count >= 25:
            break
        if any(part in skip for part in p.relative_to(root).parts) or not p.is_file():
            continue
        if p.suffix.lower() in {".svg", ".png", ".ico", ".jpg", ".jpeg", ".webp"} and pattern.search(p.stem):
            found.append(str(p.relative_to(root)))
            count += 1
    return found


def cmd_init(args) -> int:
    root = Path(args.root).resolve()
    dest = root / BRAND_DIR
    made, kept = [], []
    (dest / "briefs").mkdir(parents=True, exist_ok=True)
    for src in sorted(TEMPLATES.glob("*.md")):
        target = dest / "briefs" / "README.md" if src.name == "briefs-README.md" else dest / src.name
        if target.exists():
            kept.append(src.name)
            continue
        target.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        made.append(src.name)
    print(json.dumps({"dir": str(BRAND_DIR), "created": made, "kept": kept, "already_in_repo": find_sources(root)}, indent=2))
    return 0


def collect_gaps(root: Path) -> dict:
    brand = key_values(read(brand_path(root, "brand.md")))
    gaps: list[dict] = []
    assumed: list[str] = []

    def need(fid: str, value: str | None) -> None:
        if is_missing(value):
            gaps.append({"id": fid})
        elif is_assumed(value):
            assumed.append(fid)

    need("name", brand.get("name"))
    need("what", brand.get("what we do"))
    need("audience", brand.get("audience"))
    need("personality", brand.get("personality"))
    need("avoid", brand.get("look to avoid"))
    need("approver", brand.get("approver"))
    pal = palette(root)
    roles = {r["role"].lower() for r in pal}
    if not {"background", "ink"} <= roles or not roles - {"background", "ink"}:
        gaps.append({"id": "palette"})
    ft = fonts(root)
    kinds = {r.get("role", "").lower() for r in ft}
    if not {"heading", "body"} <= kinds:
        gaps.append({"id": "type"})
    visual = key_values(read(brand_path(root, "visual.md")))
    logo = visual.get("logo files")
    if is_missing(logo):
        gaps.append({"id": "logo"})
    elif logo.lower().startswith("none"):
        pass  # a stated "none yet" is an answer: the designer makes it
    else:
        for part in re.split(r"[,;]", logo):
            p = part.strip().strip("`")
            if p and not (root / p).is_file():
                gaps.append({"id": "logo", "detail": f"file not found: {p}"})
                break
    rows = [r for r in table(read(brand_path(root, "channels.md")), "Channels") if not is_missing(r.get("size"))]
    if not rows:
        gaps.append({"id": "channels"})
    for g in gaps:
        f, q, rec, why = QUESTIONS[g["id"]]
        g.update({"file": f, "question": q, "recommended": rec, "why": why})
    return {
        "status": brand.get("status", "draft").strip().lower() or "draft",
        "freedom": (brand.get("design freedom") or "propose").split()[0].lower().strip(".,"),
        "missing": len(gaps),
        "ask_now": gaps[:3],
        "ask_later": gaps[3:],
        "assumed_not_confirmed": assumed,
        "sources_to_read_first": find_sources(root),
    }


def cmd_gaps(args) -> int:
    root = Path(args.root).resolve()
    if not (root / BRAND_DIR).is_dir():
        print("no .heyeddi/brand/ yet: run `brand.py init` first", file=sys.stderr)
        return 2
    data = collect_gaps(root)
    if args.json:
        print(json.dumps(data, indent=2))
        return 0
    print(f"brand status: {data['status']} · design freedom: {data['freedom']} · missing facts: {data['missing']}")
    for i, g in enumerate(data["ask_now"], 1):
        print(f"{i}. [{g['file']}] {g['question']}\n   Recommended: {g['recommended']}\n   Why: {g['why']}" + (f"\n   Detail: {g['detail']}" if g.get("detail") else ""))
    if data["ask_later"]:
        print("Later: " + ", ".join(g["id"] for g in data["ask_later"]))
    if data["assumed_not_confirmed"]:
        print("Assumed, not yet confirmed by a person: " + ", ".join(data["assumed_not_confirmed"]))
    return 0


def colours_in(text: str) -> dict[str, int]:
    found: dict[str, int] = {}
    for m in HEX.finditer(text):
        hx = norm_hex(m.group(0))
        if hx:
            found[hx] = found.get(hx, 0) + 1
    for m in re.finditer(r"rgba?\(\s*(\d{1,3})\s*[, ]\s*(\d{1,3})\s*[, ]\s*(\d{1,3})", text):
        r, g, b = (min(255, int(x)) for x in m.groups())
        hx = f"#{r:02x}{g:02x}{b:02x}"
        found[hx] = found.get(hx, 0) + 1
    return found


def families_in(text: str) -> set[str]:
    out: set[str] = set()
    for m in re.finditer(r"font-family\s*[:=]\s*(?:\"([^\"]*)\"|'([^']*)'|([^;}\"'>]*(?:'[^']*'[^;}\"'>]*)*))", text, re.I):
        raw = next(g for g in m.groups() if g is not None)
        for part in raw.split(","):
            name = part.strip().strip("'\"").strip()
            if name and "var(" not in name and name.lower() not in GENERIC_FONTS:
                out.add(name)
    return out


def check_file(path: Path, allowed: list[str], allowed_fonts: set[str], near: float) -> dict:
    text = read(path)
    off, close = [], []
    for hx, n in sorted(colours_in(text).items()):
        if hx in allowed:
            continue
        nearest = min(allowed, key=lambda a: distance(hx, a)) if allowed else None
        if nearest and distance(hx, nearest) <= near:
            close.append({"colour": hx, "uses": n, "nearest": nearest})
        else:
            off.append({"colour": hx, "uses": n, "nearest": nearest})
    bad_fonts = sorted(f for f in families_in(text) if allowed_fonts and f.lower() not in allowed_fonts)
    return {"file": str(path), "off_palette": off, "near_palette": close, "off_type": bad_fonts}


def cmd_check(args) -> int:
    root = Path(args.root).resolve()
    pal = [p["hex"] for p in palette(root)]
    if not pal:
        print("no palette in .heyeddi/brand/visual.md: nothing to check against (run `brand.py gaps`)", file=sys.stderr)
        return 2
    allowed_fonts = set()
    for r in fonts(root):
        for fam in re.split(r"[,/]", r.get("family", "")):
            if fam.strip():
                allowed_fonts.add(fam.strip().strip("`").lower())
    results, failed = [], False
    for f in args.files:
        p = Path(f)
        if not p.is_file():
            print(f"file not found: {f}", file=sys.stderr)
            return 2
        res = check_file(p, pal, allowed_fonts, args.near)
        results.append(res)
        failed = failed or bool(res["off_palette"] or res["off_type"])
    print(json.dumps({"palette": pal, "type": sorted(allowed_fonts), "results": results, "ok": not failed}, indent=2))
    return 1 if (failed and args.check) else 0


def cmd_contrast(args) -> int:
    pal = palette(Path(args.root).resolve())
    if len(pal) < 2:
        print("need at least 2 palette colours in visual.md", file=sys.stderr)
        return 2
    rows = []
    for i, a in enumerate(pal):
        for b in pal[i + 1:]:
            r = contrast_ratio(a["hex"], b["hex"])
            rows.append({"a": f"{a['role'] or a['name']} {a['hex']}", "b": f"{b['role'] or b['name']} {b['hex']}", "ratio": round(r, 2),
                         "body_text_AA": r >= 4.5, "large_text_and_ui_AA": r >= 3.0, "AAA": r >= 7.0})
    print(json.dumps(rows, indent=2))
    return 0


def cmd_css(args) -> int:
    pal = palette(Path(args.root).resolve())
    if not pal:
        print("no palette in visual.md", file=sys.stderr)
        return 2
    print(":root {")
    for p in pal:
        slug = re.sub(r"[^a-z0-9]+", "-", (p["role"] or p["name"]).lower()).strip("-") or "colour"
        print(f"  --brand-{slug}: {p['hex']};")
    print("}")
    return 0


def cmd_channels(_args) -> int:
    print(json.dumps(CHANNELS, indent=2))
    return 0


def closest_ratio(w: int, h: int) -> str:
    named = {"1:1": 1.0, "4:5": 0.8, "3:4": 0.75, "2:3": 2 / 3, "9:16": 9 / 16, "16:9": 16 / 9, "1.91:1": 1.91, "A-series 1:1.414": 1 / 2 ** 0.5, "golden 1:1.618": 1 / PHI}
    r = w / h
    return min(named, key=lambda k: abs(named[k] - r))


def grid(w: int, h: int, cols: int, margin_pct: float, safe=None) -> dict:
    short = min(w, h)
    m = round(short * margin_pct / 100)
    gutter = round(m / 2)
    content_w = w - 2 * m
    col_w = (content_w - gutter * (cols - 1)) / cols
    xs = [round(m + i * (col_w + gutter)) for i in range(cols)]
    s0 = short * 0.038
    scale = {f"s{i}": round(s0 * f, 1) for i, f in enumerate((1, PHI, PHI ** 2, PHI ** 3, PHI ** 4, PHI ** 5))}
    vx = [round(w / 3), round(2 * w / 3), round(w * (1 - 1 / PHI)), round(w / PHI)]
    hy = [round(h / 3), round(2 * h / 3), round(h * (1 - 1 / PHI)), round(h / PHI)]
    thirds = [(round(w * a), round(h * b)) for a in (1 / 3, 2 / 3) for b in (1 / 3, 2 / 3)]
    golden = [(round(w * a), round(h * b)) for a in (1 - 1 / PHI, 1 / PHI) for b in (1 - 1 / PHI, 1 / PHI)]
    out = {
        "size": [w, h], "ratio": closest_ratio(w, h),
        "margin_px": m, "content_box": [m, m, w - m, h - m],
        "columns": {"count": cols, "width_px": round(col_w, 1), "gutter_px": gutter, "x_starts": xs},
        "vertical_lines": {"thirds": vx[:2], "golden": sorted(vx[2:])},
        "horizontal_lines": {"thirds": hy[:2], "golden": sorted(hy[2:])},
        "focal_points": {"thirds": thirds, "golden": golden},
        "type_scale_px": scale,
        "baseline_px": round(s0 * 1.4 / 2) * 2,
        "headline_to_subtitle": "2.618 (phi squared)",
        "min_text_px": round(short * 0.022),
    }
    if safe:
        top, bottom, left, right = safe
        out["safe_zone"] = {"top": top, "bottom": bottom, "left": left, "right": right, "box": [left, top, w - right, h - bottom]}
    return out


def cmd_grid(args) -> int:
    safe = None
    if args.channel:
        c = CHANNELS.get(args.channel)
        if not c:
            print(f"unknown channel: {args.channel}. Known: {', '.join(CHANNELS)}", file=sys.stderr)
            return 2
        w, h, safe = c["w"], c["h"], c["safe"]
    elif args.size:
        m = re.fullmatch(r"(\d{2,5})x(\d{2,5})", args.size.lower())
        if not m:
            print("--size must look like 1080x1350", file=sys.stderr)
            return 2
        w, h = int(m.group(1)), int(m.group(2))
    else:
        print("give --channel or --size", file=sys.stderr)
        return 2
    print(json.dumps(grid(w, h, args.cols, args.margin, safe), indent=2))
    return 0


def cmd_log(args) -> int:
    root = Path(args.root).resolve()
    path = brand_path(root, "decisions.md")
    if not path.parent.is_dir():
        print("no .heyeddi/brand/ yet: run `brand.py init` first", file=sys.stderr)
        return 2
    head = "# Design decisions\n\nOne entry per decision, newest at the bottom. Why it was chosen, what was left out.\n\n"
    body = read(path) or head
    entry = (f"## {args.date or date.today().isoformat()} {args.what}\n\n"
             f"- Why: {args.why}\n- Left out: {args.left_out or 'none recorded'}\n"
             f"- Decided by: {args.by}\n- Assumed: {'yes, until a person confirms' if args.assumed else 'no'}\n\n")
    path.write_text(body.rstrip() + "\n\n" + entry, encoding="utf-8")
    print(f"logged: {args.what}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=".", help="project root (default .)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    g = sub.add_parser("gaps")
    g.add_argument("--json", action="store_true")
    c = sub.add_parser("check")
    c.add_argument("files", nargs="+")
    c.add_argument("--near", type=float, default=12.0, help="RGB distance counted as a near miss (default 12 of 441)")
    c.add_argument("--check", action="store_true", help="exit 1 on an off-palette colour or font")
    sub.add_parser("contrast")
    sub.add_parser("css")
    sub.add_parser("channels")
    gr = sub.add_parser("grid")
    gr.add_argument("--channel")
    gr.add_argument("--size", help="WIDTHxHEIGHT in pixels")
    gr.add_argument("--cols", type=int, default=6)
    gr.add_argument("--margin", type=float, default=9.0, help="outer margin as percent of the short side (default 9)")
    lg = sub.add_parser("log")
    lg.add_argument("--what", required=True)
    lg.add_argument("--why", required=True)
    lg.add_argument("--left-out")
    lg.add_argument("--by", default="designer", choices=["designer", "user"])
    lg.add_argument("--assumed", action="store_true")
    lg.add_argument("--date")
    args = ap.parse_args(argv)
    return {"init": cmd_init, "gaps": cmd_gaps, "check": cmd_check, "contrast": cmd_contrast, "css": cmd_css,
            "channels": cmd_channels, "grid": cmd_grid, "log": cmd_log}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
