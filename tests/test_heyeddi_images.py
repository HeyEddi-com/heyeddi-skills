"""heyeddi-images: cost gate by measured size, safe pages, honest checks on the finished PNG."""
from __future__ import annotations

import json
import random
import struct
import zlib
from pathlib import Path

import pytest

from _skill_loader import load_skill_script

images = load_skill_script("heyeddi-images", "images")
kinds = load_skill_script("heyeddi-images", "kinds")


def png(path: Path, width: int, height: int, color_type: int = 2, noisy: bool = True) -> Path:
    channels = {2: 3, 6: 4}[color_type]
    rows = b"".join(b"\x00" + (random.Random(y).randbytes(width * channels) if noisy else bytes([9]) * (width * channels)) for y in range(height))
    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))
    return path


def test_every_kind_has_a_template_and_no_template_reaches_the_network():
    for name in kinds.KINDS:
        text = (kinds.TEMPLATES / f"{name}.html").read_text()
        assert "http://" not in text.replace("http://www.w3.org/2000/svg", "")
        assert "https://" not in text and "cdn." not in text


@pytest.mark.parametrize("text,expected", [("1600x900", (1600, 900)), (" 64X64 ", (64, 64))])
def test_size_parses(text, expected):
    assert kinds.parse_size(text) == expected


@pytest.mark.parametrize("text", ["900", "1600*900", "9000x100", "x"])
def test_bad_sizes_are_refused(text):
    with pytest.raises(ValueError):
        kinds.parse_size(text)


def test_unknown_parameter_palette_font_and_broken_json_are_refused():
    with pytest.raises(ValueError, match="no parameter"):
        kinds.resolve_params("poster", {"colour": "red"})
    with pytest.raises(ValueError, match="palette"):
        kinds.resolve_params("poster", {"palette": "neon"})
    with pytest.raises(ValueError, match="font"):
        kinds.resolve_params("poster", {"display": "comic"})
    with pytest.raises(ValueError, match="JSON"):
        kinds.resolve_params("chart", {"data": "[1,"})


def test_text_is_escaped_so_a_title_cannot_inject_markup():
    params = kinds.resolve_params("poster", {"title": "<script>alert(1)</script> & $x"})
    page = kinds.build_page("poster", params, (1600, 900), False)
    assert "<script>alert(1)</script>" not in page
    assert "&lt;script&gt;" in page


def test_json_params_cannot_close_the_script_tag():
    params = kinds.resolve_params("chart", {"data": json.dumps([{"label": "</script><b>", "value": 3}])})
    page = kinds.build_page("chart", params, (1600, 900), False)
    assert "</script><b>" not in page


def test_transparent_page_has_no_background():
    params = kinds.resolve_params("icon", {})
    assert "background:transparent" in kinds.build_page("icon", params, (512, 512), True)


def test_plan_sends_a_big_custom_image_back_to_the_user_and_lets_a_kind_through(capsys):
    class A:  # the arguments argparse would build
        mode = "custom"; set = []; code_bytes = 26000; files = []; views = 3; rewrites = 2.0; budget = 0
    assert images.plan(A) == 3
    assert json.loads(capsys.readouterr().out)["verdict"] == "TELL_USER_FIRST"
    A.mode, A.set = "make", ["title=Hi"]
    assert images.plan(A) == 0
    assert json.loads(capsys.readouterr().out)["verdict"] == "GO"


def test_plan_does_not_read_the_words_of_the_request(capsys):
    class A:
        mode = "custom"; set = []; code_bytes = 2000; files = []; views = 1; rewrites = 1.0; budget = 0
    assert images.plan(A) == 0  # small code passes whatever it is for


def test_verify_accepts_a_good_png_and_names_each_problem(tmp_path):
    good = png(tmp_path / "a.png", 40, 30)
    assert images.verify_png(good, (40, 30), False) == []
    assert any("wanted 50x30" in p for p in images.verify_png(good, (50, 30), False))
    assert any("alpha" in p for p in images.verify_png(good, (40, 30), True))
    assert images.verify_png(tmp_path / "missing.png", None, False)
    (tmp_path / "t.txt").write_text("nope")
    assert any("not a PNG" in p for p in images.verify_png(tmp_path / "t.txt", None, False))


def test_verify_flags_a_flat_image_when_imagemagick_is_present(tmp_path):
    flat = png(tmp_path / "f.png", 80, 60, noisy=False)
    facts = images.png_facts(flat)
    if "std_dev" in facts:
        assert any("flat" in p or "empty" in p for p in images.verify_png(flat, None, False))


def test_generated_palettes_keep_contrast_for_every_hue_scheme_and_mode():
    for mode in ("dark", "light"):
        for hue in range(0, 360, 15):
            for scheme in kinds.SCHEMES:
                palette = kinds.generated_palette(f"hue:{hue}:{scheme}:{mode}")
                assert kinds.contrast(palette["ink"], palette["bg"]) >= 7, (hue, scheme, mode)
                assert kinds.contrast(palette["muted"], palette["bg"]) >= 4.5, (hue, scheme, mode)


@pytest.mark.parametrize("spec", ["hue:abc", "hue:", "hue:200:spiral", "hue:200:triadic:dim"])
def test_bad_generated_palettes_are_refused(spec):
    with pytest.raises(ValueError):
        kinds.resolve_params("poster", {"palette": spec})


def test_page_carries_the_golden_scale_and_the_lint():
    page = kinds.build_page("poster", kinds.resolve_params("poster", {"palette": "hue:200:split:light"}), (1600, 900), False)
    assert "--s3:calc(var(--s0)*4.236068)" in page and "--gold:38.2%" in page
    assert "data-lint" in page and "window.__LINT" in page
    assert "${w}" not in page and "$w" not in page


def test_templates_do_not_declare_names_that_clash_with_window():
    import re
    for path in kinds.TEMPLATES.glob("*.html"):
        assert not re.search(r"\b(?:const|let|var)\s+(top|name|status|length|parent|self|event|origin)\b", path.read_text()), path.name


def test_diagram_edges_must_point_at_real_nodes_and_ids_must_be_unique():
    nodes = json.dumps([{"id": "a", "label": "A", "col": 0, "row": 0}, {"id": "b", "label": "B", "col": 1, "row": 0}])
    kinds.resolve_params("diagram", {"nodes": nodes, "edges": json.dumps([{"from": "a", "to": "b"}])})
    with pytest.raises(ValueError, match="does not exist"):
        kinds.resolve_params("diagram", {"nodes": nodes, "edges": json.dumps([{"from": "a", "to": "zzz"}])})
    with pytest.raises(ValueError, match="unique"):
        kinds.resolve_params("diagram", {"nodes": json.dumps([{"id": "a", "label": "A", "col": 0, "row": 0}] * 2), "edges": "[]"})
    with pytest.raises(ValueError, match="whole numbers"):
        kinds.resolve_params("diagram", {"nodes": json.dumps([{"id": "a", "label": "A", "col": "x", "row": 0}]), "edges": "[]"})


@pytest.mark.parametrize("kind,key,value", [("shader", "style", "lava"), ("scene3d", "shape", "cube"), ("chart", "type", "pie")])
def test_unknown_style_shape_or_chart_type_is_refused(kind, key, value):
    with pytest.raises(ValueError, match="is one of"):
        kinds.resolve_params(kind, {key: value})


def test_chart_data_must_be_numbers():
    with pytest.raises(ValueError, match="number value"):
        kinds.resolve_params("chart", {"data": json.dumps([{"label": "a", "value": "12"}])})
    with pytest.raises(ValueError, match="number value"):
        kinds.resolve_params("chart", {"data": json.dumps([{"label": "a", "value": -1}])})


def test_scene3d_vendors_three_and_the_lint_hides_only_text(tmp_path):
    import shutil
    modules = tmp_path / "m"
    build = modules / "node_modules" / "three" / "build"
    build.mkdir(parents=True)
    for name in ("three.module.js", "three.core.js"):
        (build / name).write_text("//")
    for family in ("fraunces", "inter"):
        package, files, _ = kinds.FONTS[family]
        folder = modules / "node_modules" / package / "files"
        folder.mkdir(parents=True, exist_ok=True)
        for filename, _, _ in files:
            (folder / filename).write_bytes(b"x")
    project = tmp_path / "p"
    project.mkdir()
    used = kinds.vendor(project, "scene3d", kinds.resolve_params("scene3d", {}), modules)
    assert "three" in used and (project / "vendor" / "three.module.js").exists()
    source = (Path(images.__file__)).read_text()
    assert "text,tspan{fill:transparent!important}" in source and "*{color:transparent!important;fill" not in source


def test_a_spec_must_set_every_content_parameter_so_no_sample_text_is_drawn():
    assert kinds.missing_content("poster", {"title", "palette"}) == ["subtitle"]
    assert kinds.missing_content("poster", {"title", "subtitle"}) == []
    assert kinds.missing_content("chart", {"title"}) == ["data", "unit"]
    for kind, spec in kinds.KINDS.items():
        look = set(spec["params"]) - kinds.CONTENT_PARAMS
        assert look <= {"palette", "display", "text", "grain", "seed", "blobs", "style", "shape", "type"}, f"{kind}: {look} carries content and is not in CONTENT_PARAMS"
