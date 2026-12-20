"""heyeddi-video app demos: camera that follows clicks, device-frame layout, Android steps and screen reading."""
from __future__ import annotations

import pytest

from _skill_loader import load_skill_script

appdemo = load_skill_script("heyeddi-video", "appdemo")
android = load_skill_script("heyeddi-video", "capture_android")

W, H = 390, 844
CLICK = {"t": 3.0, "do": "click", "x": 60, "y": 205}


def test_camera_rests_at_full_view_far_from_a_click():
    assert appdemo.camera(0.0, [CLICK], W, H, 1.7) == (1.0, W / 2, H / 2)
    assert appdemo.camera(9.0, [CLICK], W, H, 1.7) == (1.0, W / 2, H / 2)


def test_camera_is_fully_zoomed_while_holding_a_click():
    z, cx, cy = appdemo.camera(3.4, [CLICK], W, H, 1.7)
    assert z == pytest.approx(1.7)
    # the window is clamped inside the clip, so a click near the corner shows the corner
    assert cx == pytest.approx(W / 1.7 / 2) and cy == pytest.approx(H / 1.7 / 2)


def test_camera_eases_in_and_out():
    ramp = [appdemo.camera(t, [CLICK], W, H, 1.7)[0] for t in (2.5, 2.7, 2.9, 3.0)]
    assert ramp == sorted(ramp) and ramp[0] == 1.0 and ramp[-1] == pytest.approx(1.7)
    out = [appdemo.camera(t, [CLICK], W, H, 1.7)[0] for t in (3.9, 4.2, 4.5)]
    assert out == sorted(out, reverse=True) and out[-1] == 1.0


def test_camera_ignores_events_without_a_position_or_that_are_not_clicks():
    events = [{"t": 1.0, "do": "shot", "name": "a"}, {"t": 1.0, "do": "type", "x": None, "y": None}]
    assert appdemo.camera(1.2, events, W, H, 1.7)[0] == 1.0


def test_two_close_clicks_blend_their_centres():
    a, b = {"t": 3.0, "do": "click", "x": 100, "y": 300}, {"t": 3.2, "do": "click", "x": 300, "y": 500}
    _, cx, cy = appdemo.camera(3.3, [a, b], W, H, 1.2)
    assert 100 < cx < 300 and 300 < cy < 500


def test_the_crop_box_keeps_the_clip_shape():
    z, cx, cy = appdemo.camera(3.4, [CLICK], W, H, 1.7)
    left, top, right, bottom = appdemo.box(z, cx, cy, W, H)
    assert left >= 0 and top >= 0 and right <= W and bottom <= H
    assert (right - left) / (bottom - top) == pytest.approx(W / H)


@pytest.mark.parametrize("canvas,clip,frame", [((1080, 1920), (390, 844), "phone"), ((1920, 1080), (1920, 1080), "browser"), ((1080, 1080), (1080, 2400), "none")])
def test_screen_fits_the_canvas_and_keeps_the_clip_shape(canvas, clip, frame):
    place = appdemo.layout(canvas, clip, frame)
    assert place["x"] >= 0 and place["y"] >= 0
    assert place["x"] + place["w"] <= canvas[0] and place["y"] + place["h"] <= canvas[1]
    assert place["w"] % 2 == 0 and place["h"] % 2 == 0
    assert place["w"] / place["h"] == pytest.approx(clip[0] / clip[1], rel=0.01)


def test_length_must_match_the_confirmed_brief():
    assert appdemo.check_length(30, 30) is None and appdemo.check_length(38, 30) is None
    assert "confirmed brief" in appdemo.check_length(45, 30)
    assert appdemo.check_length(10, 30)


def test_colours_are_checked():
    assert appdemo.hex_rgb("#0f172a") == (15, 23, 42)
    with pytest.raises(appdemo.AppDemoError):
        appdemo.hex_rgb("navy")


def test_drawn_frame_has_the_canvas_size_and_a_rounded_mask():
    pytest.importorskip("numpy")
    pytest.importorskip("PIL")
    place = appdemo.layout((1080, 1920), (390, 844), "phone")
    image, mask = appdemo.drawn((1080, 1920), place, "phone", (15, 23, 42))
    assert image.size == (1080, 1920) and mask.size == (place["w"], place["h"])
    assert mask.getpixel((0, 0)) == 0 and mask.getpixel((place["w"] // 2, place["h"] // 2)) == 255


UI = """<hierarchy><node text="" resource-id="" content-desc="" bounds="[0,0][1080,2400]"/>
<node text="Network &amp; internet" resource-id="android:id/title" content-desc="" bounds="[100,500][600,600]"/>
<node text="" resource-id="com.x:id/row" content-desc="Network row" bounds="[0,480][1080,620]"/>
<node text="Display" resource-id="android:id/title" content-desc="" bounds="[100,700][400,780]"/></hierarchy>"""


def test_taps_find_the_smallest_element_by_text_id_or_description():
    nodes = android.screen_nodes(UI)
    assert (android.find_node(nodes, {"text": "Network & internet"})["x"], android.find_node(nodes, {"text": "Network & internet"})["y"]) == (350, 550)
    assert android.find_node(nodes, {"desc": "Network row"})["y"] == 550
    with pytest.raises(android.AndroidError, match="nothing on screen"):
        android.find_node(nodes, {"text": "Bluetooth"})
    with pytest.raises(android.AndroidError, match="close matches: Network & internet"):
        android.find_node(nodes, {"text": "network"})


def test_screen_text_feeds_the_privacy_scan():
    text = android.screen_text(android.screen_nodes('<hierarchy><node text="jane@example.com" content-desc="" bounds="[0,0][5,5]"/></hierarchy>'))
    assert android.web.scan_sensitive(text)


def test_typed_text_is_escaped_for_adb():
    assert android.escape_input_text("Ship it") == "Ship%sit"
    assert android.escape_input_text("a&b;c") == r"a\&b\;c"


def test_android_steps_are_checked_before_a_device_is_used():
    ok = [{"do": "launch", "package": "com.android.settings"}, {"do": "tap", "text": "Display"}, {"do": "tap", "x": 5, "y": 6}, {"do": "key", "name": "BACK"}]
    assert android.validate_steps(ok) == []
    bad = android.validate_steps([{"do": "tap"}, {"do": "launch", "package": "settings"}, {"do": "key", "name": "POWER"}, {"do": "swipe", "from": [1, 2]}])
    assert any("give text, id, desc" in line for line in bad)
    assert any("package name" in line for line in bad)
    assert any("name must be one of" in line for line in bad)
    assert any("missing to" in line for line in bad)


def test_sdk_roots_prefer_the_environment_then_the_default_folder(tmp_path):
    roots = android.sdk_roots({"ANDROID_HOME": "/a", "ANDROID_SDK_ROOT": "/b"}, tmp_path)
    assert [str(r) for r in roots[:2]] == ["/a", "/b"] and tmp_path / "Android" / "Sdk" in roots
    (tmp_path / "Android" / "Sdk" / "platform-tools").mkdir(parents=True)
    (tmp_path / "Android" / "Sdk" / "platform-tools" / "adb").write_text("")
    assert android.find_tool("adb", "platform-tools/adb", android.sdk_roots({}, tmp_path)).endswith("platform-tools/adb")


def test_an_empty_screen_dump_is_a_parse_error_the_device_retries_on():
    import xml.etree.ElementTree as ET

    with pytest.raises(ET.ParseError):
        android.screen_nodes("")


def test_a_cut_moves_events_to_the_cuts_own_clock():
    events = [{"t": 2.0, "do": "click", "x": 1, "y": 1}, {"t": 10.0, "do": "click", "x": 1, "y": 1}, {"t": 30.0, "do": "shot"}]
    kept = appdemo.trim_events(events, 8.0, 20.0)
    assert [e["t"] for e in kept] == [2.0]
    assert [e["t"] for e in appdemo.trim_events(events, 0.0, None)] == [2.0, 10.0, 30.0]


def test_privacy_findings_name_the_step():
    nodes = android.screen_nodes('<hierarchy><node text="jane@example.com" content-desc="" bounds="[0,0][5,5]"/></hierarchy>')
    assert android.scan(nodes, 3, "tap", [])[0].startswith("step 3 (tap): email address")
    assert android.scan(nodes, 3, "tap", ["jane@example.com"]) == []


def test_a_bad_clip_stops_compose_with_an_error_and_leaves_no_ffmpeg_running(tmp_path):
    pytest.importorskip("numpy")
    pytest.importorskip("PIL")
    import shutil
    import subprocess

    if not shutil.which("ffmpeg"):
        pytest.skip("ffmpeg missing")
    clip = tmp_path / "bad.mp4"
    clip.write_bytes(b"not a video")
    with pytest.raises((appdemo.AppDemoError, subprocess.CalledProcessError)):
        appdemo.compose(clip, [], tmp_path / "out.mp4", "9:16", "phone", "#0f172a", 1.7, 30, None)
