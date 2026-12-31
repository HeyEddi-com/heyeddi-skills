"""Image kinds, palettes, fonts and the page builder for heyeddi-images.

Pure data and string work: no browser, no network. `images.py` renders what this builds.
"""
from __future__ import annotations

import html
import json
import math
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

# Letter-spacing that suits each display face. Tight on a heavy serif, loose on a light one.
TRACKING = {"inter": "-.02em", "fraunces": "-.03em", "space-grotesk": "-.025em", "instrument-serif": "-.004em", "jetbrains-mono": "-.01em"}

# All fonts here are SIL OFL 1.1; three.js is MIT. Recorded because the skill ships none of them itself.
LICENCES = {name: "SIL OFL 1.1" for name in FONTS} | {"three": "MIT"}

PALETTES: dict[str, dict[str, str]] = {
    "ember": {"bg": "#0b0b10", "ink": "#fff7ee", "muted": "#ffe9d6", "a1": "#ff7a45", "a2": "#5b3cff", "a3": "#ffc15e"},
    "ocean": {"bg": "#06121c", "ink": "#eaf7ff", "muted": "#b9dcef", "a1": "#18b7c9", "a2": "#2a5bff", "a3": "#7df0d3"},
    "paper": {"bg": "#f4efe6", "ink": "#1a1714", "muted": "#5c544a", "a1": "#d9480f", "a2": "#1c4e80", "a3": "#e8a33d"},
    "forest": {"bg": "#0a1510", "ink": "#eef6ea", "muted": "#bcd3b4", "a1": "#4cc38a", "a2": "#b6e24a", "a3": "#e9c46a"},
    "rose": {"bg": "#14080f", "ink": "#fff0f5", "muted": "#f3c7d8", "a1": "#ff4d8d", "a2": "#8a3cff", "a3": "#ffb86b"},
}

# ---------- colour: palettes generated in OKLCH so lightness, not luck, decides contrast ----------
SCHEMES = {"mono": (0, 0), "analogous": (35, -35), "complementary": (180, 25), "split": (150, 210), "triadic": (120, 240)}
ROLES = {  # lightness L and chroma C per role, by mode
    "dark": {"bg": (0.16, 0.03), "ink": (0.97, 0.01), "muted": (0.84, 0.02), "a1": (0.74, 0.17), "a2": (0.58, 0.20), "a3": (0.86, 0.13)},
    "light": {"bg": (0.965, 0.012), "ink": (0.20, 0.02), "muted": (0.42, 0.02), "a1": (0.62, 0.19), "a2": (0.45, 0.15), "a3": (0.72, 0.15)},
}


def _srgb(l: float, c: float, hue: float) -> tuple[float, float, float]:
    a, b = c * math.cos(math.radians(hue)), c * math.sin(math.radians(hue))
    l_, m_, s_ = l + 0.3963377774 * a + 0.2158037573 * b, l - 0.1055613458 * a - 0.0638541728 * b, l - 0.0894841775 * a - 1.2914855480 * b
    lc, mc, sc = l_**3, m_**3, s_**3
    rgb = (4.0767416621 * lc - 3.3077115913 * mc + 0.2309699292 * sc, -1.2684380046 * lc + 2.6097574011 * mc - 0.3413193965 * sc, -0.0041960863 * lc - 0.7034186147 * mc + 1.7076147010 * sc)
    return rgb


def oklch_hex(l: float, c: float, hue: float) -> str:
    """OKLCH to #rrggbb. Chroma is reduced until the colour fits sRGB, so lightness never changes."""
    while c > 0 and not all(-1e-4 <= v <= 1 + 1e-4 for v in _srgb(l, c, hue)):
        c -= 0.005
    channels = [min(1.0, max(0.0, v)) for v in _srgb(l, max(c, 0), hue)]
    encode = lambda v: 12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
    return "#" + "".join(f"{round(encode(v) * 255):02x}" for v in channels)


def generated_palette(spec: str) -> dict[str, str]:
    """`hue:250:triadic:dark` -> palette. Hue 0-360, scheme from SCHEMES (default analogous), mode dark or light (default dark)."""
    parts = spec.split(":")[1:]
    try:
        hue = float(parts[0]) % 360
    except (IndexError, ValueError):
        raise ValueError(f"palette {spec!r} must look like hue:250 or hue:250:triadic:light") from None
    scheme = parts[1] if len(parts) > 1 and parts[1] else "analogous"
    mode = parts[2] if len(parts) > 2 else "dark"
    if scheme not in SCHEMES or mode not in ROLES:
        raise ValueError(f"scheme is one of {', '.join(SCHEMES)}; mode is dark or light")
    offsets = {"a1": 0, "a2": SCHEMES[scheme][0], "a3": SCHEMES[scheme][1], "bg": 0, "ink": 0, "muted": 0}
    return {role: oklch_hex(lc[0], lc[1], hue + offsets[role]) for role, lc in ROLES[mode].items()}


def palette_colors(name: str) -> dict[str, str]:
    if name.startswith("hue:"):
        return generated_palette(name)
    if name not in PALETTES:
        raise ValueError(f"unknown palette {name!r}; palettes: {', '.join(PALETTES)}, or hue:250[:scheme[:dark|light]] with schemes {', '.join(SCHEMES)}")
    return PALETTES[name]


# Golden ratio: every type size is a step of phi on one base unit; spacing and margin follow the same steps.
PHI = 1.618034
GOLDEN_CSS = (
    ":root{--phi:1.618034;--S:min(${w}px,${h}px);--s0:calc(${h}px*.038);--s1:calc(var(--s0)*1.618034);--s2:calc(var(--s0)*2.618034);"
    "--s3:calc(var(--s0)*4.236068);--s4:calc(var(--s0)*6.854102);--s5:calc(var(--s0)*11.09017);--m:calc(var(--S)*.0902);--gold:38.2%}"
)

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
    "diagram": {
        "about": "Boxes and arrows laid out in columns and rows. Every label comes from you.",
        "size": (1600, 900),
        "params": {
            "title": "How a request flows",
            "palette": "paper",
            "display": "space-grotesk",
            "text": "inter",
            "nodes": '[{"id":"a","label":"Request","col":0,"row":1},{"id":"b","label":"Router","col":1,"row":1},{"id":"c","label":"Cache","col":2,"row":0},{"id":"d","label":"Database","col":2,"row":2},{"id":"e","label":"Response","col":3,"row":1}]',
            "edges": '[{"from":"a","to":"b"},{"from":"b","to":"c","label":"hit"},{"from":"b","to":"d","label":"miss"},{"from":"c","to":"e"},{"from":"d","to":"e"}]',
        },
    },
    "shader": {
        "about": "Generative art from a fragment shader on the GPU: aurora, plasma or marble. No text.",
        "size": (1920, 1080),
        "params": {"style": "aurora", "palette": "ocean", "seed": "3", "grain": "0.35"},
    },
    "scene3d": {
        "about": "A lit 3D object with glossy material and soft shadow (three.js): knot, sphere, ico, torus.",
        "size": (1600, 900),
        "params": {"shape": "knot", "palette": "ember", "seed": "5", "title": "", "display": "fraunces", "text": "inter"},
    },
    "stat": {
        "about": "One big number with a label and a source line. The number is yours, never made up.",
        "size": (1600, 900),
        "params": {"value": "3.2x", "label": "Faster renders", "note": "Measured on one laptop, 1600x900 poster.", "palette": "paper", "display": "fraunces", "text": "inter"},
    },
    "quote": {
        "about": "A pull quote with attribution. The words are exactly what you give it.",
        "size": (1600, 900),
        "params": {"quote": "Code is cheaper than a model only when it makes many images.", "who": "HeyEddi notes", "role": "On cost", "palette": "forest", "display": "instrument-serif", "text": "inter"},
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


INK_REWRITES = 2.2  # rough, redraw and ink: the drawing code is written about twice, plus fixes
INK_VIEWS = 5  # thumbnails, rough, ink, shaded, final


def estimate_tokens(chars: int, views: int = 2, rewrites: float = 1.0) -> int:
    return int(chars / CHARS_PER_TOKEN * rewrites) + views * VIEW_TOKENS


LINT = {"shader": {"skip": ["bounds", "size", "hierarchy", "contrast", "overlap", "tight"]}, "icon": {"skip": ["bounds", "size", "hierarchy", "contrast", "overlap"]}, "backdrop": {"skip": ["bounds", "size", "hierarchy", "contrast", "overlap"]}}

LINT_SKIP_CONTRAST = {"icon", "backdrop", "shader"}

PARAM_RE = re.compile(r"^[a-z][a-z0-9_]*$")


def contrast(a: str, b: str) -> float:
    """WCAG contrast ratio of two #rrggbb colours."""
    def lum(h: str) -> float:
        channels = [int(h.lstrip("#")[i : i + 2], 16) / 255 for i in (0, 2, 4)]
        lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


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
    if params.get("palette"):
        palette_colors(params["palette"])
    for key in ("display", "text"):
        if key in params and params[key] not in FONTS:
            raise ValueError(f"unknown font {params[key]!r}; fonts: {', '.join(FONTS)}")
    for key in ("nodes", "edges", "data"):
        if key in params:
            try:
                json.loads(params[key])
            except json.JSONDecodeError as error:
                raise ValueError(f"{key} must be JSON: {error}") from error
    check_structure(kind, params)
    return params


# Parameters that carry words or data, not look. Their defaults are samples, so a spec must set each one.
CONTENT_PARAMS = frozenset({"title", "subtitle", "eyebrow", "footer", "value", "label", "note", "quote", "who", "role", "unit", "glyph", "data", "nodes", "edges"})


def missing_content(kind: str, given: set[str]) -> list[str]:
    """Content parameters of a kind that a spec left out, so the sample text or data would be drawn."""
    return sorted((CONTENT_PARAMS & set(KINDS[kind]["params"])) - given) if kind in KINDS else []


ENUMS = {"shader": {"style": ("aurora", "plasma", "marble")}, "scene3d": {"shape": ("knot", "sphere", "ico", "torus")}, "chart": {"type": ("bar", "line")}}


def check_structure(kind: str, params: dict[str, str]) -> None:
    for key, allowed in ENUMS.get(kind, {}).items():
        if params[key] not in allowed:
            raise ValueError(f"{kind} {key} is one of {', '.join(allowed)}, got {params[key]!r}")
    if kind == "diagram":
        nodes, edges = json.loads(params["nodes"]), json.loads(params["edges"])
        if not nodes or not all(isinstance(n, dict) and {"id", "label", "col", "row"} <= n.keys() and isinstance(n["col"], int) and isinstance(n["row"], int) for n in nodes):
            raise ValueError("diagram nodes need id, label, col and row (whole numbers)")
        ids = [n["id"] for n in nodes]
        if len(set(ids)) != len(ids):
            raise ValueError("diagram node ids must be unique")
        for edge in edges:
            if edge.get("from") not in ids or edge.get("to") not in ids:
                raise ValueError(f"diagram edge {edge} points at a node that does not exist; nodes: {', '.join(ids)}")
    if kind == "chart":
        data = json.loads(params["data"])
        if not data or not all(isinstance(d, dict) and "label" in d and isinstance(d.get("value"), (int, float)) and d["value"] >= 0 for d in data):
            raise ValueError("chart data is a list of {label, value} with a number value of 0 or more")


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
    palette = palette_colors(params["palette"]) if params.get("palette") else {}
    pairs = {f"--{key}": value for key, value in palette.items()}
    if "display" in params:
        pairs["--display"] = f"'{FONTS[params['display']][2]}', sans-serif"
        pairs["--track"] = TRACKING[params["display"]]
    if "text" in params:
        pairs["--text"] = f"'{FONTS[params['text']][2]}', sans-serif"
    return ":root{" + ";".join(f"{key}:{value}" for key, value in pairs.items()) + "}\n" + GOLDEN_CSS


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
        base_css=Template(f"{font_faces(fonts)}\n{css_vars(params)}").safe_substitute(w=str(width), h=str(height)),
        base_bg="transparent" if transparent else "var(--bg, #000)",
        js_params=json.dumps(params).replace("</", "<\\/"),
    )
    page = template.safe_substitute(values)
    script = (TEMPLATES / "_fit_lint.js").read_text()
    config = f"<script>window.__LINT={json.dumps(LINT.get(kind, {}))};</script><script>{script}</script>"
    return page.replace("</body>", config + "</body>", 1)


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
