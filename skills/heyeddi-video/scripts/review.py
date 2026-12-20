#!/usr/bin/env python3
"""Review and improve loop for any generated image, design or key frame. At most three rounds.

A piece that passes its measured checks can still be weak: the checks match layout and counts, not life.
`round` records one written review against a rubric for the kind of piece, ties it to the exact render
(a hash), and answers ship, improve or stop. `improve` needs a new render before the next round. At the
limit with a blocking finding open, the piece is delivered labelled "not at the bar", never as finished.
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

SEVERITIES = ("blocker", "major", "minor")
CORE = [
    "Idea: say what it is in one sentence. Is that sentence what you see?",
    "First look: what is seen first, second, third? Is that the intended order?",
    "Space and edge: is the empty space deliberate, is anything crowded, clipped or almost aligned?",
    "Words: at most three levels, every word needed, every word readable at 25%?",
    "Would you put your name on it? If not, that is a finding.",
]
KINDS = {
    "general": ([], "images.py lint (runs on make)"),
    "poster": (["Hero: one dominant element, one idea, nothing competing with it?", "Reference: if one was studied, run study.py compare; is each difference deliberate?"], "images.py lint; brand.py check; study.py compare"),
    "logo": (["Silhouette: does it read alone, filled black, at 32 px?", "Is it the idea or only the name set in type? Any unintended shape or word hidden in it?"], "brand.py check; artist.py lint --min-shapes 12"),
    "chart": (["Does the title say the finding, not the topic?", "Do the numbers on the picture match the data, and is the axis honest (zero, units)?"], "images.py lint; open the data next to the chart"),
    "card": (["Does one number or one sentence carry it? Could it be read in 2 seconds?"], "images.py lint; brand.py check"),
    "character": (["Pose and expression: does the figure have a reason to look at it, or is it a stiff slab?", "Silhouette: does it read as this character filled black?", "Edges: any ribbing, scallops, blobs, hard shadows, floating parts?"], "artist.py lint, compare, render-check"),
    "scene": (["Depth: foreground, middle, background; does the eye have a path?", "Light: one direction, shadows all agree?"], "artist.py lint, compare, render-check"),
    "frame": (["Would this frame work as a still? Is the focal point away from the caption area?", "Is it consistent with the frames either side?"], "video.py verify; artist.py render-check"),
}


def rubric(kind: str) -> str:
    extra, measured = KINDS[kind]
    questions = CORE[:2] + extra + CORE[2:]
    lines = [f"Review rubric for a {kind}. Answer each in one line, looking at the render and the flipped sheet, not the code.", f"Run first: {measured}", ""]
    lines += [f"{i}. {q}" for i, q in enumerate(questions, 1)]
    return "\n".join(lines)


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def contact_sheet(image: Path, out: Path) -> bool:
    try:
        from PIL import Image, ImageOps
    except ImportError:
        return False
    frame = Image.open(image).convert("RGB")
    views = [frame.resize((max(1, round(frame.width * 520 / frame.height)), 520)), frame.resize((max(1, round(frame.width * 130 / frame.height)), 130)), ImageOps.mirror(frame).resize((max(1, round(frame.width * 260 / frame.height)), 260))]
    gap = 12
    canvas = Image.new("RGB", (sum(v.width for v in views) + gap * 4, 520 + gap * 2), (255, 255, 255))
    x = gap
    for view in views:
        canvas.paste(view, (x, gap))
        x += view.width + gap
    canvas.save(out)
    return True


def run_round(folder: Path, findings: list[str] | None, fixed: list[str] | None, passed: bool, max_rounds: int = 3, check: bool = False, image: Path | None = None, kind: str = "general") -> int:
    folder.mkdir(parents=True, exist_ok=True)
    log = folder / "REVIEW.md"
    text = log.read_text() if log.exists() else "# Review log\n\nOne block per round. The loop has a limit: after the last round the piece is delivered as it is, labelled with what is left.\n"
    done = len(re.findall(r"^## Round \d+", text, flags=re.M))
    if done >= max_rounds:
        print(f"limit reached: {done} of {max_rounds} rounds are used. Deliver the piece labelled 'not at the bar' with the open findings in {log}, or ask the person for a new limit.")
        return 2
    parsed = []
    for raw in findings or []:
        severity, _, note = raw.partition(":")
        severity = severity.strip().lower()
        if severity not in SEVERITIES or not note.strip():
            raise SystemExit(f"finding must read 'blocker: ...', 'major: ...' or 'minor: ...', got {raw!r}")
        parsed.append((severity, note.strip()))
    if not parsed and not passed:
        raise SystemExit("a review needs at least one --finding, or --pass after you have answered every rubric question (review.py rubric)")
    digest = ""
    if image is not None:
        if not image.exists():
            raise SystemExit(f"{image} does not exist: render it before you review it")
        digest = sha(image)
        previous = re.findall(r"render ([0-9a-f]{12})", text)
        if previous and previous[-1] == digest and "improve" in re.findall(r"^## Round \d+ of \d+: (\w+)", text, flags=re.M)[-1:]:
            raise SystemExit(f"{image} is unchanged since round {done} (render {digest}). Fix the findings and render again before the next round.")
    n = done + 1
    blocking = [f for f in parsed if f[0] in ("blocker", "major")]
    verdict = "ship" if not blocking else ("improve" if n < max_rounds else "stop")
    block = [f"\n## Round {n} of {max_rounds}: {verdict}" + (f" (render {digest})" if digest else "") + "\n"]
    block += [f"- {sev}: {note}" for sev, note in parsed] or ["- no findings after the rubric"]
    block += [f"- fixed since last round: {note}" for note in fixed or []]
    log.write_text(text.rstrip("\n") + "\n" + "\n".join(block) + "\n")
    print(f"round {n} of {max_rounds}: {verdict} ({len(blocking)} blocking, {len(parsed) - len(blocking)} minor)")
    if image is not None and contact_sheet(image, folder / f"round-{n}.png"):
        print(f"look at {folder / f'round-{n}.png'}: full size, 25% and flipped")
    if verdict == "improve":
        print("Fix the blocking findings, render again, run the measured checks again, then review again.")
    elif verdict == "stop":
        print(f"Limit reached with blocking findings open. Deliver it labelled 'not at the bar', list them from {log}, and say what the next pass would change. Do not present it as finished.")
    else:
        print("Nothing blocking is open. Deliver it. Minor findings go in the note to the person.")
    return {"ship": 0, "improve": 1, "stop": 2}[verdict] if check else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="review.py", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    rb = sub.add_parser("rubric", help="the questions a review must answer, for a kind of piece")
    rb.add_argument("--kind", choices=sorted(KINDS), default="general")
    rd = sub.add_parser("round", help="record one review round: ship, improve, or stop at the limit")
    rd.add_argument("image", type=Path, help="the render being reviewed")
    rd.add_argument("--kind", choices=sorted(KINDS), default="general")
    rd.add_argument("--folder", type=Path, help="where REVIEW.md goes (default: a review folder next to the image)")
    rd.add_argument("--finding", action="append", help="'blocker: ...', 'major: ...' or 'minor: ...' (repeat)")
    rd.add_argument("--fixed", action="append", help="what was fixed since the last round (repeat)")
    rd.add_argument("--pass", dest="passed", action="store_true", help="no findings after answering every rubric question")
    rd.add_argument("--max-rounds", type=int, default=3)
    rd.add_argument("--check", action="store_true", help="exit 0 ship, 1 improve, 2 stop at the limit")
    args = parser.parse_args(argv)
    if args.command == "rubric":
        print(rubric(args.kind))
        return 0
    folder = args.folder or args.image.parent / f"{args.image.stem}-review"
    return run_round(folder, args.finding, args.fixed, args.passed, args.max_rounds, args.check, args.image, args.kind)


if __name__ == "__main__":
    sys.exit(main())
