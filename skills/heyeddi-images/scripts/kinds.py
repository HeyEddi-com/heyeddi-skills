"""Image kinds, palettes, fonts and the page builder for heyeddi-images.

Pure data and string work: no browser, no network. `images.py` renders what this builds.
"""
from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path
from string import Template

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"

# Pinned so a render today and next year use the same glyphs and the same three.js.
NPM_PACKAGES = {
    "@fontsource-variable/inter": "5.2.8",
    "@fontsource-variable/fraunces": "5.2.9",
    "@fontsource-variable/space-grotesk": "5.2.10",
    "@fontsource/instrument-serif": "5.2.8",
    "@fontsource/jetbrains-mono": "5.2.8",
    "three": "0.184.0",
}

# name -> (npm package, [(file, weight, style)], css family)
FONTS: dict[str, tuple[str, list[tuple[str, str, str]], str]] = {
    "inter": ("@fontsource-variable/inter", [("inter-latin-wght-normal.woff2", "100 900", "normal")], "Inter"),
    "fraunces": ("@fontsource-variable/fraunces", [("fraunces-latin-wght-normal.woff2", "100 900", "normal")], "Fraunces"),
    "space-grotesk": ("@fontsource-variable/space-grotesk", [("space-grotesk-latin-wght-normal.woff2", "300 700", "normal")], "Space Grotesk"),
    "instrument-serif": (
        "@fontsource/instrument-serif",
        [("instrument-serif-latin-400-normal.woff2", "400", "normal"), ("instrument-serif-latin-400-italic.woff2", "400", "italic")],
        "Instrument Serif",
    ),
    "jetbrains-mono": (
        "@fontsource/jetbrains-mono",
        [("jetbrains-mono-latin-400-normal.woff2", "400", "normal"), ("jetbrains-mono-latin-700-normal.woff2", "700", "normal")],
        "JetBrains Mono",
    ),
}

# All fonts here are SIL OFL 1.1; three.js is MIT. Recorded because the skill ships none of them itself.
LICENCES = {name: "SIL OFL 1.1" for name in FONTS} | {"three": "MIT"}

PALETTES: dict[str, dict[str, str]] = {
    "ember": {"bg": "#0b0b10", "ink": "#fff7ee", "muted": "#ffe9d6", "a1": "#ff7a45", "a2": "#5b3cff", "a3": "#ffc15e"},
    "ocean": {"bg": "#06121c", "ink": "#eaf7ff", "muted": "#b9dcef", "a1": "#18b7c9", "a2": "#2a5bff", "a3": "#7df0d3"},
    "paper": {"bg": "#f4efe6", "ink": "#1a1714", "muted": "#5c544a", "a1": "#d9480f", "a2": "#1c4e80", "a3": "#e8a33d"},
    "forest": {"bg": "#0a1510", "ink": "#eef6ea", "muted": "#bcd3b4", "a1": "#4cc38a", "a2": "#b6e24a", "a3": "#e9c46a"},
    "rose": {"bg": "#14080f", "ink": "#fff0f5", "muted": "#f3c7d8", "a1": "#ff4d8d", "a2": "#8a3cff", "a3": "#ffb86b"},
}

# kind -> default size, default params. Params are the whole interface: the agent sets a few, the template does the rest.
KINDS: dict[str, dict] = {
    "poster": {
        "about": "Big headline over a soft light field with film grain.",
        "size": (1600, 900),
        "params": {"title": "Made by code.", "subtitle": "Rendered locally. No model, no tokens.", "palette": "ember", "display": "fraunces", "text": "inter", "grain": "0.4"},
    },
    "card": {
        "about": "Social or link-preview card: eyebrow, title, footer line, accent bar.",
        "size": (1200, 630),
        "params": {"eyebrow": "HeyEddi", "title": "Images drawn by code", "footer": "heyeddi.com", "palette": "ocean", "display": "space-grotesk", "text": "inter", "grain": "0.25"},
    },
    "backdrop": {
        "about": "Mesh gradient with grain and no text: a background, a wallpaper, a hero.",
        "size": (1920, 1080),
        "params": {"palette": "rose", "seed": "11", "grain": "0.5", "blobs": "5"},
    },
    "chart": {
        "about": "Bar or line chart from your numbers. Axis, labels and values are exactly your data.",
        "size": (1600, 900),
        "params": {
            "title": "Signups per week",
            "type": "bar",
            "palette": "paper",
            "display": "fraunces",
            "text": "inter",
            "data": '[{"label":"W1","value":12},{"label":"W2","value":19},{"label":"W3","value":15},{"label":"W4","value":27},{"label":"W5","value":34}]',
            "unit": "",
        },
    },
    "icon": {
        "about": "App icon: squircle, depth, one glyph (a letter or a built-in shape: ring, spark, bolt, grid).",
        "size": (1024, 1024),
        "params": {"glyph": "E", "palette": "ember", "display": "space-grotesk"},
    },
}

# Token cost, measured from sizes. A token is about 3.5 characters of code. A viewed render costs about 1.6k.
CHARS_PER_TOKEN = 3.5
VIEW_TOKENS = 1600
MAKE_OVERHEAD_TOKENS = 300      # the command, its output and one look at the result
CUSTOM_BUDGET_TOKENS = 4000     # above this, tell the user before building custom code


def estimate_tokens(chars: int, views: int = 2, rewrites: float = 1.0) -> int:
    return int(chars / CHARS_PER_TOKEN * rewrites) + views * VIEW_TOKENS


PARAM_RE = re.compile(r"^[a-z][a-z0-9_]*$")


def parse_size(text: str) -> tuple[int, int]:
    match = re.fullmatch(r"(\d{2,5})x(\d{2,5})", text.strip().lower())
    if not match:
        raise ValueError(f"size must look like 1600x900, got {text!r}")
    width, height = int(match[1]), int(match[2])
    if width > 8000 or height > 8000:
        raise ValueError("size above 8000 px a side is refused: a screenshot that large will not render")
    return width, height


def resolve_params(kind: str, overrides: dict[str, str]) -> dict[str, str]:
    if kind not in KINDS:
        raise ValueError(f"unknown kind {kind!r}; kinds: {', '.join(KINDS)}")
    params = dict(KINDS[kind]["params"])
    unknown = sorted(set(overrides) - set(params))
    if unknown:
        raise ValueError(f"{kind} has no parameter {', '.join(unknown)}; it takes: {', '.join(params)}")
    params.update({key: str(value) for key, value in overrides.items()})
    if params.get("palette") and params["palette"] not in PALETTES:
        raise ValueError(f"unknown palette {params['palette']!r}; palettes: {', '.join(PALETTES)}")
    for key in ("display", "text"):
        if key in params and params[key] not in FONTS:
            raise ValueError(f"unknown font {params[key]!r}; fonts: {', '.join(FONTS)}")
    for key in ("nodes", "edges", "data"):
        if key in params:
            try:
                json.loads(params[key])
            except json.JSONDecodeError as error:
                raise ValueError(f"{key} must be JSON: {error}") from error
    return params


def font_faces(names: list[str]) -> str:
    rules = []
    for name in dict.fromkeys(names):
        _, files, family = FONTS[name]
        for filename, weight, style in files:
            rules.append(
                f"@font-face{{font-family:'{family}';src:url(fonts/{filename}) format('woff2');font-weight:{weight};font-style:{style}}}"
            )
    return "\n".join(rules)


def css_vars(params: dict[str, str]) -> str:
    palette = PALETTES.get(params.get("palette", ""), {})
    pairs = {f"--{key}": value for key, value in palette.items()}
    if "display" in params:
        pairs["--display"] = f"'{FONTS[params['display']][2]}', sans-serif"
    if "text" in params:
        pairs["--text"] = f"'{FONTS[params['text']][2]}', sans-serif"
    return ":root{" + ";".join(f"{key}:{value}" for key, value in pairs.items()) + "}"


def build_page(kind: str, params: dict[str, str], size: tuple[int, int], transparent: bool) -> str:
    width, height = size
    template = Template((TEMPLATES / f"{kind}.html").read_text())
    values = {key: html.escape(value, quote=True) for key, value in params.items()}
    # JSON params go in raw: they are parsed by the page, never inserted as markup.
    for key in ("nodes", "edges", "data"):
        if key in params:
            values[key] = json.dumps(json.loads(params[key])).replace("</", "<\\/")
    fonts = [params[key] for key in ("display", "text") if key in params]
    values.update(
        w=str(width),
        h=str(height),
        base_css=f"{font_faces(fonts)}\n{css_vars(params)}",
        base_bg="transparent" if transparent else "var(--bg, #000)",
        js_params=json.dumps(params).replace("</", "<\\/"),
    )
    return template.safe_substitute(values)


def vendor(project: Path, kind: str, params: dict[str, str], modules: Path) -> list[str]:
    """Copy the fonts (and three.js) a page uses into the project. Returns what was copied."""
    copied: list[str] = []
    fonts = [params[key] for key in ("display", "text") if key in params]
    for name in dict.fromkeys(fonts):
        package, files, _ = FONTS[name]
        (project / "fonts").mkdir(exist_ok=True)
        for filename, _, _ in files:
            source = modules / "node_modules" / package / "files" / filename
            if not source.exists():
                raise FileNotFoundError(f"{source} is missing: run `python3 images.py setup`")
            shutil.copy2(source, project / "fonts" / filename)
        copied.append(name)
    if kind == "scene3d":
        (project / "vendor").mkdir(exist_ok=True)
        for filename in ("three.module.js", "three.core.js"):
            source = modules / "node_modules" / "three" / "build" / filename
            if not source.exists():
                raise FileNotFoundError(f"{source} is missing: run `python3 images.py setup`")
            shutil.copy2(source, project / "vendor" / filename)
        copied.append("three")
    return copied
