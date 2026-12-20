#!/usr/bin/env python3
"""The artist pass for code-drawn art: draft first, then ink. init, lint, compare, render-check, sheet.

A drawing made of circles and rectangles with one flat colour each is a thumbnail, not a finished piece.
`lint` counts what is in an SVG or HTML file and says whether it still reads as a draft. `compare`
checks that the inked file was redrawn from the rough one and not only recoloured. Nothing here says
whether the picture is good: open it.
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from html.parser import HTMLParser
from pathlib import Path

HERE = Path(__file__).resolve().parent

PRIMITIVES = {"rect", "circle", "ellipse", "line", "polygon", "polyline"}
DRAWN = PRIMITIVES | {"path"}
SKIP_PARENTS = {"defs", "clippath", "mask", "filter", "symbol", "pattern", "lineargradient", "radialgradient", "marker"}
CURVE_RE = re.compile(r"[cCsSqQtTaA]")
NUM_RE = re.compile(r"-?\d*\.?\d+")

# Measured baselines for the ink stage. A finished drawing of one subject has more marks than a thumbnail,
# mostly paths, with more than one line weight and some light. Change them per run with the flags.
MIN_SHAPES = 25
MAX_PRIMITIVE_SHARE = 0.5
WARN_PRIMITIVE_SHARE = 0.3
MIN_FILLS = 5
MIN_DETAIL_PATHS = 4


def colour(value: str | None) -> str | None:
    if not value:
        return None
    value = value.strip().lower()
    if value in {"none", "transparent", "inherit", "currentcolor"} or value.startswith("url("):
        return None
    return value


def style_of(attrs: dict) -> dict:
    out = {}
    for part in (attrs.get("style") or "").split(";"):
        if ":" in part:
            key, _, value = part.partition(":")
            out[key.strip().lower()] = value.strip()
    return out


class Counter(HTMLParser):
    """Walks SVG or HTML with inline SVG and counts the marks that are drawn on the canvas."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[str] = []
        self.viewbox: tuple[float, float] | None = None
        self.shapes = self.primitives = self.paths = self.curved = self.detail_paths = self.hatch_paths = 0
        self.fills: set[str] = set()
        self.stroke_widths: set[float] = set()
        self.stroked = 0
        self.gradients = self.filters = self.turbulence = self.faded = self.gradient_fills = self.filter_uses = 0
        self.text_marks = 0

    def handle_starttag(self, tag: str, attrs_list) -> None:
        self.handle_startendtag(tag, attrs_list, push=True)

    def handle_startendtag(self, tag: str, attrs_list, push: bool = False) -> None:
        attrs = {key.lower(): value for key, value in attrs_list}
        style = style_of(attrs)
        get = lambda name: style.get(name, attrs.get(name))  # noqa: E731 - style wins over attribute
        if tag == "svg" and self.viewbox is None:
            box = (attrs.get("viewbox") or "").replace(",", " ").split()
            if len(box) == 4:
                try:
                    self.viewbox = (float(box[2]), float(box[3]))
                except ValueError:
                    pass
        if tag in {"lineargradient", "radialgradient"}:
            self.gradients += 1
        if tag == "filter":
            self.filters += 1
        if tag == "feturbulence":
            self.turbulence += 1
        if tag == "text":
            self.text_marks += 1
        inside_skip = any(parent in SKIP_PARENTS for parent in self.stack)
        if tag in DRAWN and not inside_skip:
            self.mark(tag, attrs, get)
        if push and tag not in {"br", "img", "meta", "link", "input", "hr"}:
            self.stack.append(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in self.stack:
            while self.stack and self.stack.pop() != tag:
                pass

    def is_background(self, tag: str, attrs: dict) -> bool:
        if tag != "rect" or not self.viewbox:
            return False
        try:
            width = float((attrs.get("width") or "0").rstrip("%px"))
            height = float((attrs.get("height") or "0").rstrip("%px"))
        except ValueError:
            return False
        if (attrs.get("width") or "").endswith("%"):
            return width >= 90 and height >= 90
        return width >= self.viewbox[0] * 0.9 and height >= self.viewbox[1] * 0.9

    def mark(self, tag: str, attrs: dict, get) -> None:
        if self.is_background(tag, attrs):
            return
        self.shapes += 1
        fill = get("fill")
        stroke = get("stroke")
        if tag in PRIMITIVES:
            self.primitives += 1
        else:
            self.paths += 1
            d = attrs.get("d") or ""
            if CURVE_RE.search(d):
                self.curved += 1
            if len(NUM_RE.findall(d)) >= 24:
                self.detail_paths += 1
            if len(re.findall(r"[Mm]", d)) >= 6:
                self.hatch_paths += 1
        if (fill or "").strip().lower().startswith("url("):
            self.gradient_fills += 1
        if colour(fill):
            self.fills.add(colour(fill))
        if colour(stroke):
            self.stroked += 1
            try:
                self.stroke_widths.add(round(float(str(get("stroke-width") or "1").rstrip("px")), 2))
            except ValueError:
                self.stroke_widths.add(1.0)
        if (get("filter") or "").strip().lower().startswith("url("):
            self.filter_uses += 1
        for name in ("opacity", "fill-opacity"):
            try:
                if get(name) is not None and float(get(name)) < 1:
                    self.faded += 1
                    break
            except ValueError:
                pass


def measure(path: Path) -> dict:
    counter = Counter()
    counter.feed(path.read_text(errors="replace"))
    shapes = counter.shapes
    return {
        "file": str(path),
        "shapes": shapes,
        "primitives": counter.primitives,
        "paths": counter.paths,
        "primitive_share": round(counter.primitives / shapes, 2) if shapes else 0.0,
        "curved_paths": counter.curved,
        "detail_paths": counter.detail_paths,
        "hatch_paths": counter.hatch_paths,
        "distinct_fills": len(counter.fills),
        "stroked": counter.stroked,
        "distinct_stroke_widths": len(counter.stroke_widths),
        "gradients": counter.gradients,
        "gradient_fills": counter.gradient_fills,
        "filters": counter.filters,
        "filter_uses": counter.filter_uses,
        "turbulence": counter.turbulence,
        "faded": counter.faded,
    }


def judge(facts: dict, stage: str, min_shapes: int, max_share: float) -> list[dict]:
    """Findings for a stage. Every one is a count against a number, never a word match."""
    findings: list[dict] = []

    def add(level: str, rule: str, said: str, fix: str) -> None:
        findings.append({"level": level, "rule": rule, "said": said, "fix": fix})

    if facts["shapes"] == 0:
        add("error", "empty", "no drawn shapes were found", "pass the SVG or the HTML file that holds the drawing")
        return findings
    if stage == "rough":
        if facts["shapes"] > 60:
            add("warn", "rough-too-busy", f"{facts['shapes']} marks in a rough", "a rough blocks in proportion and pose only: stay under 60 marks and ink the detail later")
        return findings
    if facts["shapes"] < min_shapes:
        add("error", "few-marks", f"{facts['shapes']} marks, finished art has at least {min_shapes}", "ink adds contour, inner lines, eyes, folds, highlights and shade: each is its own mark")
    share = facts["primitive_share"]
    if share > max_share:
        add("error", "still-primitives", f"{share:.0%} of the marks are circles, rectangles or lines (limit {max_share:.0%})", "replace each with a shaped path: Ink.blob for an organic round, Ink.closed through points for a form, Ink.stroke for a line")
    elif share > WARN_PRIMITIVE_SHARE:
        add("warn", "many-primitives", f"{share:.0%} of the marks are circles, rectangles or lines", "keep primitives for what is truly geometric (a window, a screen) and draw the rest as paths")
    if facts["detail_paths"] < MIN_DETAIL_PATHS:
        add("warn", "no-detail-paths", f"{facts['detail_paths']} paths with real detail (limit {MIN_DETAIL_PATHS})", "an inked line is an outline with a thickness that changes: Ink.stroke gives that")
    light = facts["gradient_fills"] + facts["filter_uses"] + facts["hatch_paths"]
    if facts["distinct_fills"] < MIN_FILLS and light == 0:
        add("error", "flat", f"{facts['distinct_fills']} fill colours and no gradient, hatching or filter", "give each form a base, a shade and a highlight (Ink.ramp) and one light direction")
    if facts["stroked"] >= 6 and facts["distinct_stroke_widths"] <= 1 and facts["detail_paths"] < MIN_DETAIL_PATHS:
        add("warn", "one-line-weight", f"{facts['stroked']} lines share one width", "use three weights: heavy on the outer contour, half inside, a quarter for detail")
    if facts["faded"] == 0 and facts["filter_uses"] == 0:
        add("warn", "no-ground", "no shadow, glow or fade", "set the subject on something: a soft contact shadow under it, ambient shade on the far side")
    return findings


def lint(args) -> int:
    path = args.file.resolve()
    if not path.exists():
        raise SystemExit(f"{path} does not exist")
    facts = measure(path)
    findings = judge(facts, args.stage, args.min_shapes, args.max_primitive_share)
    errors = [f for f in findings if f["level"] == "error"]
    if args.json:
        print(json.dumps({"facts": facts, "stage": args.stage, "findings": findings}, indent=2))
    else:
        print(f"{path.name}  stage={args.stage}  marks={facts['shapes']}  primitives={facts['primitive_share']:.0%}  paths with detail={facts['detail_paths']}  fills={facts['distinct_fills']}  line weights={facts['distinct_stroke_widths']}")
        for item in findings:
            print(f"  {item['level']:5} {item['rule']}: {item['said']}. Fix: {item['fix']}")
        if not findings:
            print("  no findings. This is a count, not a verdict: open the picture.")
    return 1 if (errors and args.check) else 0


def compare(args) -> int:
    rough, ink = measure(args.rough.resolve()), measure(args.ink.resolve())
    problems: list[str] = []
    if rough["shapes"] == 0 or ink["shapes"] == 0:
        problems.append("one of the files has no drawn shapes")
    else:
        if ink["shapes"] < rough["shapes"] * 1.5:
            problems.append(f"ink has {ink['shapes']} marks against {rough['shapes']} in the rough: an ink pass adds at least half again")
        if ink["primitive_share"] >= rough["primitive_share"] and rough["primitive_share"] > 0.2:
            problems.append(f"primitive share did not fall ({rough['primitive_share']:.0%} to {ink['primitive_share']:.0%}): the shapes were kept, not redrawn")
        if ink["distinct_fills"] <= rough["distinct_fills"]:
            problems.append(f"fills did not grow ({rough['distinct_fills']} to {ink['distinct_fills']}): no shade or highlight was added")
        if ink["detail_paths"] <= rough["detail_paths"]:
            problems.append(f"detail paths did not grow ({rough['detail_paths']} to {ink['detail_paths']}): no inked lines were added")
    print(json.dumps({"rough": rough, "ink": ink, "problems": problems}, indent=2))
    return 1 if (problems and args.check) else 0


BRIEF = """# Art brief

Fill this before the first mark. One line each. A missing line is a question for the person, not a guess.

- Subject: <what is drawn, and what it must say in one look>
- Where it is used: <size, crop, how long on screen if it is video>
- Shape language: <round and soft | angular and sharp | mixed on purpose: which part is which>
- Silhouette: <the outline that must read at 100 px: the one thing that makes it this subject>
- Proportions: <heads tall, head to body ratio, any exaggeration and why>
- Light: <one direction, e.g. upper left, and its colour: warm | cool>
- Palette: <from .heyeddi/brand/visual.md when it exists, else the colours the person gave>
- Line weights: <outer contour px | inner px | detail px>, at the final size
- Finish: <polished (exact shapes, even line, gradient) | hand-inked (wobble, taper, hatching, grain)>: pick before drawing, see reference/artist.md>
- References: <what you looked at and where it came from: a file the person gave, a licence, or "none: drawn from description">
- Not drawn by code: <what this method will not do here: fur, skin, photographic light>

## Stages

| Stage | File | Done when |
|-------|------|-----------|
| thumbnails | rough/thumbs.svg | three silhouettes side by side, one picked and why |
| rough | rough/rough.svg | pose, proportion and light read at a glance; primitives allowed |
| ink | ink/ink.svg | `artist.py lint --stage ink --check` passes and `compare` passes |
| finish | ink/final.svg | opened at 100% and 25%, nothing reads as a circle where a form is |
"""


def init(args) -> int:
    project = args.project.resolve()
    art = project / "art"
    for folder in ("rough", "ink"):
        (art / folder).mkdir(parents=True, exist_ok=True)
    brief = art / "BRIEF.md"
    if not brief.exists():
        brief.write_text(BRIEF)
    target = project / "ink.js"
    if not target.exists():
        shutil.copyfile(HERE / "ink.js", target)
    print(f"art folder ready: {art}\n  BRIEF.md   fill it first\n  rough/     the draft\n  ink/       the redraw\n  ink.js     copied next to index.html (load it with <script src=\"ink.js\">)")
    return 0


def pixels():
    """Pillow and numpy when both are installed, else None: the pixel checks are optional."""
    try:
        import numpy
        from PIL import Image
    except ImportError:
        return None
    return Image, numpy


def background_mask(array, numpy):
    """True where a pixel differs from the corner colour: the subject, found without any model."""
    rgb = array[..., :3].astype(int)
    corner = numpy.median(numpy.concatenate([rgb[:4, :4].reshape(-1, 3), rgb[:4, -4:].reshape(-1, 3), rgb[-4:, :4].reshape(-1, 3), rgb[-4:, -4:].reshape(-1, 3)]), axis=0)
    return numpy.abs(rgb - corner).sum(axis=2) > 24


def render_facts(path: Path, image, numpy) -> dict:
    array = numpy.asarray(image.open(path).convert("RGB"))
    mask = background_mask(array, numpy)
    subject = array[mask]
    if not len(subject):
        return {"file": str(path), "subject_share": 0.0, "tones": 0, "soft_share": 0.0}
    quant = (subject >> 3).astype(int)
    codes, counts = numpy.unique(quant[:, 0] * 1024 + quant[:, 1] * 32 + quant[:, 2], return_counts=True)
    tones = int((counts >= max(1, len(subject) * 0.002)).sum())
    gray = array.mean(axis=2)
    step = numpy.abs(numpy.diff(gray, axis=1))
    soft = float(((step > 0.5) & (step < 6)).sum() / max(1, (step > 0.5).sum()))
    return {"file": str(path), "subject_share": round(float(mask.mean()), 3), "tones": tones, "soft_share": round(soft, 2)}


def silhouette(path: Path, image, numpy, size: int = 100):
    array = numpy.asarray(image.open(path).convert("RGB").resize((size, size)))
    return background_mask(array, numpy)


def render_check(args) -> int:
    libs = pixels()
    if not libs:
        print("skipped: install pillow and numpy for the pixel checks (`uv pip install pillow numpy`). The SVG lint still runs.")
        return 0
    image, numpy = libs
    for path in (args.png, args.rough):
        if path and not path.exists():
            raise SystemExit(f"{path} does not exist")
    facts = render_facts(args.png.resolve(), image, numpy)
    problems = []
    if facts["subject_share"] < 0.02:
        problems.append("almost nothing differs from the background colour")
    if facts["tones"] < args.min_tones:
        problems.append(f"{facts['tones']} tones in the subject (need {args.min_tones}): the render is still flat, shade and highlight are missing")
    if args.rough:
        a, b = silhouette(args.rough.resolve(), image, numpy), silhouette(args.png.resolve(), image, numpy)
        union = int((a | b).sum()) or 1
        facts["silhouette_overlap"] = round(int((a & b).sum()) / union, 2)
        if facts["silhouette_overlap"] < args.min_overlap:
            problems.append(f"the ink silhouette overlaps the rough by {facts['silhouette_overlap']:.0%} (need {args.min_overlap:.0%}): pose or proportion drifted, or the framing moved")
    print(json.dumps({**facts, "problems": problems}, indent=2))
    return 1 if (problems and args.check) else 0


def sheet(args) -> int:
    libs = pixels()
    if not libs:
        raise SystemExit("sheet needs pillow and numpy: uv pip install pillow numpy")
    image, _ = libs
    from PIL import ImageOps
    frames = [image.open(path).convert("RGB") for path in args.images]
    frames.append(ImageOps.mirror(frames[-1]))  # a flipped copy shows what a tired eye has stopped seeing
    height = args.height
    thumbs = [frame.resize((max(1, round(frame.width * height / frame.height)), height)) for frame in frames]
    gap = 12
    canvas = image.new("RGB", (sum(t.width for t in thumbs) + gap * (len(thumbs) + 1), height + gap * 2), (255, 255, 255))
    x = gap
    for thumb in thumbs:
        canvas.paste(thumb, (x, gap))
        x += thumb.width + gap
    args.output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(args.output)
    print(f"{args.output}: {len(args.images)} images and a flipped copy of the last, left to right")
    return 0


RUBRIC = """Answer each in one line, looking at the render and the flipped sheet, not the code:
1. Idea: say what it is in one sentence. Is that sentence what you see?
2. Character: does the main figure have a pose, an expression, a reason to look at it?
3. First look: what is seen first, second, third? Is that the intended order?
4. Shape: does the silhouette read alone, filled black?
5. Edges and line: any ribbing, scallops, blobs, hard shadows, floating parts?
6. Words: at most three levels, every word needed, every word readable?
7. Against the reference: study.py compare, and is each difference deliberate?
8. Would you put your name on it? If not, that is a finding."""
SEVERITIES = ("blocker", "major", "minor")


def review(args) -> int:
    if args.rubric:
        print(RUBRIC)
        return 0
    folder = args.folder
    folder.mkdir(parents=True, exist_ok=True)
    log = folder / "REVIEW.md"
    text = log.read_text() if log.exists() else "# Review log\n\nOne block per round. The loop has a limit: after the last round the piece is delivered as it is, labelled with what is left.\n"
    done = len(re.findall(r"^## Round \d+", text, flags=re.M))
    if done >= args.max_rounds:
        print(f"limit reached: {done} of {args.max_rounds} rounds are used. Deliver the piece labelled 'not at the bar' with the open findings in {log}, or ask the person for a new limit.")
        return 2
    findings = []
    for raw in args.finding or []:
        severity, _, note = raw.partition(":")
        severity = severity.strip().lower()
        if severity not in SEVERITIES or not note.strip():
            raise SystemExit(f"finding must read 'blocker: ...', 'major: ...' or 'minor: ...', got {raw!r}")
        findings.append((severity, note.strip()))
    if not findings and not args.passed:
        raise SystemExit("a review needs at least one --finding, or --pass after you have answered every rubric question (artist.py review --rubric)")
    n = done + 1
    open_blocking = [f for f in findings if f[0] in ("blocker", "major")]
    verdict = "ship" if not open_blocking else ("improve" if n < args.max_rounds else "stop")
    block = [f"\n## Round {n} of {args.max_rounds}: {verdict}\n"]
    block += [f"- {sev}: {note}" for sev, note in findings] or ["- no findings after the rubric"]
    block += [f"- fixed since last round: {note}" for note in args.fixed or []]
    log.write_text(text.rstrip("\n") + "\n" + "\n".join(block) + "\n")
    print(f"round {n} of {args.max_rounds}: {verdict} ({len(open_blocking)} blocking, {len(findings) - len(open_blocking)} minor)")
    if verdict == "improve":
        print("Fix the blocking findings, re-render, run the measured checks again, then review again.")
    elif verdict == "stop":
        print(f"Limit reached with blocking findings open. Deliver it labelled 'not at the bar', list them from {log}, and say what the next pass would change. Do not present it as finished.")
    else:
        print("Nothing blocking is open. Deliver it. Minor findings go in the note to the person.")
    return {"ship": 0, "improve": 1, "stop": 2}[verdict] if args.check else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="artist.py", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    ini = sub.add_parser("init", help="make art/BRIEF.md, art/rough, art/ink and copy ink.js into the project")
    ini.add_argument("project", type=Path)
    lt = sub.add_parser("lint", help="count the marks in an SVG or HTML file and say whether it still reads as a draft")
    lt.add_argument("file", type=Path)
    lt.add_argument("--stage", choices=["rough", "ink"], default="ink")
    lt.add_argument("--min-shapes", type=int, default=MIN_SHAPES)
    lt.add_argument("--max-primitive-share", type=float, default=MAX_PRIMITIVE_SHARE)
    lt.add_argument("--json", action="store_true")
    lt.add_argument("--check", action="store_true", help="exit 1 when there is an error")
    cp = sub.add_parser("compare", help="check that the ink file was redrawn from the rough file")
    cp.add_argument("rough", type=Path)
    cp.add_argument("ink", type=Path)
    cp.add_argument("--check", action="store_true")
    rc = sub.add_parser("render-check", help="pixel checks on a rendered PNG: tones in the subject, and silhouette against the rough (needs pillow and numpy)")
    rc.add_argument("png", type=Path)
    rc.add_argument("--rough", type=Path, help="PNG of the rough, to compare silhouettes")
    rc.add_argument("--min-tones", type=int, default=6)
    rc.add_argument("--min-overlap", type=float, default=0.5)
    rc.add_argument("--check", action="store_true")
    sh = sub.add_parser("sheet", help="one contact sheet: the images side by side plus a flipped copy of the last")
    sh.add_argument("images", type=Path, nargs="+")
    sh.add_argument("-o", "--output", type=Path, required=True)
    sh.add_argument("--height", type=int, default=420)
    rv = sub.add_parser("review", help="one review round with a hard limit: ship, improve, or stop and deliver labelled 'not at the bar'")
    rv.add_argument("folder", type=Path, nargs="?", default=Path("art"), help="the art folder that holds REVIEW.md")
    rv.add_argument("--finding", action="append", help="'blocker: ...', 'major: ...' or 'minor: ...' (repeat)")
    rv.add_argument("--fixed", action="append", help="what was fixed since the last round (repeat)")
    rv.add_argument("--pass", dest="passed", action="store_true", help="no findings after answering every rubric question")
    rv.add_argument("--max-rounds", type=int, default=3)
    rv.add_argument("--rubric", action="store_true", help="print the questions a review must answer")
    rv.add_argument("--check", action="store_true", help="exit 0 ship, 1 improve, 2 stop at the limit")
    args = parser.parse_args(argv)
    return {"review": review, "init": init, "lint": lint, "compare": compare, "render-check": render_check, "sheet": sheet}[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
