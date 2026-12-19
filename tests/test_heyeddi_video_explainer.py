"""heyeddi-video explainer engine: a pinned upstream, a local voice, a gate against shipping demo facts."""
from __future__ import annotations

import json

import pytest

from _skill_loader import load_skill_script

explainer = load_skill_script("heyeddi-video", "explainer")

STYLE_MD = """# Vox

## Shot design

text

## Sources and interpretation

- **Coast** · [EOX](https://cloudless.eox.at), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- **Photograph** · [Skyline](https://commons.wikimedia.org/wiki/File:A.jpg) by Rob Holland, CC BY 2.0.
"""


def make_engine(tmp_path, styles):
    root = tmp_path / "engine"
    (root / "core/runtime").mkdir(parents=True)
    (root / "core/runtime/stage.js").write_text("")
    (root / "node_modules/three").mkdir(parents=True)
    for name, meta in styles.items():
        folder = root / "styles" / name
        (folder / "demo").mkdir(parents=True)
        (folder / "style.json").write_text(json.dumps({"id": name, **meta}))
        (folder / "STYLE.md").write_text(STYLE_MD)
        (folder / "demo/index.html").write_text(f"<html>{name}</html>")
    return root


STYLES = {
    "vox-halftone": {
        "titleEn": "Editorial Halftone & Relief Map",
        "taglineEn": "Trace a shoreline from orbit.",
        "station": "04-documentary",
        "bestForEn": ["Urban planning", "Geographic comparisons"],
        "tech": ["Satellite relief"],
        "supports": ["16:9", "9:16"],
        "duration": 24,
    },
    "kinetic-data-poster": {
        "titleEn": "Kinetic Data Poster",
        "taglineEn": "One number lands.",
        "station": "02-data",
        "bestForEn": ["Statistics", "Shorts"],
        "tech": ["Canvas type"],
        "supports": ["9:16"],
        "duration": 15,
    },
}


def test_the_pin_is_a_full_commit_and_the_repo_is_the_upstream():
    assert len(explainer.PIN_COMMIT) == 40 and set(explainer.PIN_COMMIT) <= set("0123456789abcdef")
    assert explainer.PIN_REPO == "https://github.com/doorlessai/explainer-video.git"


def test_engine_is_ready_only_with_the_runtime_and_three(tmp_path):
    assert explainer.engine_ready(make_engine(tmp_path, {}))
    assert not explainer.engine_ready(tmp_path / "missing")


def test_styles_are_read_with_their_fit_facts(tmp_path):
    styles = explainer.read_styles(make_engine(tmp_path, STYLES))
    by_id = {s["id"]: s for s in styles}
    assert by_id["vox-halftone"]["supports"] == ["16:9", "9:16"]
    assert by_id["kinetic-data-poster"]["seconds"] == 15


def test_search_ranks_by_what_the_style_is_good_for(tmp_path):
    styles = explainer.read_styles(make_engine(tmp_path, STYLES))
    found = explainer.search_styles(styles, "urban planning map")
    assert found[0]["id"] == "vox-halftone"


def test_search_filters_by_aspect_and_drops_non_matches(tmp_path):
    styles = explainer.read_styles(make_engine(tmp_path, STYLES))
    assert [s["id"] for s in explainer.search_styles(styles, "", aspect="16:9")] == ["vox-halftone"]
    assert explainer.search_styles(styles, "zzzz-nothing") == []


def test_credits_come_from_the_sources_section_only():
    lines = explainer.credit_lines(STYLE_MD)
    assert len(lines) == 2
    assert "CC BY 4.0" in lines[0] and "Rob Holland" in lines[1]
    assert explainer.credit_lines("# no sources here") == []


def test_network_loads_find_things_the_page_fetches_not_links_in_text():
    html = (
        '<script src="https://cdn.example.com/x.js"></script>'
        '<img src="https://a.example/i.png"><link rel="stylesheet" href="https://fonts.example/c.css">'
        "<script>fetch('https://api.example/d');const u=`url(https://b.example/f.woff2)`;</script>"
        '<p>Data from <a href="https://cloudless.eox.at">EOX</a> https://nasa.example/page</p>'
        '<svg xmlns="http://www.w3.org/2000/svg"></svg>'
    )
    found = explainer.network_loads(html)
    assert set(found) == {
        "https://cdn.example.com/x.js",
        "https://a.example/i.png",
        "https://fonts.example/c.css",
        "https://api.example/d",
        "https://b.example/f.woff2",
    }


def test_new_project_copies_the_demo_and_writes_credits_and_a_record(tmp_path):
    root = make_engine(tmp_path, STYLES)
    dest = tmp_path / "film"
    record = explainer.new_project(root, "vox-halftone", dest)
    assert (dest / "index.html").read_text() == "<html>vox-halftone</html>"
    credits = (dest / "CREDITS.md").read_text()
    assert "Rob Holland" in credits and explainer.PIN_COMMIT[:7] in credits
    saved = json.loads((dest / "explainer.json").read_text())
    assert saved["style"] == "vox-halftone" and saved["supports"] == ["16:9", "9:16"]
    assert record["style"] == "vox-halftone"
    assert (dest / "SOURCES.md").exists()


def test_new_project_refuses_an_unknown_style_and_a_used_folder(tmp_path):
    root = make_engine(tmp_path, STYLES)
    with pytest.raises(explainer.ExplainerError, match="no style"):
        explainer.new_project(root, "nope", tmp_path / "a")
    (tmp_path / "b").mkdir()
    (tmp_path / "b/keep.txt").write_text("x")
    with pytest.raises(explainer.ExplainerError, match="not empty"):
        explainer.new_project(root, "vox-halftone", tmp_path / "b")


def test_the_demo_as_shipped_cannot_be_built_because_its_facts_are_not_yours(tmp_path):
    root = make_engine(tmp_path, STYLES)
    dest = tmp_path / "film"
    explainer.new_project(root, "vox-halftone", dest)
    with pytest.raises(explainer.ExplainerError, match="demo content"):
        explainer.require_own_content(dest)
    (dest / "index.html").write_text("<html>my own story</html>")
    with pytest.raises(explainer.ExplainerError, match="SOURCES.md"):
        explainer.require_own_content(dest)
    (dest / "SOURCES.md").write_text("Revenue figure: the user's message, 2026-12-19. Picture: illustration.\n")
    explainer.require_own_content(dest)


def test_voice_must_fit_inside_the_film_with_a_tail():
    assert explainer.voice_fit(voice_seconds=20.0, film_seconds=24.0) == []
    too_long = explainer.voice_fit(voice_seconds=23.8, film_seconds=24.0)
    assert too_long and "23.8" in too_long[0]


def test_the_build_environment_points_at_our_chrome_and_python(tmp_path):
    chrome = tmp_path / "chrome/chrome-headless-shell/linux-1/x/chrome-headless-shell"
    python = tmp_path / "venv/bin/python"
    for path in (chrome, python):
        path.parent.mkdir(parents=True)
        path.write_text("")
    env = explainer.engine_env(tmp_path, base={})
    assert env["CHROME_PATH"] == str(chrome)
    assert env["EXPLAINER_PYTHON"] == str(python)
