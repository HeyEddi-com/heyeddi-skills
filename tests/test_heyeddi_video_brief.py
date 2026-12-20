"""heyeddi-video brief and capture: no video without a confirmed brief; capture steps and privacy scan."""
from __future__ import annotations

import json

import pytest

from _skill_loader import load_skill_script

brief = load_skill_script("heyeddi-video", "brief")
capture = load_skill_script("heyeddi-video", "capture")

GOOD = {
    "purpose": "launch of the new checkout",
    "audience": "shop owners who use the old checkout",
    "where": "LinkedIn feed",
    "aspect": "9:16, 16:9",
    "seconds": "30",
    "message": "Checkout now takes two taps",
    "material": "app at http://127.0.0.1:5173",
    "kind": "app-demo",
    "brief_source": "user",
}


def write(project, values):
    project.mkdir(parents=True, exist_ok=True)
    (project / "BRIEF.md").write_text("\n".join(f"{k}: {v}" for k, v in values.items()) + "\n")


def test_stub_is_not_a_brief(tmp_path):
    brief.init(tmp_path / "p", None)
    found = brief.check(tmp_path / "p")
    assert len(found) == len(brief.FIELDS)
    assert all("not filled in" in line for line in found)


def test_missing_file_says_how_to_start(tmp_path):
    assert "brief init" in brief.check(tmp_path)[0]


def test_init_takes_fields_from_a_ticket(tmp_path):
    ticket = tmp_path / "ticket.md"
    ticket.write_text("Title: x\npurpose: demo for sales\nseconds: 45\nunrelated: line\n")
    path = brief.init(tmp_path / "p", ticket)
    values = brief.parse(path.read_text())
    assert values["purpose"] == "demo for sales"
    assert values["seconds"] == "45"
    assert values["brief_source"] == str(ticket)
    assert "unrelated" not in values


def test_init_will_not_overwrite(tmp_path):
    brief.init(tmp_path, None)
    with pytest.raises(brief.BriefError):
        brief.init(tmp_path, None)


@pytest.mark.parametrize(
    "key,value,word",
    [
        ("aspect", "4:3", "aspect"),
        ("seconds", "forever", "whole number"),
        ("seconds", "600", "outside"),
        ("kind", "movie", "kind"),
        ("brief_source", "somewhere/nothing.md", "brief_source"),
    ],
)
def test_values_are_measured(tmp_path, key, value, word):
    found = brief.problems({**GOOD, key: value}, tmp_path)
    assert len(found) == 1 and word in found[0]


def test_good_brief_passes_and_a_file_source_counts(tmp_path):
    assert brief.problems(GOOD, tmp_path) == []
    (tmp_path / "t.md").write_text("x")
    assert brief.problems({**GOOD, "brief_source": "t.md"}, tmp_path) == []
    assert brief.problems({**GOOD, "brief_source": "https://example.com/t/1"}, tmp_path) == []


def test_render_needs_confirmation_and_notices_edits(tmp_path):
    write(tmp_path, GOOD)
    with pytest.raises(brief.BriefError, match="not confirmed"):
        brief.require_confirmed(tmp_path)
    brief.confirm(tmp_path)
    assert brief.require_confirmed(tmp_path)["kind"] == "app-demo"
    write(tmp_path, {**GOOD, "seconds": "40"})
    with pytest.raises(brief.BriefError, match="changed after"):
        brief.require_confirmed(tmp_path)


def test_confirm_refuses_an_incomplete_brief(tmp_path):
    write(tmp_path, {**GOOD, "message": "TODO what to remember"})
    with pytest.raises(brief.BriefError, match="message"):
        brief.confirm(tmp_path)
    assert not (tmp_path / "brief.json").exists()
    assert json.loads(json.dumps(brief.parse("kind: app-demo")))["kind"] == "app-demo"


def test_steps_are_checked_before_a_browser_opens():
    ok = [{"do": "goto", "url": "-"}, {"do": "click", "selector": "#a"}, {"do": "shot", "name": "a"}]
    assert capture.validate_steps(ok) == []
    assert capture.validate_steps([]) and capture.validate_steps({"do": "goto"})
    bad = capture.validate_steps([{"do": "click", "selector": "#a"}, {"do": "fly"}, {"do": "type", "selector": "#t"}])
    assert any("step 1 must be" in line for line in bad)
    assert any("`do` must be" in line for line in bad)
    assert any("missing text" in line for line in bad)
    names = capture.validate_steps([{"do": "goto", "url": "-"}, {"do": "shot", "name": "../x"}, {"do": "shot", "name": "a"}, {"do": "shot", "name": "a"}])
    assert any("may only use" in line for line in names) and any("twice" in line for line in names)


def test_privacy_scan_finds_values_and_honours_allow():
    text = "Welcome jane@example.com, key sk_live_abcdefghij12 and AKIAABCDEFGHIJKLMNOP"
    found = capture.scan_sensitive(text)
    assert [line.split(":")[0] for line in found] == ["AWS access key", "email address", "secret key"]
    assert capture.scan_sensitive(text, ["jane@example.com"]) != found
    assert not any("email" in line for line in capture.scan_sensitive(text, ["jane@example.com"]))
    assert capture.scan_sensitive("a normal page about checkout") == []


def test_phone_viewport_is_a_touch_phone():
    assert capture.VIEWPORTS["phone"]["touch"] and capture.VIEWPORTS["phone"]["width"] < capture.VIEWPORTS["desktop"]["width"]


def test_render_and_explainer_build_refuse_without_a_brief(tmp_path, capsys):
    video = load_skill_script("heyeddi-video", "video")
    explainer = load_skill_script("heyeddi-video", "explainer")
    assert video.main(["render", str(tmp_path), "-o", str(tmp_path / "x.mp4")]) == 1
    assert "no video without a brief" in capsys.readouterr().err
    with pytest.raises(explainer.ExplainerError, match="no video without a brief"):
        explainer.build(tmp_path, tmp_path / "x.mp4", None, "am_michael", 1.0, 30)


def test_init_from_a_missing_file_is_a_brief_error(tmp_path, capsys):
    with pytest.raises(brief.BriefError, match="not found"):
        brief.init(tmp_path / "p", tmp_path / "nope.md")
    assert not (tmp_path / "p" / "BRIEF.md").exists()
    assert brief.main(["init", str(tmp_path / "q"), "--from", str(tmp_path / "nope.md")]) == 1
    assert "not found" in capsys.readouterr().err
