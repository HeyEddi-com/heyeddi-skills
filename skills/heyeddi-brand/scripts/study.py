#!/usr/bin/env python3
"""Study a design, document its structure, check a new piece against it: analyse, document, replicate.

Commands:
  measure  <image>                      composition and colour facts from the pixels (JSON)
  document <image> --name N             write .heyeddi/brand/references/N.md: the measured facts and the questions a designer answers
  compare  <reference.md|image> <mine>  how far a new piece is from the structure of a reference

The facts are counts and proportions: empty space, palette and its shares, where the visual weight sits against the
thirds and golden points, how many rows share one left edge, mirror symmetry, detail. They do not say whether a design
is good, and they do not say why it works: that is the designer's note in the document. A reference document keeps the
numbers and the notes, not the picture, so a copyrighted work never has to be stored. What gets replicated is structure
(grid, proportions, palette ratios, hierarchy), never the artwork or a living artist's hand.

Needs Pillow and numpy. Exit 0 normally; `compare --check` exits 1 when a measure is outside its tolerance; exit 2 on bad input.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

POINTS = {"thirds": [(1 / 3, 1 / 3), (2 / 3, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 2 / 3)],
          "golden": [(0.382, 0.382), (0.618, 0.382), (0.382, 0.618), (0.618, 0.618)]}
# How far a replica may drift from its reference before `compare` flags it.
TOLERANCE = {"negative_space": 0.15, "colours": 2, "centroid_x": 0.12, "centroid_y": 0.12, "left_alignment": 0.25,
             "mirror_similarity": 0.15, "detail": 0.04, "contrast": 0.35, "top_share": 0.15}


def need_libs():
    try:
        import numpy
        from PIL import Image
    except ImportError:
        raise SystemExit("study needs pillow and numpy: uv pip install pillow numpy")
    return Image, numpy


def lum(rgb) -> float:
    def lin(c):
        s = c / 255
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b) -> float:
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def hexed(rgb) -> str:
    return "#%02x%02x%02x" % tuple(int(v) for v in rgb)


def measure(path: Path) -> dict:
    Image, np = need_libs()
    if not path.exists():
        raise SystemExit(f"{path} does not exist")
    image = Image.open(path)
    if image.mode in ("P", "LA", "RGBA", "PA") and ("transparency" in image.info or "A" in image.mode):
        image = image.convert("RGBA")
        flat = Image.new("RGBA", image.size, (255, 255, 255, 255))
        flat.alpha_composite(image)
        image = flat
    image = image.convert("RGB")
    width, height = image.size
    scale = 420 / max(width, height)
    small = image.resize((max(8, round(width * scale)), max(8, round(height * scale))), Image.LANCZOS) if scale < 1 else image
    arr = np.asarray(small).astype(int)
    h, w, _ = arr.shape
    keys, counts = np.unique(arr.reshape(-1, 3) >> 4, axis=0, return_counts=True)
    bg = (keys[counts.argmax()] << 4) + 8  # the most common colour: the field a design sits on, not a scan border
    dist = np.abs(arr - bg).sum(axis=2)
    fg = dist > 60
    edge = max(1, round(min(h, w) * 0.02))  # a scan or screenshot border is not part of the design
    fg[:edge], fg[-edge:], fg[:, :edge], fg[:, -edge:] = False, False, False, False
    weight = np.clip(dist / 765.0, 0, 1)
    negative = float(1 - fg.mean())
    # palette: quantise, then keep colours that are far apart and cover at least 0.4% of the picture (an accent is small by design)
    q = arr >> 4
    codes, cnt = np.unique(q.reshape(-1, 3), axis=0, return_counts=True)
    palette = []
    for idx in cnt.argsort()[::-1]:
        colour = (codes[idx] << 4) + 8
        share = cnt[idx] / (h * w)
        if share < 0.004:
            break
        if all(np.abs(colour - np.array(p["rgb"])).sum() > 90 for p in palette):
            palette.append({"hex": hexed(colour), "rgb": [int(v) for v in colour], "share": round(float(share), 3)})
        if len(palette) == 8:
            break
    for p in palette:  # fold the shares of the near colours that were skipped into the kept one
        near = np.abs(q.reshape(-1, 3) * 16 + 8 - np.array(p["rgb"])).sum(axis=1) <= 90
        p["share"] = round(float(near.sum() / (h * w)), 3)
    total = weight.sum() or 1.0
    ys, xs = np.mgrid[0:h, 0:w]
    cx, cy = float((weight * xs).sum() / total / w), float((weight * ys).sum() / total / h)
    nearest = min(((px - cx) ** 2 + (py - cy) ** 2) ** 0.5 for pts in POINTS.values() for px, py in pts)
    third = lambda axis, n: [round(float(weight.take(range(i * axis // 3, (i + 1) * axis // 3), axis=n).sum() / total), 2) for i in range(3)]  # noqa: E731
    rows = np.where(fg.any(axis=1))[0]
    lefts = np.array([fg[r].argmax() for r in rows]) if len(rows) else np.array([0])
    bins = np.bincount((lefts / max(1, w) * 50).astype(int), minlength=51)
    alignment = float((bins[:-1] + bins[1:]).max() / max(1, len(lefts)))
    gray = arr.mean(axis=2)
    mirror = 1 - float(np.abs(gray - gray[:, ::-1]).mean() / 255)
    gx, gy = np.abs(np.diff(gray, axis=1)), np.abs(np.diff(gray, axis=0))
    detail = float(((gx[:-1] > 28) | (gy[:, :-1] > 28)).mean())
    ordered = sorted(palette, key=lambda p: lum(p["rgb"]))
    contrast = ratio(ordered[0]["rgb"], ordered[-1]["rgb"]) if len(ordered) > 1 else 1.0
    ys_fg, xs_fg = np.where(fg)
    box = [round(float(xs_fg.min() / w), 2), round(float(ys_fg.min() / h), 2), round(float((xs_fg.max() + 1) / w), 2), round(float((ys_fg.max() + 1) / h), 2)] if len(xs_fg) else [0, 0, 0, 0]
    return {"size": [width, height], "aspect": round(width / height, 3), "background": hexed(bg), "negative_space": round(negative, 3),
            "colours": len(palette), "palette": palette, "centroid_x": round(cx, 3), "centroid_y": round(cy, 3),
            "nearest_power_point": round(float(nearest), 3), "vertical_thirds_mass": third(h, 0), "horizontal_thirds_mass": third(w, 1),
            "subject_box": box, "left_alignment": round(alignment, 2), "mirror_similarity": round(mirror, 3), "detail": round(detail, 3),
            "contrast": round(contrast, 1), "top_share": palette[0]["share"] if palette else 0}


def reading(f: dict) -> list[str]:
    """Plain statements from the numbers, so the designer starts from what is measured."""
    out = [f"{f['negative_space']:.0%} of the picture is background: " + ("very open" if f["negative_space"] > 0.6 else "open" if f["negative_space"] > 0.35 else "full")]
    out.append(f"{f['colours']} colours of note; the strongest covers {f['top_share']:.0%}; darkest to lightest contrast is {f['contrast']}:1")
    side = "left" if f["centroid_x"] < 0.45 else "right" if f["centroid_x"] > 0.55 else "centre"
    level = "upper" if f["centroid_y"] < 0.45 else "lower" if f["centroid_y"] > 0.55 else "middle"
    out.append(f"visual weight sits {level} {side} (x {f['centroid_x']}, y {f['centroid_y']}); the nearest thirds or golden point is {f['nearest_power_point']:.2f} of the width away")
    out.append(f"{f['left_alignment']:.0%} of the rows that hold content start at one left edge" + (": a strong shared edge" if f["left_alignment"] > 0.6 else ""))
    out.append(f"mirror similarity {f['mirror_similarity']:.2f}: " + ("close to symmetric" if f["mirror_similarity"] > 0.9 else "asymmetric on purpose or by nature"))
    out.append(f"detail {f['detail']:.0%} of the pixels sit on an edge: " + ("busy" if f["detail"] > 0.2 else "moderate" if f["detail"] > 0.06 else "reduced"))
    return out


def document(args) -> int:
    f = measure(args.image)
    root = Path(args.root).resolve()
    target = root / ".heyeddi" / "brand" / "references" / f"{re.sub(r'[^a-z0-9-]+', '-', args.name.lower()).strip('-')}.md"
    if target.exists():
        raise SystemExit(f"{target} exists: edit it by hand, this command never overwrites")
    target.parent.mkdir(parents=True, exist_ok=True)
    text = f"""# Reference: {args.name}

Source: {args.source or "<where it is from, and who made it>"}
Licence and use: {args.licence or "<studied for structure only; the image itself is not stored here>"}
Studied: {args.date}

## Measured

```json
{json.dumps(f, indent=2)}
```

## Read from the numbers

""" + "\n".join(f"- {line}" for line in reading(f)) + """

## What the designer writes (not measured; do not leave blank)

- The idea in one line:
- What the viewer looks at first, second, third, and what makes it so:
- Why this composition: (what the empty space does, why the weight sits where it does, what is aligned)
- Why these colours: (their roles, what is the accent and how little of it there is)
- Type: (how many faces and weights, how hierarchy is made: size, weight, colour, place)
- The one rule it breaks on purpose, and what that buys:
- What to replicate (structure we can use): grid, proportions, palette ratios, hierarchy
- What not to copy: the artwork, the hand, anything that belongs to the maker
"""
    target.write_text(text)
    print(f"wrote {target}\nFill the section 'What the designer writes'. The numbers are facts; the reasons are yours.")
    return 0


def facts_of(path: Path) -> dict:
    if path.suffix.lower() == ".md":
        match = re.search(r"```json\n(.*?)\n```", path.read_text(), re.S)
        if not match:
            raise SystemExit(f"{path} has no measured block: make it with `study.py document`")
        return json.loads(match.group(1))
    return measure(path)


def compare(args) -> int:
    ref, mine = facts_of(args.reference), measure(args.mine)
    rows, off = [], 0
    for key, tol in TOLERANCE.items():
        a, b = ref[key], mine[key]
        delta = abs(a - b) / max(a, b, 1e-9) if key == "contrast" else abs(a - b)  # a contrast of 16 against 14 is close; 4 against 2 is not
        bad = delta > tol
        off += bad
        rows.append((key, a, b, round(delta, 3), tol, "DIFFERS" if bad else "ok"))
    print(f"{'measure':20}{'reference':>11}{'mine':>9}{'delta':>8}{'limit':>7}")
    for r in rows:
        print(f"{r[0]:20}{r[1]:>11}{r[2]:>9}{r[3]:>8}{r[4]:>7}  {r[5]}")
    shares = lambda f: [p["share"] for p in f["palette"][:3]]  # noqa: E731
    print(f"top three colour shares: reference {shares(ref)} mine {shares(mine)}")
    print(f"{off} of {len(rows)} measures differ. These are structure measures: matching them does not make a piece good, and a deliberate difference is fine when you can say why.")
    return 1 if (off and args.check) else 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("measure")
    m.add_argument("image", type=Path)
    m.add_argument("--text", action="store_true", help="print the plain reading instead of JSON")
    d = sub.add_parser("document")
    d.add_argument("image", type=Path)
    d.add_argument("--name", required=True)
    d.add_argument("--source")
    d.add_argument("--licence")
    d.add_argument("--date", default=__import__("datetime").date.today().isoformat())
    d.add_argument("--root", default=".")
    c = sub.add_parser("compare")
    c.add_argument("reference", type=Path)
    c.add_argument("mine", type=Path)
    c.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    if args.cmd == "measure":
        facts = measure(args.image)
        print("\n".join(reading(facts)) if args.text else json.dumps(facts, indent=2))
        return 0
    return {"document": document, "compare": compare}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
