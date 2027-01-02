"""visual-auditor audit_premium: still pages, silent buttons, long text and cut text fail; a finished page passes."""
from __future__ import annotations

import json
import subprocess
import sys

import pytest
from _skill_loader import REPO, load_skill_script

AUDITOR = REPO / "skills" / "visual-auditor"


def _page(**over) -> dict:
    return {"first_screen_words": 20, "total_words": 200, "longest": {"words": 18, "text": "x"}, "buttons": 2,
            "button_in_first_screen": True, "cut_text": [], "sideways_overflow_px": 0, "page_height": 3000, **over}


def _motion(load=True, loop=False, stops=(True, False)) -> dict:
    one = lambda m: {"moved": m, "pct": 5.0 if m else 0.0, "steps": 5 if m else 0}  # noqa: E731
    return {"load": one(load), "loop": one(loop), "stops": [one(s) for s in stops], "stops_moved": sum(stops)}


def _measured(**over) -> dict:
    return {"motion": _motion(), "reduced": _motion(False, False, (False, False)), "desktop": _page(), "phone": _page(),
            "reactions": {"tested": 4, "hover": 4, "press": 4, "no_hover": []}, "empty_pct": 3.0, **over}


def _judge(mode="persuade", **over):
    return load_skill_script("visual-auditor", "audit_premium").judge(_measured(**over), mode)


def test_a_finished_page_passes() -> None:
    assert _judge() == ([], [])


def test_a_still_page_fails_only_where_movement_is_required() -> None:
    still = _motion(False, False, (False, False))
    assert len(_judge(motion=still)[0]) == 2
    assert len(_judge("experience", motion=still)[0]) == 2
    assert _judge("operate", motion=still)[0] == []
    assert _judge("read", motion=still)[0] == []


def test_a_short_page_is_not_asked_to_move_on_scroll() -> None:
    assert _judge(motion=_motion(True, False, (False,)))[0] == []


def test_movement_under_reduced_motion_fails_in_every_mode() -> None:
    for mode in ("persuade", "operate", "read", "experience"):
        assert _judge(mode, reduced=_motion(False, True, ()))[0]


def test_silent_buttons_fail() -> None:
    errors, _ = _judge("operate", reactions={"tested": 4, "hover": 2, "press": 4, "no_hover": ["Save", "Add"]})
    assert "Save" in errors[0]


def test_buttons_that_could_not_be_tested_are_reported() -> None:
    """A heavy page timed out every hover and still passed."""
    none = {"tested": 0, "hover": 0, "press": 0, "no_hover": []}
    assert "could be reached" in _judge(reactions=none)[0][0]
    assert _judge(reactions=none, desktop=_page(buttons=0))[0] == []
    some = {"tested": 1, "hover": 1, "press": 1, "no_hover": []}
    assert "only 1 of 2" in _judge(reactions=some)[1][0]


def test_word_budget_applies_to_pages_that_sell_only() -> None:
    wordy = _page(first_screen_words=60, longest={"words": 70, "text": "long"}, total_words=900)
    errors, warns = _judge(desktop=wordy)
    assert len(errors) == 2 and len(warns) == 1
    assert _judge("read", desktop=wordy) == ([], [])


def test_cut_text_is_an_error_and_a_tooltip_makes_it_a_warning() -> None:
    cut = {"at": "b", "text": "Seal watching", "full_text_available": False}
    assert _judge("operate", phone=_page(cut_text=[cut]))[0]
    errors, warns = _judge("operate", phone=_page(cut_text=[{**cut, "full_text_available": True}]))
    assert not errors and warns


def test_movement_ignores_a_single_late_change() -> None:
    Image = pytest.importorskip("PIL.Image")
    ap = load_skill_script("visual-auditor", "audit_premium")
    a, b = Image.new("L", (40, 25), 0), Image.new("L", (40, 25), 255)
    assert not ap.movement([a, b, b, b])["moved"]
    assert ap.movement([Image.new("L", (40, 25), v) for v in (0, 60, 120, 180)])["moved"]


def test_largest_empty_rectangle() -> None:
    Image = pytest.importorskip("PIL.Image")
    import random

    ap = load_skill_script("visual-auditor", "audit_premium")
    assert ap.largest_empty_pct(Image.new("RGB", (720, 450), "white")) == 100.0
    rnd = random.Random(1)
    noise = Image.new("L", (576, 360))
    noise.putdata([rnd.randrange(256) for _ in range(576 * 360)])
    assert ap.largest_empty_pct(noise) == 0.0
    noise.paste(255, (0, 180, 576, 360))
    assert 48 <= ap.largest_empty_pct(noise) <= 50


@pytest.mark.parametrize(("name", "code"), [("premium-moving", 0), ("premium-still", 1)])
def test_real_pages(tmp_path, name: str, code: int) -> None:
    pytest.importorskip("PIL")
    sync_api = pytest.importorskip("playwright.sync_api")
    with sync_api.sync_playwright() as p:
        for channel in (None, "chrome"):
            try:
                p.chromium.launch(channel=channel).close()
                break
            except Exception:
                continue
        else:
            pytest.skip("no browser")
    r = subprocess.run(
        [sys.executable, str(AUDITOR / "scripts" / "audit_premium.py"), "--fixture", str(AUDITOR / "fixtures" / f"{name}.html"),
         "--mode", "persuade", "--check", "--project-root", str(tmp_path)], capture_output=True, text=True, timeout=120)
    assert r.returncode == code, r.stdout + r.stderr
    if code:
        found = " ".join(json.loads(r.stdout)["errors"])
        for part in ("stands still", "on scroll", "react to the pointer", "cut off", "text block"):
            assert part in found, found
