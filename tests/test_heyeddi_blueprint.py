"""blueprint.py: a short request becomes a complete, locked, repeatable description of a still or a film."""
from __future__ import annotations

import copy
import json

import pytest

from _skill_loader import load_skill_script

blueprint = load_skill_script("heyeddi-video", "blueprint")

GOOD = {
    "ask": "a poster for the autumn coffee launch",
    "medium": "still",
    "purpose": "Shop window poster for people walking past, read in two seconds",
    "short_description": "A steaming cup on a wooden counter with the launch date",
    "subject": [{"description": "white ceramic cup with steam", "position": "right third, lower half"}],
    "setting": "wooden cafe counter, window behind",
    "composition": "cup on the right, headline on the left, one third empty",
    "lighting": {"conditions": "warm late-afternoon daylight", "direction": "from the upper left", "shadows": "long and soft"},
    "camera": {"angle": "eye level", "lens": "50mm", "depth_of_field": "shallow"},
    "style": {"medium": "flat vector illustration", "look": "two tones and one accent"},
    "mood": "cosy and calm",
    "palette": ["#f4efe6", "#1a1714", "#d9480f"],
    "text": [{"text": "Autumn roast is here", "role": "headline"}, {"text": "From 1 October", "role": "support"}],
    "avoid": ["logos of other brands"],
    "size": "1600x900",
    "seed": 7,
    "engine": {"use": "kind:poster", "params": {"title": "Autumn roast is here", "palette": "paper"}},
}


def write(path, data):
    path.write_text(json.dumps(data))
    return path


def test_new_keeps_the_ask_and_leaves_every_other_field_to_fill(tmp_path):
    out = tmp_path / "b.json"
    assert blueprint.main(["new", str(out), "--ask", "a poster for the coffee launch"]) == 0
    data = json.loads(out.read_text())
    assert data["ask"] == "a poster for the coffee launch"
    problems = blueprint.problems(data)
    assert any("purpose" in p for p in problems) and any("lighting.direction" in p for p in problems)
    assert blueprint.main(["check", str(out)]) == 1


def test_new_refuses_to_overwrite(tmp_path):
    out = write(tmp_path / "b.json", GOOD)
    with pytest.raises(SystemExit, match="exists"):
        blueprint.main(["new", str(out), "--ask", "x"])


def test_a_complete_blueprint_passes():
    assert blueprint.problems(GOOD) == []


@pytest.mark.parametrize(
    "path,value,needle",
    [
        (("palette",), ["red", "#fff"], "palette"),
        (("palette",), ["#ffffff"], "palette"),
        (("size",), "big", "size"),
        (("seed",), "seven", "seed"),
        (("engine", "use"), "magic", "engine.use"),
        (("subject",), [], "subject"),
        (("subject",), [{"description": "cup"}], "subject[0].position"),
        (("text",), [{"text": "one two three four five six seven eight nine", "role": "headline"}], "8 words"),
        (("text",), [{"text": "a", "role": "headline"}, {"text": "b", "role": "headline"}], "one headline"),
        (("text",), [{"text": "a", "role": "shout"}], "role"),
        (("mood",), " ".join(["warm"] * 31), "30 words"),
        (("lighting", "direction"), "TODO", "lighting.direction"),
    ],
)
def test_each_defect_is_named(path, value, needle):
    data = copy.deepcopy(GOOD)
    target = data
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    assert any(needle in p for p in blueprint.problems(data)), blueprint.problems(data)


def test_none_is_a_deliberate_answer_for_a_layout_piece():
    data = copy.deepcopy(GOOD)
    data["camera"] = {"angle": "none", "lens": "none", "depth_of_field": "none"}
    assert blueprint.problems(data) == []
    assert "Camera" not in blueprint.prompt(data)


def test_video_needs_shots_that_add_up():
    data = copy.deepcopy(GOOD) | {"medium": "video", "seconds": 10}
    assert any("shots" in p for p in blueprint.problems(data))
    data["shots"] = [{"description": "cup fills", "seconds": 4, "camera_move": "slow push in", "action": "steam rises"}, {"description": "date appears", "seconds": 4, "camera_move": "static", "action": "text fades in"}]
    assert any("8" in p and "10" in p for p in blueprint.problems(data))
    data["shots"][1]["seconds"] = 6
    assert blueprint.problems(data) == []
    assert "Shot 2 (6 s)" in blueprint.prompt(data)


def test_lock_refuses_an_incomplete_blueprint_and_notices_a_later_edit(tmp_path, capsys):
    path = write(tmp_path / "b.json", GOOD | {"mood": ""})
    assert blueprint.main(["lock", str(path)]) == 1
    write(path, GOOD)
    assert blueprint.main(["lock", str(path)]) == 0
    lock = json.loads((tmp_path / "b.lock.json").read_text())
    assert lock["seed"] == 7 and lock["sha256"] == blueprint.digest(GOOD)
    assert blueprint.main(["check", str(path)]) == 0
    write(path, GOOD | {"mood": "loud"})
    assert blueprint.main(["check", str(path)]) == 1
    assert "changed since it was locked" in capsys.readouterr().out


def test_key_order_and_spacing_do_not_change_the_lock():
    assert blueprint.digest(GOOD) == blueprint.digest(dict(reversed(list(GOOD.items()))))


def test_diff_names_the_changed_fields_and_check_allows_one_group(tmp_path):
    old = write(tmp_path / "a.json", GOOD)
    one = copy.deepcopy(GOOD)
    one["lighting"]["direction"] = "from behind"
    one["lighting"]["shadows"] = "short"
    new = write(tmp_path / "b.json", one)
    assert blueprint.changed(GOOD, one) == ["lighting.direction", "lighting.shadows"]
    assert blueprint.main(["diff", str(old), str(new), "--check"]) == 0
    one["mood"] = "tense"
    write(new, one)
    assert blueprint.main(["diff", str(old), str(new), "--check"]) == 1
    assert blueprint.main(["diff", str(old), str(old), "--check"]) == 0


def test_prompt_has_a_fixed_order_and_every_word_comes_from_the_blueprint():
    text = blueprint.prompt(GOOD)
    order = [text.index(label) for label in ("Subject:", "Setting:", "Composition:", "Lighting:", "Camera:", "Style:", "Mood:", "Palette:", "Text on the image:", "Avoid:")]
    assert order == sorted(order)
    assert '"Autumn roast is here" (headline)' in text and "#d9480f" in text and "logos of other brands" in text


def test_spec_is_what_images_make_reads(tmp_path, capsys):
    path = write(tmp_path / "b.json", GOOD)
    assert blueprint.main(["spec", str(path)]) == 0
    assert json.loads(capsys.readouterr().out) == {"kind": "poster", "size": "1600x900", "title": "Autumn roast is here", "palette": "paper"}
    write(path, GOOD | {"engine": {"use": "model", "params": {}}})
    with pytest.raises(SystemExit, match="kind"):
        blueprint.main(["spec", str(path)])


def test_fields_lists_every_field_the_check_requires(capsys):
    assert blueprint.main(["fields"]) == 0
    out = capsys.readouterr().out
    for name in ("purpose", "lighting.direction", "camera.lens", "palette", "shots"):
        assert name in out
