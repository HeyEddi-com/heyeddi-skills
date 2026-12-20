"""study.py: measure composition and colour, document a reference without storing the picture, compare a replica."""
from __future__ import annotations

import json

import pytest

pytest.importorskip("PIL")
np = pytest.importorskip("numpy")
from PIL import Image  # noqa: E402

from _skill_loader import load_skill_script  # noqa: E402

study = load_skill_script("heyeddi-brand", "study")


def poster(path, bars, size=(300, 420), bg=(14, 12, 40), ink=(240, 232, 210)):
    array = np.zeros((size[1], size[0], 3), dtype="uint8") + np.array(bg, dtype="uint8")
    for x0, y0, x1, y1, colour in bars:
        array[y0:y1, x0:x1] = colour or ink
    Image.fromarray(array).save(path)
    return path


def test_measure_finds_the_field_the_weight_and_the_shared_edge(tmp_path):
    bars = [(40, 300, 260, 340, None), (40, 350, 200, 370, None), (40, 380, 220, 395, None), (40, 30, 130, 42, (200, 40, 40))]
    f = study.measure(poster(tmp_path / "a.png", bars))
    assert f["negative_space"] > 0.85, "the dark field is the background, not the subject"
    assert f["centroid_y"] > 0.7 and f["centroid_x"] < 0.55
    assert f["vertical_thirds_mass"][2] > 0.8
    assert f["left_alignment"] > 0.9, "four blocks start on x=40"
    assert any(abs(p["rgb"][0] - 200) < 24 and p["rgb"][1] < 80 for p in f["palette"]), "a small accent colour is kept"
    assert f["contrast"] > 10


def test_a_scan_border_is_not_counted_as_the_design(tmp_path):
    path = poster(tmp_path / "b.png", [(40, 300, 260, 340, None)])
    array = np.asarray(Image.open(path)).copy()
    array[:, :3] = 255
    Image.fromarray(array).save(path)
    f = study.measure(path)
    assert f["subject_box"][0] > 0.05


def test_a_transparent_png_is_flattened_onto_white(tmp_path):
    rgba = np.zeros((100, 200, 4), dtype="uint8")
    rgba[30:70, 20:180] = (30, 100, 200, 255)
    path = tmp_path / "t.png"
    Image.fromarray(rgba, "RGBA").save(path)
    f = study.measure(path)
    assert f["background"] == "#f8f8f8" and f["negative_space"] > 0.5


def test_document_keeps_numbers_and_notes_not_the_picture_and_never_overwrites(tmp_path, capsys):
    src = poster(tmp_path / "ref.png", [(40, 300, 260, 340, None)])
    args = ["document", str(src), "--name", "Der Film", "--source", "a museum poster", "--root", str(tmp_path)]
    assert study.main(args) == 0
    doc = tmp_path / ".heyeddi" / "brand" / "references" / "der-film.md"
    text = doc.read_text()
    assert "## Measured" in text and "What the designer writes" in text and "What not to copy" in text
    assert not list((tmp_path / ".heyeddi").rglob("*.png")), "the artwork is not copied into the repo"
    with pytest.raises(SystemExit, match="never overwrites"):
        study.main(args)


def test_compare_passes_a_replica_with_the_same_structure_and_flags_a_different_one(tmp_path, capsys):
    ref = poster(tmp_path / "ref.png", [(40, 300, 260, 340, None), (40, 350, 200, 370, None), (40, 30, 130, 42, (200, 40, 40))])
    study.main(["document", str(ref), "--name", "ref", "--root", str(tmp_path)])
    doc = tmp_path / ".heyeddi" / "brand" / "references" / "ref.md"
    same_shape = poster(tmp_path / "mine.png", [(44, 296, 250, 338, None), (44, 346, 196, 368, None), (44, 34, 126, 46, (200, 40, 40))], bg=(20, 40, 60), ink=(250, 240, 200))
    assert study.main(["compare", str(doc), str(same_shape), "--check"]) == 0
    capsys.readouterr()
    centred_full = poster(tmp_path / "other.png", [(20, 20, 280, 400, (230, 230, 230)), (60, 60, 240, 360, (40, 120, 200)), (100, 100, 200, 300, (200, 80, 40))])
    assert study.main(["compare", str(doc), str(centred_full), "--check"]) == 1
    assert "DIFFERS" in capsys.readouterr().out


def test_missing_image_is_reported(tmp_path):
    with pytest.raises(SystemExit, match="does not exist"):
        study.measure(tmp_path / "nope.png")
