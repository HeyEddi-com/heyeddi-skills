"""Turn a capture into a finished app demo: a camera that zooms to each click, in a device frame.

    video.py appdemo <project> --clip <capture dir or file> -o out.mp4 [--frame phone|browser|none]
                     [--aspect 16:9|9:16|1:1] [--bg #0f172a] [--zoom 1.7] [--voice speech.wav] [--start 8 --end 32]

The brief must be confirmed first. The clip's length must be within 30% of the brief's seconds.
Needs numpy and Pillow (video.py setup installs them). The frame is drawn here, so no artwork is shipped.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

CANVAS = {"16:9": (1920, 1080), "9:16": (1080, 1920), "1:1": (1080, 1080)}
FRAMES = ("phone", "browser", "none")
CLICKS = ("click", "type", "swipe")
LEAD, HOLD, TAIL = 0.5, 0.9, 0.6  # seconds: zoom in before the click, stay after it, zoom out
LENGTH_TOLERANCE = 0.30
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")


class AppDemoError(Exception):
    pass


def smooth(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def weight(t: float, at: float) -> float:
    """How far the camera is zoomed toward a click at time `at`: 0 to 1, eased in and out."""
    if t < at - LEAD:
        return 0.0
    if t < at:
        return smooth((t - (at - LEAD)) / LEAD)
    if t <= at + HOLD:
        return 1.0
    return smooth(1 - (t - (at + HOLD)) / TAIL)


def camera(t: float, events: list[dict], width: int, height: int, zoom: float) -> tuple[float, float, float]:
    """(zoom, centre x, centre y) in clip pixels at time t. Overlapping clicks blend their centres."""
    points = [(weight(t, e["t"]), e["x"], e["y"]) for e in events if e.get("do") in CLICKS and e.get("x") is not None]
    total = sum(w for w, _, _ in points)
    if total <= 0:
        return 1.0, width / 2, height / 2
    z = 1 + (zoom - 1) * max(w for w, _, _ in points)
    cx = sum(w * x for w, x, _ in points) / total
    cy = sum(w * y for w, _, y in points) / total
    half_w, half_h = width / z / 2, height / z / 2
    return z, min(max(cx, half_w), width - half_w), min(max(cy, half_h), height - half_h)


def box(z: float, cx: float, cy: float, width: int, height: int) -> tuple[float, float, float, float]:
    half_w, half_h = width / z / 2, height / z / 2
    return cx - half_w, cy - half_h, cx + half_w, cy + half_h


def layout(canvas: tuple[int, int], clip: tuple[int, int], frame: str) -> dict:
    """Where the screen goes on the canvas: the largest clip-shaped rectangle that leaves room for the frame."""
    cw, ch = canvas
    margin = round(min(cw, ch) * 0.07)
    bezel = round(min(cw, ch) * 0.02) if frame == "phone" else 0
    bar = round(min(cw, ch) * 0.05) if frame == "browser" else 0
    room_w, room_h = cw - 2 * (margin + bezel), ch - 2 * (margin + bezel) - bar
    scale = min(room_w / clip[0], room_h / clip[1])
    sw, sh = round(clip[0] * scale) // 2 * 2, round(clip[1] * scale) // 2 * 2
    sx = (cw - sw) // 2
    sy = (ch - sh + bar) // 2
    radius = round(sw * 0.07) if frame == "phone" else (round(min(sw, sh) * 0.012) if frame == "browser" else round(min(sw, sh) * 0.02))
    return {"x": sx, "y": sy, "w": sw, "h": sh, "bezel": bezel, "bar": bar, "radius": radius}


def check_length(clip_seconds: float, brief_seconds: int) -> str | None:
    if abs(clip_seconds - brief_seconds) > brief_seconds * LENGTH_TOLERANCE:
        return (
            f"the clip is {clip_seconds:.1f} s and the confirmed brief says {brief_seconds} s "
            f"(allowed {brief_seconds * (1 - LENGTH_TOLERANCE):.0f} to {brief_seconds * (1 + LENGTH_TOLERANCE):.0f}). "
            "Trim or recapture the clip, or change `seconds` in BRIEF.md and confirm again."
        )
    return None


def hex_rgb(value: str) -> tuple[int, int, int]:
    if not HEX.match(value):
        raise AppDemoError(f"`{value}` is not a colour like #0f172a")
    return tuple(int(value[i : i + 2], 16) for i in (1, 3, 5))  # type: ignore[return-value]


def drawn(canvas: tuple[int, int], place: dict, frame: str, bg: tuple[int, int, int]):
    """The still part of every frame, and the rounded mask for the screen."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter

    cw, ch = canvas
    top = np.array(bg, dtype=np.float32)
    bottom = np.clip(top * 1.35 + 8, 0, 255)
    ramp = np.linspace(0, 1, ch, dtype=np.float32)[:, None, None]
    image = Image.fromarray((top + (bottom - top) * ramp).repeat(cw, axis=1).astype("uint8"), "RGB")
    x, y, w, h, b, bar = (place[k] for k in ("x", "y", "w", "h", "bezel", "bar"))
    outer = (x - b, y - b - bar, x + w + b, y + h + b)
    radius = place["radius"] + b
    shadow = Image.new("L", canvas, 0)
    ImageDraw.Draw(shadow).rounded_rectangle((outer[0], outer[1] + 24, outer[2], outer[3] + 24), radius, fill=150)
    image.paste(Image.new("RGB", canvas, (0, 0, 0)), (0, 0), shadow.filter(ImageFilter.GaussianBlur(28)))
    paint = ImageDraw.Draw(image)
    if frame == "phone":
        paint.rounded_rectangle(outer, radius, fill=(17, 24, 39), outline=(75, 85, 99), width=3)
        paint.rounded_rectangle((outer[2], y + h // 5, outer[2] + 5, y + h // 5 + h // 9), 3, fill=(55, 65, 81))
        paint.rounded_rectangle((outer[2], y + h // 3, outer[2] + 5, y + h // 3 + h // 6), 3, fill=(55, 65, 81))
    elif frame == "browser":
        paint.rounded_rectangle(outer, radius, fill=(31, 41, 55), outline=(75, 85, 99), width=2)
        cy = outer[1] + bar // 2
        for i, colour in enumerate(((239, 68, 68), (245, 158, 11), (34, 197, 94))):
            cx = outer[0] + bar // 2 + i * round(bar * 0.45)
            paint.ellipse((cx - bar // 8, cy - bar // 8, cx + bar // 8, cy + bar // 8), fill=colour)
        paint.rounded_rectangle((outer[0] + bar * 2, cy - bar // 3, outer[2] - bar, cy + bar // 3), bar // 3, fill=(55, 65, 81))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), place["radius"], fill=255)
    return image, mask


def probe(path: Path) -> dict:
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-show_entries",
         "format=duration", "-of", "json", str(path)], capture_output=True, text=True, check=True,
    ).stdout
    data = json.loads(out)
    return {"w": data["streams"][0]["width"], "h": data["streams"][0]["height"], "seconds": float(data["format"]["duration"])}


def find_clip(source: Path) -> tuple[Path, list[dict]]:
    clip = source
    if source.is_dir():
        found = [p for p in (source / "capture.mp4", source / "capture.webm") if p.exists()]
        if not found:
            raise AppDemoError(f"no capture.mp4 or capture.webm in {source}")
        clip = found[0]
    if not clip.exists():
        raise AppDemoError(f"{clip} does not exist")
    events_file = clip.with_name("events.json")
    events = json.loads(events_file.read_text(encoding="utf-8")) if events_file.exists() else []
    return clip, events


def trim_events(events: list[dict], start: float, end: float | None) -> list[dict]:
    """Keep the events inside the cut and move them to the cut's own clock."""
    return [{**e, "t": round(e["t"] - start, 2)} for e in events if e["t"] >= start and (end is None or e["t"] <= end)]


def compose(clip: Path, events: list[dict], output: Path, aspect: str, frame: str, bg: str, zoom: float, fps: int, voice: Path | None, start: float = 0.0, end: float | None = None) -> int:
    import numpy as np
    from PIL import Image

    info = probe(clip)
    canvas = CANVAS[aspect]
    place = layout(canvas, (info["w"], info["h"]), frame)
    base, mask = drawn(canvas, place, frame, hex_rgb(bg))
    output.parent.mkdir(parents=True, exist_ok=True)
    reader = subprocess.Popen(
        ["ffmpeg", "-v", "error", *(["-ss", str(start)] if start else []), *(["-to", str(end)] if end else []), "-i", str(clip), "-vf", f"fps={fps}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
        stdout=subprocess.PIPE,
    )
    command = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{canvas[0]}x{canvas[1]}", "-r", str(fps), "-i", "-"]
    if voice:
        command += ["-i", str(voice), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,apad", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    command += ["-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output)]
    writer = subprocess.Popen(command, stdin=subprocess.PIPE)
    size = info["w"] * info["h"] * 3
    count = 0
    try:
        while True:
            raw = reader.stdout.read(size)
            if len(raw) < size:
                break
            source = Image.frombuffer("RGB", (info["w"], info["h"]), raw, "raw", "RGB", 0, 1)
            z, cx, cy = camera(count / fps, events, info["w"], info["h"], zoom)
            view = source.resize((place["w"], place["h"]), Image.BICUBIC, box=box(z, cx, cy, info["w"], info["h"]))
            picture = base.copy()
            picture.paste(view, (place["x"], place["y"]), mask)
            writer.stdin.write(np.asarray(picture).tobytes())
            count += 1
        reader.stdout.close()
        writer.stdin.close()
        if reader.wait() or writer.wait() or not count:
            raise AppDemoError("ffmpeg failed while reading the clip or writing the demo")
    except BrokenPipeError as error:
        raise AppDemoError("ffmpeg stopped while the demo was being written (bad arguments or a full disk)") from error
    finally:
        for process in (reader, writer):
            if process.poll() is None:
                process.kill()
                process.wait()
    return count


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="video.py appdemo", description=__doc__.splitlines()[0])
    parser.add_argument("project", type=Path)
    parser.add_argument("--clip", type=Path, required=True, help="a capture folder (capture.mp4 or .webm with events.json) or a clip file")
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--frame", choices=FRAMES, help="default: phone for a portrait clip, browser for a landscape one")
    parser.add_argument("--aspect", choices=sorted(CANVAS), help="default: the first aspect in the brief")
    parser.add_argument("--bg", default="#0f172a")
    parser.add_argument("--zoom", type=float, default=1.7)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--voice", type=Path)
    parser.add_argument("--start", type=float, default=0.0, help="cut: seconds to skip at the start")
    parser.add_argument("--end", type=float, help="cut: second where the clip ends")
    args = parser.parse_args(argv)
    import brief
    import video

    try:
        values = brief.require_confirmed(args.project.resolve())
        aspects = re.split(r"[,\s]+", values["aspect"].strip())
        aspect = args.aspect or aspects[0]
        if aspect not in aspects:
            raise AppDemoError(f"the brief asks for {', '.join(aspects)}, not {aspect}")
        if not 1.0 <= args.zoom <= 3.0:
            raise AppDemoError("--zoom must be between 1 and 3")
        clip, events = find_clip(args.clip.resolve())
        info = probe(clip)
        end = min(args.end or info["seconds"], info["seconds"])
        if args.start < 0 or args.start >= end:
            raise AppDemoError("--start must be before --end and inside the clip")
        late = check_length(end - args.start, int(values["seconds"]))
        if late:
            raise AppDemoError(late)
        frame = args.frame or ("phone" if info["h"] > info["w"] else "browser")
        if args.voice and not args.voice.exists():
            raise AppDemoError(f"{args.voice} does not exist")
        events = trim_events(events, args.start, args.end)
        frames = compose(clip, events, args.output.resolve(), aspect, frame, args.bg, args.zoom, args.fps, args.voice, args.start, args.end)
    except (brief.BriefError, AppDemoError) as error:
        print(error, file=sys.stderr)
        return 1
    print(json.dumps({"frames": frames, "aspect": aspect, "frame": frame, "clicks": sum(1 for e in events if e.get("do") in CLICKS)}))
    return video.verify(args.output.resolve(), silent_ok=args.voice is None)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
