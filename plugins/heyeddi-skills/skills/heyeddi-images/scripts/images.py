#!/usr/bin/env python3
"""Make finished still images from code, locally: setup, kinds, make, new, shot, verify."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import kinds  # noqa: E402


def load_video():
    """The sibling heyeddi-video script owns local-only rules, telemetry, Chrome and the one-heavy-job lock."""
    for candidate in (HERE.parent.parent / "heyeddi-video" / "scripts" / "video.py", Path(os.environ.get("HEYEDDI_VIDEO_SCRIPT", "/nonexistent"))):
        if candidate.exists():
            spec = importlib.util.spec_from_file_location("heyeddi_video_script", candidate)
            module = importlib.util.module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
            return module
    raise SystemExit("heyeddi-video is not installed next to this skill. Install the `video` package, or set HEYEDDI_VIDEO_SCRIPT to its video.py.")


def modules_home(video) -> Path:
    return video.tools_home() / "images"


# ---------- PNG facts without extra packages ----------

def png_facts(path: Path) -> dict:
    """Size and colour type from the file itself. Pixel statistics come from ImageMagick when it is installed."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"{path} is not a PNG")
    width, height, depth, color_type = struct.unpack(">IIBB", data[16:26])
    facts = {"width": width, "height": height, "bytes": len(data), "alpha_channel": color_type in (4, 6), "bit_depth": depth}
    if shutil.which("magick") or shutil.which("identify"):
        tool = ["magick", "identify"] if shutil.which("magick") else ["identify"]
        out = subprocess.run([*tool, "-format", "%[fx:standard_deviation]\n%[fx:mean.a]", str(path)], capture_output=True, text=True)
        if out.returncode == 0 and out.stdout.strip():
            std, _, alpha = out.stdout.strip().partition("\n")
            facts["std_dev"] = round(float(std), 4)
            if alpha:
                facts["alpha_mean"] = round(float(alpha), 4)
    return facts


def verify_png(path: Path, size: tuple[int, int] | None, transparent: bool) -> list[str]:
    """Problems with a finished image. Empty list means it passed the checks, not that it looks right."""
    if not path.exists():
        return [f"{path} does not exist"]
    try:
        facts = png_facts(path)
    except ValueError as error:
        return [str(error)]
    problems = []
    if size and (facts["width"], facts["height"]) != size:
        problems.append(f"size is {facts['width']}x{facts['height']}, wanted {size[0]}x{size[1]}")
    if facts["bytes"] < 2000:
        problems.append(f"file is only {facts['bytes']} bytes: it is probably empty")
    if "std_dev" in facts and facts["std_dev"] < 0.003:
        problems.append("the image is one flat colour")
    if transparent:
        if not facts["alpha_channel"]:
            problems.append("asked for transparency but the PNG has no alpha channel")
        elif "alpha_mean" in facts and not 0.001 < facts["alpha_mean"] < 0.999:
            problems.append(f"alpha is all {'clear' if facts['alpha_mean'] <= 0.001 else 'solid'}: nothing is transparent")
    return problems


# ---------- commands ----------

def setup(video) -> int:
    home = modules_home(video)
    home.mkdir(parents=True, exist_ok=True)
    rc = video.setup(False) if not list(video.tools_home().glob("chrome/chrome-headless-shell/*/*/chrome-headless-shell")) else 0
    if rc:
        return rc
    packages = [f"{name}@{version}" for name, version in kinds.NPM_PACKAGES.items()]
    env = {**os.environ, "NPM_CONFIG_UPDATE_NOTIFIER": "false", "NPM_CONFIG_FUND": "false", "NPM_CONFIG_AUDIT": "false"}
    if not (home / "package.json").exists():
        (home / "package.json").write_text(json.dumps({"name": "heyeddi-images-assets", "private": True}))
    with video.one_heavy_job():
        result = subprocess.run(["npm", "install", "--prefix", str(home), "--no-audit", "--no-fund", "--ignore-scripts", *packages], env=env)
    if result.returncode == 0:
        print(f"fonts and three.js are in {home}")
        for name, licence in kinds.LICENCES.items():
            print(f"  {name}: {licence}")
    return result.returncode


def plan(args) -> int:
    """Token estimate and verdict from measured sizes. No words in the request are matched."""
    if args.mode == "make":
        spec = json.dumps(parse_sets(args.set))
        tokens = kinds.estimate_tokens(len(spec), views=1) + kinds.MAKE_OVERHEAD_TOKENS
        custom = False
    else:
        chars = sum(f.stat().st_size for f in args.files) + args.code_bytes
        if not chars:
            raise ValueError("custom needs --code-bytes N (planned size) or --files of the code you already wrote")
        views, rewrites = args.views, args.rewrites
        if getattr(args, "ink", False):
            # A rough and an ink pass are two drawings, and each is opened at least twice.
            views, rewrites = max(views, kinds.INK_VIEWS), max(rewrites, kinds.INK_REWRITES)
        tokens = kinds.estimate_tokens(chars, views=views, rewrites=rewrites)
        custom = True
    budget = args.budget or kinds.CUSTOM_BUDGET_TOKENS
    over = custom and tokens > budget
    print(json.dumps({
        "estimated_tokens": tokens,
        "budget_tokens": budget if custom else None,
        "verdict": "TELL_USER_FIRST" if over else "GO",
        "model_call_for_comparison": "an image model needs a prompt of about 100-300 tokens; the provider charge is not known to this skill",
        "say": (f"Code for this one image would use about {tokens:,} tokens. A model call uses a few hundred. "
                "Offer a model if one is available; build custom code only if the user wants it reusable, local, or exact (real text, real data).") if over else "",
    }, indent=2))
    return 3 if over else 0


def list_kinds() -> int:
    for name, spec in kinds.KINDS.items():
        width, height = spec["size"]
        print(f"{name:9} {width}x{height}  {spec['about']}")
        for key, value in spec["params"].items():
            shown = value if len(value) < 40 else value[:37] + "..."
            print(f"            {key} = {shown}")
    print("palettes: " + ", ".join(kinds.PALETTES))
    print("fonts:    " + ", ".join(kinds.FONTS))
    return 0


def lint_page(video, project: Path) -> dict:
    """Open the built page in headless Chrome and read the layout findings the page wrote about itself.
    Cold Chrome sometimes finishes before the page does, so a missing answer is retried."""
    import html as htmllib
    env = video.hyperframes_env(video.tools_home())
    chrome = env.get("HYPERFRAMES_BROWSER_PATH")
    if not chrome:
        return {"findings": [{"level": "warn", "rule": "lint", "el": "chrome", "detail": "headless Chrome not set up: run `images.py setup`"}], "texts": []}
    for attempt in range(3):
        with video.one_heavy_job(), tempfile.TemporaryDirectory(prefix="heyeddi-chrome-profile-") as profile:
            result = subprocess.run(
                [chrome, "--no-sandbox", "--disable-gpu", f"--user-data-dir={profile}", f"--virtual-time-budget={6000 + attempt * 6000}", "--dump-dom", f"file://{project / 'index.html'}#lint"],
                capture_output=True, text=True, timeout=120,
            )
        found = re.search(r'data-lint="([^"]*)"', result.stdout)
        if found:
            return json.loads(htmllib.unescape(found.group(1)))
        broke = re.search(r'data-lint-error="([^"]*)"', result.stdout)
        if broke:
            return {"findings": [{"level": "error", "rule": "lint", "el": "page", "detail": "a script in the page failed: " + htmllib.unescape(broke.group(1))}], "texts": []}
    return {"findings": [{"level": "error", "rule": "lint", "el": "page", "detail": "the page did not finish its own layout check after 3 tries: a script in it failed"}], "texts": []}


def background_contrast(video, project: Path, size: tuple[int, int], texts: list[dict]) -> list[dict]:
    """Measured contrast: render the page with its text hidden, then compare each text colour with the real pixels under it."""
    if not (shutil.which("magick") or shutil.which("convert")):
        return [{"level": "warn", "rule": "contrast", "el": "all", "detail": "ImageMagick is not installed: contrast was not measured"}]
    magick = ["magick"] if shutil.which("magick") else ["convert"]
    findings = []
    with tempfile.TemporaryDirectory(prefix="heyeddi-image-bg-") as scratch:
        bg = Path(scratch) / "project"
        shutil.copytree(project, bg, ignore=shutil.ignore_patterns(".hyperframes"))
        page = (bg / "index.html").read_text().replace("</head>", "<style>*{color:transparent!important;text-shadow:none!important;-webkit-text-fill-color:transparent!important}text,tspan{fill:transparent!important}</style></head>", 1)
        (bg / "index.html").write_text(page)
        shot = Path(scratch) / "bg.png"
        if snapshot(video, bg, shot, size, 1):
            return [{"level": "warn", "rule": "contrast", "el": "all", "detail": "background render failed: contrast was not measured"}]
        smallest = min(size)
        for item in texts:
            x, y, w, h = (max(0, int(item[k])) for k in ("x", "y", "w", "h"))
            if w < 4 or h < 4:
                continue
            out = subprocess.run([*magick, str(shot), "-crop", f"{w}x{h}+{x}+{y}", "+repage", "-scale", "3x3!", "-depth", "8", "txt:-"], capture_output=True, text=True).stdout
            samples = re.findall(r"#([0-9A-Fa-f]{6})", out)
            if not samples:
                continue
            fg = "#%02x%02x%02x" % tuple(int(c) for c in item["color"])
            worst = min(kinds.contrast(fg, "#" + s) for s in samples)
            need = 3 if item["fs"] >= smallest * 0.05 else 4.5
            if worst < need:
                findings.append({"level": "error" if worst < 3 else "warn", "rule": "contrast", "el": f'{item["name"]} "{item.get("text", "")}"', "detail": f"measured {worst:.1f}:1 on the pixels under it, needs {need}:1"})
    return findings


def show_lint(findings: list[dict]) -> bool:
    """Print findings. True when none is an error."""
    for item in findings:
        print(f"{item['level'].upper()}: {item['rule']} ({item['el']}): {item['detail']}", file=sys.stderr if item["level"] == "error" else sys.stdout)
    return not any(item["level"] == "error" for item in findings)


def snapshot(video, project: Path, out: Path, size: tuple[int, int], scale: int) -> int:
    """Render frame 0 of a project to `out`. One heavy browser job at a time."""
    with tempfile.TemporaryDirectory(prefix="heyeddi-image-") as scratch:
        args = ["snapshot", "--at", "0", "--no-end", "--output", scratch]
        if scale > 1:
            args += ["--zoom", f"0,0,{size[0]},{size[1]}", "--zoom-scale", str(scale)]
        with video.one_heavy_job():
            result = video.run(video.local_command(args), cwd=project)
        if result.returncode:
            return result.returncode
        frames = sorted(Path(scratch).glob("frame-*.png")) or sorted(Path(scratch).glob("*.png"))
        if not frames:
            print("hyperframes wrote no PNG", file=sys.stderr)
            return 1
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(frames[0], out)
    return 0


def parse_sets(items: list[str]) -> dict[str, str]:
    values = {}
    for item in items:
        key, sep, value = item.partition("=")
        if not sep or not kinds.PARAM_RE.match(key):
            raise ValueError(f"--set wants key=value, got {item!r}")
        values[key] = value
    return values


def make(video, args) -> int:
    overrides = {}
    if args.spec:
        spec = json.loads(Path(args.spec).read_text())
        overrides.update({k: (v if isinstance(v, str) else json.dumps(v)) for k, v in spec.items() if k not in {"kind", "size", "out"}})
        args.kind = args.kind or spec.get("kind")
        args.size = args.size or spec.get("size")
    if not args.kind:
        raise ValueError("give a kind (images.py kinds) or a --spec with a kind")
    overrides.update(parse_sets(args.set))
    left_out = kinds.missing_content(args.kind, set(overrides)) if args.spec else []
    if left_out:
        raise ValueError(f"the spec leaves out {', '.join(left_out)}: the sample text or data would be drawn. Set each one ('' for no text).")
    params = kinds.resolve_params(args.kind, overrides)
    size = kinds.parse_size(args.size) if args.size else kinds.KINDS[args.kind]["size"]
    project = Path(args.keep_project).resolve() if args.keep_project else Path(tempfile.mkdtemp(prefix="heyeddi-image-project-"))
    project.mkdir(parents=True, exist_ok=True)
    try:
        used = kinds.vendor(project, args.kind, params, modules_home(video))
        (project / "index.html").write_text(kinds.build_page(args.kind, params, size, args.transparent))
        out = args.output.resolve()
        if not args.no_lint:
            lint = lint_page(video, project)
            lint["findings"] += background_contrast(video, project, size, lint["texts"]) if lint["texts"] and args.kind not in kinds.LINT_SKIP_CONTRAST else []
            if not show_lint(lint["findings"]):
                print("FAIL: design lint found errors: fix the text, size or palette and render again (or --no-lint)", file=sys.stderr)
                return 1
        rc = snapshot(video, project, out, size, args.scale)
        if rc:
            return rc
    finally:
        if not args.keep_project:
            shutil.rmtree(project, ignore_errors=True)
    wanted = (size[0] * args.scale, size[1] * args.scale)
    problems = verify_png(out, wanted, args.transparent)
    return report(out, wanted, args.kind, params, used, problems)


def report(out: Path, wanted, kind: str, params: dict, used: list[str], problems: list[str]) -> int:
    facts = png_facts(out) if out.exists() else {}
    print(f"{out}  {facts.get('width')}x{facts.get('height')}  {facts.get('bytes', 0) // 1024} KiB  kind={kind}")
    if used:
        print("vendored: " + ", ".join(f"{name} ({kinds.LICENCES.get(name, 'see package')})" for name in used))
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}", file=sys.stderr)
        return 1
    print("checked: layout lint (margins, overlap, size, contrast), PNG, size, not flat" + (", has alpha" if facts.get("alpha_channel") else ""))
    print("not checked: how it looks. Open the file and look at it.")
    review_kind = {"poster": "poster", "chart": "chart", "icon": "logo", "logo": "logo"}.get(kind, "card" if "card" in str(kind) or "quote" in str(kind) or "stat" in str(kind) else "general")
    print(f"next: review and improve, three rounds at most: python3 {HERE.parent.parent / 'heyeddi-video' / 'scripts' / 'review.py'} round {out} --kind {review_kind} --finding 'major: ...' --check  (rubric: review.py rubric --kind {review_kind})")
    return 0


def new(video, args) -> int:
    """A blank one-image project for hand-written HTML, SVG or WebGL."""
    width, height = kinds.parse_size(args.size)
    project = args.parent.resolve() / args.name
    if project.exists() and any(project.iterdir()):
        raise ValueError(f"{project} is not empty")
    project.mkdir(parents=True, exist_ok=True)
    (project / "index.html").write_text(
        f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8"/>
<meta name="viewport" content="width={width}, height={height}"/>
<style>
html,body{{margin:0;width:{width}px;height:{height}px;overflow:hidden;background:#000}}
#root{{position:relative;width:{width}px;height:{height}px;overflow:hidden}}
</style></head><body>
<div id="root" data-composition-id="main" data-no-timeline data-start="0" data-duration="1" data-width="{width}" data-height="{height}">
</div></body></html>
"""
    )
    print(f"{project}/index.html  {width}x{height}  edit it, then: images.py shot {project} -o out.png --size {width}x{height}")
    return 0


def shot(video, args) -> int:
    size = kinds.parse_size(args.size)
    out = args.output.resolve()
    rc = snapshot(video, args.project.resolve(), out, size, args.scale)
    if rc:
        return rc
    wanted = (size[0] * args.scale, size[1] * args.scale)
    return report(out, wanted, "custom", {}, [], verify_png(out, wanted, args.transparent))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("setup", help="install fonts and three.js into the local tool cache (once per machine)")
    sub.add_parser("kinds", help="list kinds, their parameters, palettes and fonts")
    mk = sub.add_parser("make", help="render a kind to a PNG: images.py make poster -o out.png --set title=Hello")
    mk.add_argument("kind", nargs="?")
    mk.add_argument("-o", "--output", type=Path, required=True)
    mk.add_argument("--size", help="WxH, default is the kind's own")
    mk.add_argument("--scale", type=int, default=1, choices=[1, 2, 3], help="export at 2x or 3x pixels")
    mk.add_argument("--transparent", action="store_true", help="no background: PNG with alpha")
    mk.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    mk.add_argument("--spec", help="JSON file with kind and parameters")
    mk.add_argument("--no-lint", action="store_true", help="skip the layout and contrast check")
    mk.add_argument("--keep-project", help="keep the generated project in this folder")
    nw = sub.add_parser("new", help="blank project for hand-written HTML, SVG, canvas or WebGL")
    nw.add_argument("parent", type=Path)
    nw.add_argument("name")
    nw.add_argument("--size", default="1600x900")
    st = sub.add_parser("shot", help="render a project made with `new` to a PNG")
    st.add_argument("project", type=Path)
    st.add_argument("-o", "--output", type=Path, required=True)
    st.add_argument("--size", default="1600x900")
    st.add_argument("--scale", type=int, default=1, choices=[1, 2, 3])
    st.add_argument("--transparent", action="store_true")
    pl = sub.add_parser("plan", help="estimate tokens before building; exit 3 means tell the user first")
    pl.add_argument("mode", choices=["make", "custom"])
    pl.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    pl.add_argument("--code-bytes", type=int, default=0, help="planned size of hand-written code")
    pl.add_argument("--files", type=Path, nargs="*", default=[], help="code already written")
    pl.add_argument("--views", type=int, default=3, help="times you will open the render")
    pl.add_argument("--rewrites", type=float, default=1.3, help="1.0 = written once; 2.0 = written twice")
    pl.add_argument("--ink", action="store_true", help="a drawn subject: draft then ink, counted as two drawings and five looks")
    pl.add_argument("--budget", type=int, default=0)
    vf = sub.add_parser("verify", help="check a finished PNG")
    vf.add_argument("file", type=Path)
    vf.add_argument("--size")
    vf.add_argument("--transparent", action="store_true")
    args = parser.parse_args(argv)

    try:
        if args.command == "kinds":
            return list_kinds()
        if args.command == "plan":
            return plan(args)
        if args.command == "verify":
            problems = verify_png(args.file.resolve(), kinds.parse_size(args.size) if args.size else None, args.transparent)
            facts = png_facts(args.file.resolve()) if args.file.exists() else {}
            print(json.dumps({"file": str(args.file), **facts, "problems": problems}, indent=2))
            return 1 if problems else 0
        video = load_video()
        if args.command == "setup":
            return setup(video)
        if args.command == "make":
            return make(video, args)
        if args.command == "new":
            return new(video, args)
        return shot(video, args)
    except (ValueError, FileNotFoundError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
