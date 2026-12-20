"""review.py: one review loop for every image, tied to the render, with a hard limit."""
from __future__ import annotations

import pytest

from _skill_loader import load_skill_script

review = load_skill_script("heyeddi-video", "review")
PIL = pytest.importorskip("PIL")
from PIL import Image  # noqa: E402


def png(path, colour):
    Image.new("RGB", (240, 320), colour).save(path)
    return path


def test_every_kind_has_a_rubric_with_the_core_questions():
    for kind in review.KINDS:
        text = review.rubric(kind)
        assert "Would you put your name on it" in text and "First look" in text and "Run first" in text


def test_an_unchanged_render_cannot_pass_as_fixed(tmp_path):
    image = png(tmp_path / "a.png", (200, 40, 40))
    args = ["round", str(image), "--check", "--finding", "major: no character"]
    assert review.main(args) == 1
    with pytest.raises(SystemExit, match="unchanged"):
        review.main(args)
    png(image, (40, 40, 200))
    assert review.main(args + ["--fixed", "new colours"]) == 1
    assert (tmp_path / "a-review" / "round-1.png").exists(), "a sheet with full size, 25% and a flipped copy is built to open"


def test_the_loop_stops_at_three_rounds_and_labels_the_piece(tmp_path, capsys):
    image = png(tmp_path / "p.png", (10, 10, 10))
    args = ["round", str(image), "--check", "--finding", "blocker: headline is cut off"]
    codes = []
    for shade in (20, 30, 40, 50):
        png(image, (shade, 10, 10))
        codes.append(review.main(args))
    assert codes == [1, 1, 2, 2]
    assert "not at the bar" in capsys.readouterr().out
    log = (tmp_path / "p-review" / "REVIEW.md").read_text()
    assert log.count("## Round") == 3 and "stop" in log


def test_ship_needs_a_real_review_not_an_empty_one(tmp_path):
    image = png(tmp_path / "c.png", (90, 90, 90))
    with pytest.raises(SystemExit, match="at least one --finding"):
        review.main(["round", str(image), "--check"])
    assert review.main(["round", str(image), "--check", "--pass", "--kind", "chart"]) == 0
    with pytest.raises(SystemExit, match="does not exist"):
        review.main(["round", str(tmp_path / "missing.png"), "--pass"])
