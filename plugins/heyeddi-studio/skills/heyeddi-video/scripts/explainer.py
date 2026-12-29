#!/usr/bin/env python3
"""The explainer-video engine (doorlessai, MIT) run the HeyEddi way.

Run through `video.py explainer setup|styles|new|build`.

Upstream supplies 132 styles and a deterministic Three.js and Canvas scene engine. This
file adds what it lacks here: a pinned commit, a voice that never leaves the machine, a
gate against shipping a demo's facts as yours, and a verified finished file.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PIN_REPO = "https://github.com/doorlessai/explainer-video.git"
PIN_COMMIT = "47369c4ae24036b039a5edf14ee260b03a516355"
UPSTREAM_LICENCE = "MIT"
# The film ends this long after the voice does.
VOICE_TAIL = 0.6
SOURCES_TODO = "TODO:"
BUILD_SCRIPT = Path(__file__).with_name("explainer_build.mjs")


class ExplainerError(ValueError):
    pass


def engine_root(home: Path) -> Path:
    return home / "explainer-video"


def engine_ready(root: Path) -> bool:
    return (root / "core/runtime/stage.js").is_file() and (root / "node_modules/three").is_dir()


def engine_commit(root: Path) -> str | None:
    done = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"], capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else None


def engine_env(home: Path, base: dict[str, str] | None = None) -> dict[str, str]:
    env = dict(os.environ if base is None else base)
    env.update(DO_NOT_TRACK="1", NPM_CONFIG_UPDATE_NOTIFIER="false")
    shells = sorted(home.glob("chrome/chrome-headless-shell/*/*/chrome-headless-shell"))
    if shells:
        env["CHROME_PATH"] = str(shells[-1])
    python = home / "venv" / "bin" / "python"
    if python.exists():
        env["EXPLAINER_PYTHON"] = str(python)
    return env


def read_styles(root: Path) -> list[dict]:
    styles = []
    for meta in sorted((root / "styles").glob("*/style.json")):
        data = json.loads(meta.read_text(encoding="utf-8"))
        styles.append(
            {
                "id": data.get("id", meta.parent.name),
                "title": data.get("titleEn", ""),
                "tagline": data.get("taglineEn", ""),
                "station": data.get("station", ""),
                "best_for": data.get("bestForEn", []),
                "tech": data.get("tech", []),
                "supports": data.get("supports", []),
                "seconds": data.get("duration"),
            }
        )
    return styles


def search_styles(styles: list[dict], query: str, aspect: str | None = None, limit: int = 10) -> list[dict]:
    """Rank by how many query words the style's own description contains. A catalogue lookup, not a gate."""
    words = [w for w in re.findall(r"[a-z0-9]+", query.lower()) if len(w) > 2]
    ranked = []
    for style in styles:
        if aspect and aspect not in style["supports"]:
            continue
        text = " ".join([style["title"], style["tagline"], style["station"], *style["best_for"], *style["tech"]]).lower()
        score = sum(word in text for word in words)
        if words and not score:
            continue
        ranked.append((-score, style["id"], style))
    return [style for *_, style in sorted(ranked, key=lambda r: r[:2])[:limit]]


def credit_lines(style_md: str) -> list[str]:
    """The bullets under `## Sources and interpretation`: licences that travel with the film."""
    found = re.search(r"^## Sources and interpretation\s*\n(.*?)(?=^## |\Z)", style_md, re.S | re.M)
    if not found:
        return []
    return [line[2:].strip() for line in found.group(1).splitlines() if line.startswith("- ")]


_URL = r"(https?://[^\"'`)\s>]+)"
LOADS = [
    re.compile(r"<(?:script|img|source|video|audio|iframe|embed)\b[^>]*?\bsrc\s*=\s*[\"']" + _URL, re.I),
    re.compile(r"<link\b[^>]*?\bhref\s*=\s*[\"']" + _URL, re.I),
    re.compile(r"\bfetch\(\s*[\"'`]" + _URL),
    re.compile(r"\burl\(\s*[\"']?" + _URL),
    re.compile(r"\bimport\b[^;\n]*?\bfrom\s*[\"']" + _URL),
    re.compile(r"\bimport\(\s*[\"']" + _URL),
    re.compile(r"\.src\s*=\s*[\"'`]" + _URL),
]


def network_loads(html: str) -> list[str]:
    """Addresses the page would fetch. Links and credits in plain text are not loads."""
    found: list[str] = []
    for pattern in LOADS:
        for url in pattern.findall(html):
            if url not in found:
                found.append(url)
    return found


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def new_project(root: Path, style_id: str, dest: Path) -> dict:
    style_dir = root / "styles" / style_id
    demo = style_dir / "demo/index.html"
    if not demo.is_file():
        raise ExplainerError(f"no style named {style_id}: run `video.py explainer styles <words>`")
    if dest.exists() and any(dest.iterdir()):
        raise ExplainerError(f"{dest} is not empty")
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(demo, dest / "index.html")
    meta = json.loads((style_dir / "style.json").read_text(encoding="utf-8"))
    credits = credit_lines((style_dir / "STYLE.md").read_text(encoding="utf-8"))
    record = {
        "style": style_id,
        "supports": meta.get("supports", []),
        "seconds": meta.get("duration"),
        "engine_commit": PIN_COMMIT,
        "demo_sha256": sha256(demo),
        "network_loads_in_demo": network_loads(demo.read_text(encoding="utf-8")),
    }
    (dest / "explainer.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    body = "\n".join(f"- {line}" for line in credits) or "- None listed by the style."
    (dest / "CREDITS.md").write_text(
        f"# Credits\n\nScene engine and style `{style_id}`: doorlessai/explainer-video "
        f"({UPSTREAM_LICENCE}), commit {PIN_COMMIT[:7]}.\n\nImages and data the style ships with. "
        f"Keep these with the film while it uses them, and drop a line when you replace the asset.\n\n{body}\n",
        encoding="utf-8",
    )
    (dest / "SOURCES.md").write_text(
        f"{SOURCES_TODO} replace this line with where every number, name and claim on screen comes from.\n\n"
        "One line per claim: what it says, the source (the user's words, a file in the repo, a link with its date), "
        "and whether the picture is real or an illustration. Mark every illustration on screen as one.\n",
        encoding="utf-8",
    )
    return record


def require_own_content(project: Path) -> dict:
    """Refuse to build while the scene is a demo as shipped or the sources note is still the stub."""
    record = json.loads((project / "explainer.json").read_text(encoding="utf-8"))
    if sha256(project / "index.html") == record["demo_sha256"]:
        raise ExplainerError(
            "index.html is the demo content as shipped: its names, numbers and narration are the style author's, "
            "not yours. Replace the story with your own, then build."
        )
    sources = project / "SOURCES.md"
    if not sources.is_file() or sources.read_text(encoding="utf-8").lstrip().startswith(SOURCES_TODO):
        raise ExplainerError("SOURCES.md still holds the stub line: write where each claim on screen comes from.")
    return record


def voice_fit(voice_seconds: float, film_seconds: float) -> list[str]:
    if voice_seconds + VOICE_TAIL > film_seconds:
        return [
            f"the voice runs {voice_seconds:.1f} s and the film is {film_seconds:.1f} s: "
            f"shorten the narration or lengthen the scenes (the voice needs {VOICE_TAIL} s of tail)"
        ]
    return []


def run_engine(args: list[str], cwd: Path, home: Path, **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(args, cwd=cwd, env=engine_env(home), **kwargs)


def setup_engine(home: Path) -> int:
    root = engine_root(home)
    if not (root / ".git").is_dir():
        root.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "-C", str(root), "init", "-q"], check=True)
        subprocess.run(["git", "-C", str(root), "remote", "add", "origin", PIN_REPO], check=True)
    subprocess.run(["git", "-C", str(root), "fetch", "-q", "--depth", "1", "origin", PIN_COMMIT], check=True)
    subprocess.run(["git", "-C", str(root), "checkout", "-q", "--detach", PIN_COMMIT], check=True)
    # Upstream's install scripts do not run: the lockfile pins the code, and nothing else is needed.
    subprocess.run(
        ["npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund", "--prefix", str(root)], check=True
    )
    python = home / "venv" / "bin" / "python"
    if not python.exists():
        raise ExplainerError("Run `video.py setup` first: the local voice and Chrome come from it.")
    subprocess.run(["uv", "pip", "install", "-q", "-p", str(python), "scipy", "numpy", "soundfile", "pillow"], check=True)
    return 0 if engine_commit(root) == PIN_COMMIT and engine_ready(root) else 1


def need_engine(home: Path) -> Path:
    root = engine_root(home)
    if not engine_ready(root):
        raise ExplainerError("The explainer engine is not installed. Run: video.py explainer setup")
    if engine_commit(root) != PIN_COMMIT:
        raise ExplainerError(f"The explainer engine is not at the pinned commit {PIN_COMMIT[:7]}: run video.py explainer setup")
    return root


def node_json(args: list[str], home: Path) -> dict:
    done = run_engine(["node", str(BUILD_SCRIPT), *args], cwd=BUILD_SCRIPT.parent, home=home, capture_output=True, text=True)
    sys.stderr.write(done.stderr)
    last = [line for line in done.stdout.splitlines() if line.startswith("{")]
    if not last:
        raise ExplainerError(f"the engine printed no result (exit {done.returncode}):\n{done.stdout[-800:]}")
    result = json.loads(last[-1])
    result["exit"] = done.returncode
    return result


def speak(narration: str, voice: str, speed: float, wav: Path, project: Path, home: Path) -> float:
    import video

    wav.parent.mkdir(parents=True, exist_ok=True)
    command = video.local_command(["tts", narration, "--voice", voice, "--speed", str(speed), "--output", str(wav)])
    done = video.run(command, cwd=project)
    if done.returncode or not wav.exists():
        raise ExplainerError("the local voice failed: run `video.py setup` and try again")
    return float(video.probe_file(wav)["format"]["duration"])


def build(project: Path, output: Path, aspect: str | None, voice: str, speed: float, fps: int) -> int:
    import video

    home = video.tools_home()
    import brief

    try:
        brief.require_confirmed(project)
    except brief.BriefError as error:
        raise ExplainerError(str(error)) from error
    root = need_engine(home)
    record = require_own_content(project)
    aspect = aspect or record["supports"][0]
    if aspect not in record["supports"]:
        raise ExplainerError(f"this style supports {', '.join(record['supports'])}, not {aspect}")
    html = project / "index.html"
    loads = network_loads(html.read_text(encoding="utf-8"))
    if loads:
        raise ExplainerError("the scene fetches from the network; vendor these into the project first:\n  " + "\n  ".join(loads))
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with video.one_heavy_job():
        seen = node_json(["inspect", str(root), str(html), "--aspects", ",".join(record["supports"])], home)
        if seen["exit"]:
            print(json.dumps(seen, indent=2), file=sys.stderr)
            print("inspect failed: fix what it lists, then build again", file=sys.stderr)
            return seen["exit"]
        with tempfile.TemporaryDirectory(dir=output.parent) as work:
            voice_wav = None
            if seen["narration"]:
                voice_wav = Path(work) / "voice.wav"
                seconds = speak(seen["narration"], voice, speed, voice_wav, project, home)
                misfit = voice_fit(seconds, seen["duration"])
                if misfit:
                    print("\n".join(misfit), file=sys.stderr)
                    return 1
            raw = Path(work) / "film.mp4"
            args = ["render", str(root), str(html), "--aspect", aspect, "--fps", str(fps), "--out", str(raw)]
            if voice_wav:
                args += ["--voice", str(voice_wav)]
            made = node_json(args, home)
            if made["exit"]:
                print(json.dumps(made, indent=2), file=sys.stderr)
                return made["exit"]
            shutil.move(str(raw), output)
    return video.verify(output, silent_ok=False)


def main(argv: list[str]) -> int:
    import argparse
    import video

    parser = argparse.ArgumentParser(prog="video.py explainer", description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("setup", help=f"install the pinned engine ({PIN_COMMIT[:7]}) and the audio packages it needs")
    find = sub.add_parser("styles", help="search the 132 styles by what they are for")
    find.add_argument("words", nargs="*")
    find.add_argument("--aspect", choices=["16:9", "9:16"])
    find.add_argument("--limit", type=int, default=10)
    make = sub.add_parser("new", help="start a project from a style's demo, with its credits")
    make.add_argument("style")
    make.add_argument("project", type=Path)
    film = sub.add_parser("build", help="inspect, speak locally, render, verify")
    film.add_argument("project", type=Path)
    film.add_argument("-o", "--output", type=Path, required=True)
    film.add_argument("--aspect", choices=["16:9", "9:16"])
    film.add_argument("--voice", default="am_michael")
    film.add_argument("--speed", type=float, default=1.0)
    film.add_argument("--fps", type=int, default=30)
    args = parser.parse_args(argv)
    home = video.tools_home()
    try:
        if args.command == "setup":
            with video.one_heavy_job():
                return setup_engine(home)
        root = need_engine(home)
        if args.command == "styles":
            for style in search_styles(read_styles(root), " ".join(args.words), args.aspect, args.limit):
                print(f"{style['id']}\t{style['seconds']}s\t{','.join(style['supports'])}\t{style['title']}: {style['tagline']}")
            return 0
        if args.command == "new":
            print(json.dumps(new_project(root, args.style, args.project.resolve()), indent=2))
            return 0
        return build(args.project.resolve(), args.output, args.aspect, args.voice, args.speed, args.fps)
    except ExplainerError as error:
        print(error, file=sys.stderr)
        return 2
