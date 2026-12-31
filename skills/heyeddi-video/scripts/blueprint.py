#!/usr/bin/env python3
"""Blueprint: a short request becomes a complete, written description before anything is drawn.

A request such as "a poster for the launch" leaves out the light, the framing, the palette and the words.
A blueprint is one JSON file that states all of them. You fill it from the person's words, the brand files
and your own design choices; this script checks that nothing is left open, locks the result with its seed,
shows which fields a later version changed, and turns it into a spec for `images.py make` or a prompt for
an image or video model. The same blueprint and seed give the same picture.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

# field path -> what goes there. Order is the order of the prompt.
TEXT_FIELDS = {
    "ask": "The person's request, word for word.",
    "purpose": "Where it is used, who sees it and for how long.",
    "short_description": "The whole picture in one sentence.",
    "setting": "Where the subject is: place, surface, background.",
    "composition": "Where things sit in the frame and where the empty space is.",
    "lighting.conditions": "Kind of light: soft daylight, studio key light, neon at night.",
    "lighting.direction": "Where the light comes from: upper left, behind, above.",
    "lighting.shadows": "Long and soft, hard and short, or none.",
    "camera.angle": "Eye level, low, top-down, three-quarter.",
    "camera.lens": "Wide, 50mm, telephoto, macro.",
    "camera.depth_of_field": "Shallow, deep.",
    "style.medium": "Photography, flat vector, ink drawing, 3D render, typography.",
    "style.look": "The named look: editorial, risograph, product catalogue.",
    "mood": "The feeling, in a few words.",
}
OTHER_FIELDS = {
    "medium": "still or video.",
    "subject": "List of things in the picture: each has description and position (words, or [x, y, w, h] from 0 to 1).",
    "palette": "2 to 6 colours as #rrggbb, from the brand files when they exist.",
    "text": "Words on the picture: each has text and role (headline, support or label). Empty list for none.",
    "avoid": "List of things that must not appear.",
    "size": "WxH in pixels.",
    "seed": "A whole number. Same blueprint and seed, same picture.",
    "engine.use": "kind:<name> for images.py make, custom, ink, or model.",
    "engine.params": "Parameters for that engine (for a kind: the --set values).",
    "seconds": "Video only: total length.",
    "shots": "Video only: list of shots, each with description, seconds, camera_move and action. The look above holds for every shot.",
}
ROLES = {"headline": 8, "support": 12, "label": 6}  # most words per role
ENGINES = ("custom", "ink", "model")
MAX_WORDS = 30  # a field says one thing; a pile of adjectives does not steer a render
TODO = "TODO"
NONE = "none"  # a deliberate "does not apply", for example the camera of a typographic poster


def get(data: dict, path: str):
    for key in path.split("."):
        data = data.get(key) if isinstance(data, dict) else None
    return data


def stub(ask: str, medium: str) -> dict:
    data: dict = {"ask": ask, "medium": medium}
    for path in list(TEXT_FIELDS)[1:]:
        node = data
        *parents, leaf = path.split(".")
        for key in parents:
            node = node.setdefault(key, {})
        node[leaf] = TODO
    data |= {"subject": [{"description": TODO, "position": TODO}], "palette": [], "text": [], "avoid": [], "size": "1600x900", "seed": 1, "engine": {"use": TODO, "params": {}}}
    if medium == "video":
        data |= {"seconds": 0, "shots": [{"description": TODO, "seconds": 0, "camera_move": TODO, "action": TODO}]}
    return data


def _open(value) -> bool:
    return not isinstance(value, str) or not value.strip() or value.strip() == TODO


def problems(data: dict) -> list[str]:
    """Every reason the blueprint cannot be rendered yet. Empty list means complete."""
    found = []
    for path in TEXT_FIELDS:
        value = get(data, path)
        if _open(value):
            found.append(f"{path}: empty. {TEXT_FIELDS[path]} Write '{NONE}' when it does not apply.")
        elif path != "ask" and len(value.split()) > MAX_WORDS:
            found.append(f"{path}: {len(value.split())} words, the limit is {MAX_WORDS} words. Say one thing.")
    if data.get("medium") not in ("still", "video"):
        found.append("medium: must be still or video")
    subject = data.get("subject")
    if not isinstance(subject, list) or not subject:
        found.append("subject: needs at least one entry with description and position")
    for i, item in enumerate(subject if isinstance(subject, list) else []):
        if not isinstance(item, dict) or _open(item.get("description")):
            found.append(f"subject[{i}].description: empty")
        position = item.get("position") if isinstance(item, dict) else None
        box = isinstance(position, list) and len(position) == 4 and all(isinstance(v, (int, float)) and 0 <= v <= 1 for v in position)
        if _open(position) and not box:
            found.append(f"subject[{i}].position: words such as 'left third', or [x, y, w, h] with each value from 0 to 1")
    palette = data.get("palette")
    if not isinstance(palette, list) or not 2 <= len(palette) <= 6 or not all(isinstance(c, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", c) for c in palette):
        found.append("palette: 2 to 6 colours, each #rrggbb")
    text = data.get("text")
    if not isinstance(text, list):
        found.append("text: a list (empty for no words on the picture)")
    else:
        for i, item in enumerate(text):
            role = item.get("role") if isinstance(item, dict) else None
            if role not in ROLES:
                found.append(f"text[{i}].role: one of {', '.join(ROLES)}")
            elif _open(item.get("text")):
                found.append(f"text[{i}].text: empty")
            elif len(item["text"].split()) > ROLES[role]:
                found.append(f"text[{i}]: a {role} has at most {ROLES[role]} words, this has {len(item['text'].split())}. Shorten the words; do not shrink the type.")
        if sum(1 for item in text if isinstance(item, dict) and item.get("role") == "headline") > 1:
            found.append("text: only one headline")
    if not isinstance(data.get("avoid"), list):
        found.append("avoid: a list (empty for nothing)")
    if not re.fullmatch(r"\d{2,5}x\d{2,5}", str(data.get("size", ""))):
        found.append("size: WxH in pixels, for example 1600x900")
    if not isinstance(data.get("seed"), int) or isinstance(data.get("seed"), bool):
        found.append("seed: a whole number")
    use = get(data, "engine.use")
    if not isinstance(use, str) or not (use in ENGINES or re.fullmatch(r"kind:[a-z0-9]+", use)):
        found.append(f"engine.use: kind:<name> (images.py kinds), or one of {', '.join(ENGINES)}")
    if not isinstance(get(data, "engine.params"), dict):
        found.append("engine.params: an object (empty when the engine takes none)")
    if data.get("medium") == "video":
        found += _shot_problems(data)
    return found


def _shot_problems(data: dict) -> list[str]:
    shots = data.get("shots")
    if not isinstance(shots, list) or not shots:
        return ["shots: a video needs at least one shot with description, seconds, camera_move and action"]
    found = []
    for i, shot in enumerate(shots):
        for key in ("description", "camera_move", "action"):
            if not isinstance(shot, dict) or _open(shot.get(key)):
                found.append(f"shots[{i}].{key}: empty")
        seconds = shot.get("seconds") if isinstance(shot, dict) else None
        if not isinstance(seconds, (int, float)) or isinstance(seconds, bool) or seconds <= 0:
            found.append(f"shots[{i}].seconds: a number above 0")
    total = sum(s.get("seconds", 0) for s in shots if isinstance(s, dict) and isinstance(s.get("seconds"), (int, float)))
    if not found and total != data.get("seconds"):
        found.append(f"seconds: the shots add up to {total:g} s, the video is set to {data.get('seconds')} s. Make them equal.")
    return found


def digest(data: dict) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def _flat(value, prefix: str = "") -> dict[str, str]:
    if isinstance(value, dict) and value:
        out: dict[str, str] = {}
        for key, child in value.items():
            out |= _flat(child, f"{prefix}.{key}" if prefix else key)
        return out
    return {prefix: json.dumps(value, sort_keys=True)}


def changed(old: dict, new: dict) -> list[str]:
    a, b = _flat(old), _flat(new)
    return sorted(path for path in a.keys() | b.keys() if a.get(path) != b.get(path))


def _said(value) -> bool:
    return isinstance(value, str) and value.strip().lower() not in ("", NONE, TODO.lower())


def prompt(data: dict) -> str:
    """One line per part, in a fixed order, built only from the blueprint. For an image or video model the person chose."""
    def joined(prefix: str, keys: tuple[str, ...]) -> str:
        return ", ".join(v for v in (get(data, f"{prefix}.{k}") for k in keys) if _said(v))

    subject = "; ".join(f"{s['description']} ({s['position'] if isinstance(s['position'], str) else 'box ' + json.dumps(s['position'])})" for s in data["subject"])
    lines = [
        ("", data["short_description"]),
        ("Purpose", data["purpose"]),
        ("Subject", subject),
        ("Setting", data["setting"]),
        ("Composition", data["composition"]),
        ("Lighting", joined("lighting", ("conditions", "direction", "shadows"))),
        ("Camera", joined("camera", ("angle", "lens", "depth_of_field"))),
        ("Style", joined("style", ("medium", "look"))),
        ("Mood", data["mood"]),
        ("Palette", ", ".join(data["palette"])),
        ("Text on the image", "; ".join(f'"{t["text"]}" ({t["role"]})' for t in data["text"]) or "no text"),
        ("Avoid", "; ".join(data["avoid"])),
    ]
    out = [f"{label}: {value}" if label else value for label, value in lines if _said(value)]
    for i, shot in enumerate(data.get("shots") or [], 1):
        out.append(f"Shot {i} ({shot['seconds']:g} s): {shot['description']}. Camera: {shot['camera_move']}. Action: {shot['action']}.")
    return "\n".join(out)


def load(path: Path) -> dict:
    try:
        data = json.loads(path.read_text())
    except (OSError, json.JSONDecodeError) as error:
        raise SystemExit(f"{path}: {error}") from error
    if not isinstance(data, dict):
        raise SystemExit(f"{path}: a blueprint is one JSON object")
    return data


def lock_file(path: Path) -> Path:
    return path.with_name(path.stem + ".lock.json")


def check(path: Path) -> int:
    data = load(path)
    found = problems(data)
    lock = lock_file(path)
    if lock.exists() and json.loads(lock.read_text()).get("sha256") != digest(data):
        found.append(f"changed since it was locked ({lock.name}). Run `diff` against the locked copy, then `lock` again.")
    for line in found:
        print(f"- {line}")
    print(f"{path}: {len(found)} open" if found else f"{path}: complete" + (", locked" if lock.exists() else ", not locked yet"))
    return 1 if found else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="blueprint.py", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("fields", help="every field and what goes in it")
    nw = sub.add_parser("new", help="write a blueprint with the request and every other field open")
    nw.add_argument("file", type=Path)
    nw.add_argument("--ask", required=True, help="the person's request, word for word")
    nw.add_argument("--medium", choices=["still", "video"], default="still")
    for name, text in (("check", "list what is still open; exit 1 until complete"), ("lock", "freeze a complete blueprint with its seed"), ("prompt", "the blueprint as a prompt for an image or video model"), ("spec", "the blueprint as a spec file for images.py make --spec")):
        sub.add_parser(name, help=text).add_argument("file", type=Path)
    df = sub.add_parser("diff", help="fields that differ between two blueprints")
    df.add_argument("old", type=Path)
    df.add_argument("new", type=Path)
    df.add_argument("--check", action="store_true", help="exit 1 when more than one top-level field changed: refine one thing at a time")
    args = parser.parse_args(argv)

    if args.command == "fields":
        for path, text in (TEXT_FIELDS | OTHER_FIELDS).items():
            print(f"{path}: {text}")
        return 0
    if args.command == "new":
        if args.file.exists():
            raise SystemExit(f"{args.file} exists. Edit it, or pick another name.")
        args.file.parent.mkdir(parents=True, exist_ok=True)
        args.file.write_text(json.dumps(stub(args.ask, args.medium), indent=2) + "\n")
        print(f"wrote {args.file}. Fill every {TODO} (blueprint.py fields), then: blueprint.py check {args.file}")
        return 0
    if args.command == "diff":
        paths = changed(load(args.old), load(args.new))
        groups = sorted({p.split(".")[0] for p in paths})
        for path in paths:
            print(f"- {path}")
        print(f"{len(paths)} field(s) changed in {len(groups)} group(s): {', '.join(groups) or 'nothing'}")
        if args.check and len(groups) > 1:
            print("More than one thing changed. Change one group, render, look, then change the next: otherwise you cannot tell which change did what.")
            return 1
        return 0
    if args.command == "check":
        return check(args.file)
    data = load(args.file)
    found = problems(data)
    if found:
        for line in found:
            print(f"- {line}")
        print(f"{args.file}: {len(found)} open. Fill them before `{args.command}`.")
        return 1
    if args.command == "lock":
        lock_file(args.file).write_text(json.dumps({"sha256": digest(data), "seed": data["seed"], "engine": data["engine"]["use"]}, indent=2) + "\n")
        print(f"locked {args.file} (seed {data['seed']}). Render the final from this file; keep it next to the output.")
        return 0
    if args.command == "prompt":
        print(prompt(data))
        return 0
    use = data["engine"]["use"]
    if not use.startswith("kind:"):
        raise SystemExit(f"engine.use is {use!r}: only a kind:<name> blueprint becomes an images.py spec. Use `prompt` for a model, or draw it from the blueprint.")
    print(json.dumps({"kind": use.split(":", 1)[1], "size": data["size"]} | data["engine"]["params"], indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
