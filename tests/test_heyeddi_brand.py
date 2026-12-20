"""heyeddi-brand: brand files, missing facts, on-brand checks, grid math, overlap rules."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from _skill_loader import load_skill_script

ROOT = Path(__file__).resolve().parents[1]
SKILL = "heyeddi-brand"
brand = load_skill_script(SKILL, "brand")

FILLED_BRAND = """# Brand
Status: approved
Design freedom: decide
Approver: Eddi
Name: Acme
What we do: Invoices for freelancers
Audience: Solo designers who hate paperwork
Personality: calm, precise, warm
Look to avoid: neon gradients
"""
FILLED_VISUAL = """# Visual
## Palette
| Role | Name | Hex | Use |
|------|------|-----|-----|
| background | Paper | #FFFFFF | ground |
| ink | Night | #111111 | text |
| primary | Sea | #0B6E99 | logo |
| accent | Coral | #FF6B4A | one thing |

## Type
| Role | Family | Weights | Source and licence |
|------|--------|---------|--------------------|
| heading | Fraunces | 600 | Google Fonts, OFL |
| body | Inter | 400, 600 | Google Fonts, OFL |

Logo files: none yet
"""
FILLED_CHANNELS = """# Channels
## Channels
| Channel | Format | Size | Template | Notes |
|---------|--------|------|----------|-------|
| Instagram | post | 1080x1350 | none | feed |
"""


def project(tmp_path: Path, filled: bool = True) -> Path:
    brand.cmd_init(type("A", (), {"root": str(tmp_path)})())
    if filled:
        d = tmp_path / ".heyeddi" / "brand"
        (d / "brand.md").write_text(FILLED_BRAND)
        (d / "visual.md").write_text(FILLED_VISUAL)
        (d / "channels.md").write_text(FILLED_CHANNELS)
    return tmp_path


def run(args: list[str]) -> int:
    return brand.main(args)


def test_init_creates_the_folder_and_never_overwrites(tmp_path, capsys):
    project(tmp_path, filled=False)
    d = tmp_path / ".heyeddi" / "brand"
    assert {p.name for p in d.iterdir()} >= {"brand.md", "visual.md", "channels.md", "assets.md", "decisions.md", "briefs"}
    assert (d / "briefs" / "README.md").is_file()
    (d / "brand.md").write_text("mine")
    brand.cmd_init(type("A", (), {"root": str(tmp_path)})())
    assert (d / "brand.md").read_text() == "mine"


def test_init_lists_logos_already_in_the_repo(tmp_path):
    (tmp_path / "assets").mkdir()
    (tmp_path / "assets" / "logo.svg").write_text("<svg/>")
    (tmp_path / "node_modules").mkdir()
    (tmp_path / "node_modules" / "logo.svg").write_text("<svg/>")
    assert brand.find_sources(tmp_path) == ["assets/logo.svg"]


def test_gaps_on_empty_templates_asks_three_with_a_recommendation(tmp_path):
    project(tmp_path, filled=False)
    data = brand.collect_gaps(tmp_path)
    assert data["missing"] == 9
    assert len(data["ask_now"]) == 3 and data["ask_later"]
    assert all(g["recommended"] and g["question"] for g in data["ask_now"])
    assert data["freedom"] == "propose" and data["status"] == "draft"


def test_gaps_is_empty_when_the_brand_is_filled(tmp_path):
    project(tmp_path)
    data = brand.collect_gaps(tmp_path)
    assert data["missing"] == 0 and data["freedom"] == "decide" and data["status"] == "approved"


def test_a_stated_none_yet_logo_is_an_answer_but_a_missing_file_is_a_gap(tmp_path):
    project(tmp_path)
    assert "logo" not in [g["id"] for g in brand.collect_gaps(tmp_path)["ask_now"]]
    v = tmp_path / ".heyeddi" / "brand" / "visual.md"
    v.write_text(FILLED_VISUAL.replace("Logo files: none yet", "Logo files: art/logo.svg"))
    gaps = brand.collect_gaps(tmp_path)
    assert [g["id"] for g in gaps["ask_now"]] == ["logo"] and "not found" in gaps["ask_now"][0]["detail"]


def test_assumed_lines_are_reported_until_a_person_confirms(tmp_path):
    project(tmp_path)
    b = tmp_path / ".heyeddi" / "brand" / "brand.md"
    b.write_text(FILLED_BRAND.replace("Audience: Solo", "Audience: Assumed: solo"))
    data = brand.collect_gaps(tmp_path)
    assert data["missing"] == 0 and data["assumed_not_confirmed"] == ["audience"]


def test_contrast_ratio_matches_the_wcag_values():
    assert round(brand.contrast_ratio("#000000", "#ffffff"), 1) == 21.0
    assert round(brand.contrast_ratio("#777777", "#ffffff"), 2) == 4.48  # just under AA for body text


def test_check_flags_off_palette_near_miss_and_off_type(tmp_path):
    project(tmp_path)
    f = tmp_path / "card.svg"
    f.write_text(
        '<svg><rect fill="#0B6E99"/><rect fill="#0b6e9d"/><rect fill="#00ff00"/>'
        '<text font-family="Fraunces, serif">ok</text><text font-family="Comic Sans MS">no</text></svg>'
    )
    out = brand.check_file(f, [p["hex"] for p in brand.palette(tmp_path)], {"fraunces", "inter"}, 12.0)
    assert [c["colour"] for c in out["off_palette"]] == ["#00ff00"]
    assert [c["colour"] for c in out["near_palette"]] == ["#0b6e9d"]
    assert out["off_type"] == ["Comic Sans MS"]


def test_check_exit_codes(tmp_path, capsys):
    project(tmp_path)
    good = tmp_path / "good.css"
    good.write_text("a{color:#111;background:#fff;font-family:'Inter',sans-serif}")
    bad = tmp_path / "bad.css"
    bad.write_text("a{color:#123456}")
    assert run(["--root", str(tmp_path), "check", str(good), "--check"]) == 0
    assert run(["--root", str(tmp_path), "check", str(bad), "--check"]) == 1
    assert run(["--root", str(tmp_path), "check", str(bad)]) == 0
    assert run(["--root", str(tmp_path), "check", str(tmp_path / "nope.svg")]) == 2


def test_check_without_a_palette_exits_two(tmp_path):
    project(tmp_path, filled=False)
    f = tmp_path / "a.css"
    f.write_text("a{color:#fff}")
    assert run(["--root", str(tmp_path), "check", str(f)]) == 2


def test_css_prints_the_palette_as_variables(tmp_path, capsys):
    project(tmp_path)
    run(["--root", str(tmp_path), "css"])
    out = capsys.readouterr().out
    assert "--brand-primary: #0b6e99;" in out and "--brand-background: #ffffff;" in out


def test_grid_numbers_for_a_feed_post():
    g = brand.grid(1080, 1350, 6, 9.0)
    assert g["margin_px"] == 97 and g["ratio"] == "4:5"
    assert g["vertical_lines"]["golden"] == [413, 667]
    assert g["columns"]["count"] == 6 and len(g["columns"]["x_starts"]) == 6
    scale = g["type_scale_px"]
    assert round(scale["s2"] / scale["s0"], 2) == 2.62 and round(scale["s1"] / scale["s0"], 2) == 1.62
    assert g["min_text_px"] == 24


def test_grid_for_a_story_returns_the_safe_box(capsys):
    assert run(["grid", "--channel", "instagram-story"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["safe_zone"]["box"] == [60, 250, 1020, 1580]


def test_grid_rejects_unknown_channel_and_bad_size():
    assert run(["grid", "--channel", "nope"]) == 2
    assert run(["grid", "--size", "wide"]) == 2
    assert run(["grid"]) == 2


def test_log_appends_a_decision(tmp_path):
    project(tmp_path)
    assert run(["--root", str(tmp_path), "log", "--what", "Pick Sea blue", "--why", "Contrast 5.4 to 1", "--left-out", "Coral", "--assumed", "--date", "2026-12-19"]) == 0
    text = (tmp_path / ".heyeddi" / "brand" / "decisions.md").read_text()
    assert "## 2026-12-19 Pick Sea blue" in text and "Left out: Coral" in text and "until a person confirms" in text


def test_log_without_the_folder_exits_two(tmp_path):
    assert run(["--root", str(tmp_path), "log", "--what", "x", "--why", "y"]) == 2


# ---- the skill's text and its place beside the UI design skills ----

def skill_text(*parts: str) -> str:
    return (ROOT / "skills" / "/".join(parts)).read_text()


def test_the_three_freedom_levels_are_documented():
    text = skill_text(SKILL, "reference", "freedom.md")
    for level in ("`ask`", "`propose`", "`decide`"):
        assert level in text
    assert "never guessed" in skill_text(SKILL, "SKILL.md").lower() or "never guessed" in text.lower()


def test_the_skill_never_posts_and_clears_no_trademark():
    text = skill_text(SKILL, "SKILL.md")
    assert "Never post, publish, send or schedule" in text
    assert "not trademark-cleared" in text


def test_every_reference_in_the_skill_exists():
    text = skill_text(SKILL, "SKILL.md")
    import re
    for rel in set(re.findall(r"`(reference/[a-z-]+\.md)`", text)):
        assert (ROOT / "skills" / SKILL / rel).is_file(), rel


def test_the_identity_gate_treats_an_approved_brand_as_pinned():
    gate = skill_text("taste-penpot", "references", "identity-gate.md")
    assert ".heyeddi/brand/" in gate
    design = skill_text("heyeddi-design", "SKILL.md")
    assert ".heyeddi/brand/" in design


def test_the_brand_skill_is_in_the_designer_pack():
    pack = json.loads((ROOT / "packs" / "heyeddi-designer.json").read_text())
    assert SKILL in pack["own"] and SKILL in pack["skills"]
