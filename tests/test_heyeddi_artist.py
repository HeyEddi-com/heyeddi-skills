"""heyeddi artist pass: ink.js makes real shapes, artist.py tells a draft from an inked drawing."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from _skill_loader import load_skill_script

artist = load_skill_script("heyeddi-video", "artist")
VIDEO = Path(__file__).resolve().parent.parent / "skills" / "heyeddi-video"
IMAGES = Path(__file__).resolve().parent.parent / "skills" / "heyeddi-images"
INK = VIDEO / "scripts" / "ink.js"

needs_node = pytest.mark.skipif(not shutil.which("node"), reason="node is not installed")


def node(code: str) -> str:
    result = subprocess.run(["node", "-e", f"const Ink=require({json.dumps(str(INK))});{code}"], capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stderr
    return result.stdout.strip()


DRAFT = """<svg viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg">
<rect width="400" height="400" fill="#eee"/>
<circle cx="200" cy="150" r="60" fill="#c96"/>
<rect x="150" y="210" width="100" height="120" fill="#369"/>
<circle cx="180" cy="140" r="8" fill="#000"/><circle cx="220" cy="140" r="8" fill="#000"/>
<rect x="120" y="220" width="30" height="90" fill="#c96"/><rect x="250" y="220" width="30" height="90" fill="#c96"/>
</svg>"""


def inked_svg() -> str:
    """A small figure drawn only with the toolkit: organic head, tapered lines, ramp shades, hatching, a soft shadow."""
    return node(r"""
const base = Ink.ramp('#c8956a'), coat = Ink.ramp('#3b6ea5');
let s = '<svg viewBox="0 0 400 400" xmlns="http://www.w3.org/2000/svg">' + Ink.defs();
s += '<rect width="400" height="400" fill="#efe6d8"/>';
s += '<ellipse cx="200" cy="350" rx="90" ry="14" fill="#2a2450" opacity="0.35" filter="url(#ink-soft)"/>';
const body = [[150,215],[140,300],[160,340],[240,340],[262,300],[250,215]];
const headD = Ink.blob(200, 150, 62, 70, {seed: 5, jitter: 0.04, n: 12}), bodyD = Ink.closed(body);
s += '<svg width="0" height="0"><defs>' + Ink.clip('head', headD) + Ink.clip('body', bodyD) + '</defs></svg>';
s += '<path d="' + bodyD + '" fill="' + coat.base + '"/>';
s += '<g clip-path="url(#body)"><path d="' + Ink.closed(Ink.wobblePoints(body.map(p => [p[0]+30, p[1]]), 1, 4)) + '" fill="' + coat.shade + '" opacity="0.6"/>';
s += '<path d="' + Ink.hatch(body.map(p => [p[0] > 200 ? p[0] : 200, p[1]]), {angle: 60, gap: 9, seed: 2}) + '" stroke="' + coat.deep + '" stroke-width="1" fill="none" opacity="0.7"/></g>';
s += '<path d="' + headD + '" fill="' + base.base + '"/>';
s += '<g clip-path="url(#head)"><path d="' + Ink.blob(240, 160, 50, 75, {seed: 6, rot: 10}) + '" fill="' + base.shade + '" opacity="0.5"/></g>';
s += '<path d="' + Ink.blob(180, 128, 16, 11, {seed: 7}) + '" fill="#fff"/><path d="' + Ink.blob(222, 128, 16, 11, {seed: 8}) + '" fill="#fff"/>';
s += '<path d="' + Ink.blob(182, 130, 7, 7, {seed: 9}) + '" fill="#241a2e"/><path d="' + Ink.blob(224, 130, 7, 7, {seed: 10}) + '" fill="#241a2e"/>';
s += '<path d="' + Ink.blob(185, 126, 2.4, 2.4, {seed: 11}) + '" fill="' + base.highlight + '"/>';
for (let i = 0; i < 9; i++) s += '<path d="' + Ink.stroke([[150+i*6,92],[160+i*7,70-i%3*4],[190+i*6,66-i%2*5]], {w: 5, seed: 20+i}) + '" fill="#4a2f22"/>';
s += '<path d="' + Ink.stroke([[150,215],[140,300],[160,340]], {w: 6, seed: 40}) + '" fill="' + coat.line + '"/>';
s += '<path d="' + Ink.stroke([[250,215],[262,300],[240,340]], {w: 6, seed: 41}) + '" fill="' + coat.line + '"/>';
s += '<path d="' + Ink.stroke([[175,172],[200,182],[228,172]], {w: 3.5, seed: 42}) + '" fill="#5a2c2c"/>';
s += '<path d="' + Ink.stroke([[190,225],[200,260],[196,300]], {w: 2, seed: 43}) + '" fill="' + coat.deep + '"/>';
s += '<path d="' + Ink.stroke([[212,225],[218,262],[214,300]], {w: 2, seed: 44}) + '" fill="' + coat.deep + '"/>';
s += '<path d="' + Ink.stroke([[160,250],[190,258]], {w: 2, seed: 45}) + '" fill="' + coat.deep + '"/>';
s += '</svg>';
console.log(s);
""")


@needs_node
def test_stroke_is_a_closed_tapered_outline_that_repeats_for_one_seed():
    first = node("console.log(Ink.stroke([[0,0],[60,20],[120,0]], {w:10, seed:3}))")
    again = node("console.log(Ink.stroke([[0,0],[60,20],[120,0]], {w:10, seed:3}))")
    other = node("console.log(Ink.stroke([[0,0],[60,20],[120,0]], {w:10, seed:4}))")
    assert first == again and first != other
    assert first.startswith("M") and first.endswith("Z")
    assert "NaN" not in first
    widths = node("""
const pts = Ink.curve([[0,0],[60,20],[120,0]], 3), d = Ink.stroke([[0,0],[60,20],[120,0]], {w:10, seed:3, wobble:0});
const nums = d.slice(1,-1).split('L').map(p => p.split(' ').map(Number)), half = nums.length/2;
const gap = i => Math.hypot(nums[i][0]-nums[nums.length-1-i][0], nums[i][1]-nums[nums.length-1-i][1]);
console.log(gap(0).toFixed(2) + ' ' + gap(Math.floor(half/2)).toFixed(2) + ' ' + gap(half-1).toFixed(2));
""").split()
    start, middle, end = (float(v) for v in widths)
    assert middle > start * 3 and middle > end * 3, "the stroke must be wider in the middle than at the tips"


@needs_node
def test_blob_is_not_a_perfect_circle_and_stays_near_its_radius():
    d = node("console.log(Ink.blob(100, 100, 50, 50, {seed: 2, n: 12}))")
    assert d.startswith("M") and d.endswith("Z") and "C" in d
    xs = [float(v) for v in re.findall(r"-?\d+\.?\d*", d)]
    assert 40 < min(xs) and max(xs) < 160
    assert d != node("console.log(Ink.blob(100, 100, 50, 50, {seed: 9, n: 12}))")


@needs_node
def test_contour_goes_round_the_points_and_blob_points_match_blob():
    d = node("console.log(Ink.contour(Ink.blobPoints(100, 100, 40, 40, {seed: 2, n: 10}), {w: 6, seed: 1}))")
    assert d.startswith("M") and d.endswith("Z") and "NaN" not in d
    assert node("console.log(Ink.closed(Ink.blobPoints(5, 5, 9, 9, {seed: 3})) === Ink.blob(5, 5, 9, 9, {seed: 3}))") == "true"


@needs_node
def test_round_rect_and_ellipse_are_exact_and_closed():
    d = node("console.log(Ink.roundRect(10, 20, 100, 60, 12))")
    assert d == "M22 20H98A12 12 0 0 1 110 32V68A12 12 0 0 1 98 80H22A12 12 0 0 1 10 68V32A12 12 0 0 1 22 20Z"
    assert node("console.log(Ink.roundRect(0, 0, 10, 10, 99))").count("A5 5") == 4, "the radius is capped at half the short side"
    assert node("console.log(Ink.ellipse(5, 5, 4, 2))") == "M1 5A4 2 0 1 0 9 5A4 2 0 1 0 1 5Z"
    assert node("console.log(Ink.gradient('g', '#808080').split('<stop').length)") == "4"


@needs_node
def test_hatch_stays_inside_the_polygon():
    out = node("""
const poly = [[0,0],[100,0],[100,100],[0,100]], d = Ink.hatch(poly, {angle: 0, gap: 10, jitter: 0, seed: 1});
const nums = d.match(/-?\\d+\\.?\\d*/g).map(Number);
console.log(Math.min(...nums) + ' ' + Math.max(...nums) + ' ' + (d.match(/M/g) || []).length);
""").split()
    low, high, lines = float(out[0]), float(out[1]), int(out[2])
    assert low >= 0 and high <= 100 and lines == 10


@needs_node
def test_clip_wraps_a_shape_and_the_soft_filter_region_is_tall_enough_for_a_flat_shadow():
    clip = node("console.log(Ink.clip('c1', Ink.blob(0, 0, 10, 10)))")
    assert clip.startswith('<clipPath id="c1"><path d="M') and clip.endswith("</clipPath>")
    soft = re.search(r'id="x-soft"[^>]*height="(\d+)%"', node("console.log(Ink.defs({prefix: 'x'}))"))
    assert soft and int(soft.group(1)) >= 500, "a 28 px tall shadow blurred by 6 px needs a region several times its height"


@needs_node
def test_ramp_gives_five_ordered_tones_and_bad_colours_are_refused():
    out = json.loads(node("console.log(JSON.stringify(Ink.ramp('#808080')))"))
    lum = lambda h: sum(int(h[i:i + 2], 16) for i in (1, 3, 5))  # noqa: E731
    assert lum(out["highlight"]) > lum(out["light"]) > lum(out["base"]) > lum(out["shade"]) > lum(out["deep"])
    failed = subprocess.run(["node", "-e", f"require({json.dumps(str(INK))}).ramp('blue')"], capture_output=True, text=True)
    assert failed.returncode != 0 and "colour must be" in failed.stderr


@needs_node
def test_defs_has_three_filters_and_no_network():
    text = node("console.log(Ink.defs({prefix: 'x'}))")
    for name in ("x-rough", "x-grain", "x-soft"):
        assert f'id="{name}"' in text
    assert "http" not in text


def test_a_draft_of_primitives_fails_the_ink_stage_and_passes_the_rough_stage(tmp_path):
    file = tmp_path / "draft.svg"
    file.write_text(DRAFT)
    facts = artist.measure(file)
    assert facts["shapes"] == 6 and facts["primitive_share"] == 1.0, "the full-canvas background is not counted as a mark"
    rules = {f["rule"] for f in artist.judge(facts, "ink", artist.MIN_SHAPES, artist.MAX_PRIMITIVE_SHARE) if f["level"] == "error"}
    assert {"few-marks", "still-primitives", "flat"} <= rules
    assert artist.judge(facts, "rough", 25, 0.5) == []


@needs_node
def test_an_inked_drawing_passes_the_ink_stage_and_compare(tmp_path):
    draft, ink = tmp_path / "draft.svg", tmp_path / "ink.svg"
    draft.write_text(DRAFT)
    ink.write_text(inked_svg())
    facts = artist.measure(ink)
    errors = [f for f in artist.judge(facts, "ink", 20, artist.MAX_PRIMITIVE_SHARE) if f["level"] == "error"]
    assert errors == [], (facts, errors)
    assert facts["detail_paths"] >= 4 and facts["filter_uses"] >= 1
    assert artist.main(["compare", str(draft), str(ink), "--check"]) == 0


def test_recolouring_the_draft_is_not_an_ink_pass(tmp_path, capsys):
    draft, fake = tmp_path / "draft.svg", tmp_path / "fake.svg"
    draft.write_text(DRAFT)
    fake.write_text(DRAFT.replace("#c96", "#d97").replace("#369", "#47a"))
    code = artist.main(["compare", str(draft), str(fake), "--check"])
    out = json.loads(capsys.readouterr().out)
    assert code == 1 and any("redrawn" in p or "marks" in p for p in out["problems"])


def test_lint_check_exits_one_on_a_draft_and_zero_without_the_flag(tmp_path, capsys):
    file = tmp_path / "draft.svg"
    file.write_text(DRAFT)
    assert artist.main(["lint", str(file), "--check"]) == 1
    assert artist.main(["lint", str(file)]) == 0
    assert "still-primitives" in capsys.readouterr().out


def test_gradients_filters_and_defs_children_are_not_counted_as_marks(tmp_path):
    file = tmp_path / "defs.svg"
    file.write_text('<svg viewBox="0 0 10 10"><defs><linearGradient id="g"><stop offset="0"/></linearGradient><clipPath id="c"><circle r="3"/></clipPath></defs><path d="M0 0C1 1 2 2 3 3" fill="url(#g)"/></svg>')
    facts = artist.measure(file)
    assert facts["shapes"] == 1 and facts["gradients"] == 1 and facts["gradient_fills"] == 1 and facts["primitives"] == 0


def test_an_empty_or_missing_file_is_reported(tmp_path):
    empty = tmp_path / "empty.svg"
    empty.write_text("<svg></svg>")
    assert [f["rule"] for f in artist.judge(artist.measure(empty), "ink", 25, 0.5)] == ["empty"]
    with pytest.raises(SystemExit):
        artist.main(["lint", str(tmp_path / "nope.svg")])


def test_init_writes_the_brief_folders_and_a_copy_of_ink_js_and_keeps_an_existing_brief(tmp_path):
    assert artist.main(["init", str(tmp_path)]) == 0
    assert (tmp_path / "art" / "rough").is_dir() and (tmp_path / "art" / "ink").is_dir()
    assert (tmp_path / "ink.js").read_text() == INK.read_text()
    brief = tmp_path / "art" / "BRIEF.md"
    brief.write_text("mine")
    artist.main(["init", str(tmp_path)])
    assert brief.read_text() == "mine"


def test_images_and_video_both_teach_the_artist_pass_and_stay_standalone():
    for skill in (IMAGES, VIDEO):
        text = (skill / "SKILL.md").read_text()
        assert "artist" in text.lower() and "ink" in text.lower()
        assert not re.search(r"@heyeddi-[a-z-]+", text), "a skill that installs alone must not @-mention another skill"
    assert (VIDEO / "reference" / "artist.md").exists()
    assert "artist.md" in (IMAGES / "SKILL.md").read_text()


def test_plan_ink_counts_a_draft_and_an_ink_pass(capsys):
    images = load_skill_script("heyeddi-images", "images")
    args = lambda ink: type("A", (), {"mode": "custom", "set": [], "code_bytes": 6000, "files": [], "views": 3, "rewrites": 1.3, "budget": 0, "ink": ink})()  # noqa: E731
    images.plan(args(False))
    plain = json.loads(capsys.readouterr().out)["estimated_tokens"]
    images.plan(args(True))
    inked = json.loads(capsys.readouterr().out)["estimated_tokens"]
    assert inked > plain * 1.5


def test_render_check_tells_a_flat_render_from_a_shaded_one_and_the_sheet_adds_a_flipped_copy(tmp_path, capsys):
    pytest.importorskip("PIL")
    numpy = pytest.importorskip("numpy")
    from PIL import Image

    flat = numpy.full((200, 200, 3), 238, dtype="uint8")
    flat[50:150, 60:140] = (200, 150, 100)
    shaded = flat.copy()
    for i in range(10):
        shaded[50:150, 60 + i * 8 : 68 + i * 8] = (200 - i * 14, 150 - i * 9, 100 + i * 10)
    paths = {}
    for name, array in (("flat", flat), ("shaded", shaded)):
        paths[name] = tmp_path / f"{name}.png"
        Image.fromarray(array).save(paths[name])
    assert artist.main(["render-check", str(paths["flat"]), "--check"]) == 1
    assert "flat" in capsys.readouterr().out
    assert artist.main(["render-check", str(paths["shaded"]), "--rough", str(paths["flat"]), "--check"]) == 0
    out = tmp_path / "sheet.png"
    assert artist.main(["sheet", str(paths["flat"]), str(paths["shaded"]), "-o", str(out), "--height", "100"]) == 0
    assert Image.open(out).width > 3 * 100


def test_render_check_names_a_missing_file_instead_of_crashing(tmp_path):
    pytest.importorskip("PIL")
    pytest.importorskip("numpy")
    with pytest.raises(SystemExit, match="does not exist"):
        artist.main(["render-check", str(tmp_path / "nope.png")])


def test_review_loop_has_a_limit_and_refuses_an_empty_review(tmp_path):
    base = ["review", str(tmp_path), "--check"]
    with pytest.raises(SystemExit, match="at least one --finding"):
        artist.main(base)
    major = base + ["--finding", "major: figure has no character"]
    assert artist.main(major) == 1 and artist.main(major) == 1
    assert artist.main(major) == 2, "round 3 stops with the blocking finding open"
    assert artist.main(major) == 2, "a fourth round is refused"
    log = (tmp_path / "REVIEW.md").read_text()
    assert log.count("## Round") == 3 and "stop" in log and "figure has no character" in log


def test_review_ships_when_nothing_blocking_is_open_and_rejects_bad_severity(tmp_path):
    assert artist.main(["review", str(tmp_path), "--check", "--finding", "minor: tail is a little heavy", "--fixed", "fur edge"]) == 0
    with pytest.raises(SystemExit, match="blocker"):
        artist.main(["review", str(tmp_path / "b"), "--finding", "bad things"])
    assert artist.main(["review", "--rubric"]) == 0
