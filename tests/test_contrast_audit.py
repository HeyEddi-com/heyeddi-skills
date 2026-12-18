"""Tests for visual-auditor contrast math and fixture probe."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from _skill_loader import REPO, load_skill_script


def test_contrast_math_green_on_green_fails_aa() -> None:
    cm = load_skill_script("visual-auditor", "_contrast_math")
    contrast_ratio = cm.contrast_ratio
    parse_css_color = cm.parse_css_color
    required_ratio = cm.required_ratio

    fg = parse_css_color("#16a34a")
    bg = parse_css_color("#22c55e")
    assert fg and bg
    ratio = contrast_ratio(fg, bg)
    assert ratio < required_ratio(16, 400)


def test_contrast_math_black_on_white_passes() -> None:
    cm = load_skill_script("visual-auditor", "_contrast_math")
    contrast_ratio = cm.contrast_ratio
    parse_css_color = cm.parse_css_color
    required_ratio = cm.required_ratio

    fg = parse_css_color("#111827")
    bg = parse_css_color("#ffffff")
    assert fg and bg
    assert contrast_ratio(fg, bg) >= required_ratio(16, 400)


def test_fixture_html_reports_contrast_errors() -> None:
    fixture = REPO / "skills" / "visual-auditor" / "fixtures" / "contrast-violations.html"
    script = REPO / "skills" / "visual-auditor" / "scripts" / "audit_contrast.py"
    if not fixture.is_file():
        return
    try:
        import playwright  # noqa: F401
    except ImportError:
        return

    result = subprocess.run(
        [
            sys.executable,
            str(script),
            "--fixture",
            str(fixture),
            "--route",
            "/",
            "--widths",
            "375",
            "--project-root",
            str(REPO / "fixtures" / "sample-vue-app"),
        ],
        capture_output=True,
        text=True,
        cwd=script.parent,
    )
    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["errors"] >= 1
    assert any(v.get("code") == "same-hue-low-contrast" for v in payload.get("violations", []))


def test_fixture_check_exits_nonzero() -> None:
    fixture = REPO / "skills" / "visual-auditor" / "fixtures" / "contrast-violations.html"
    script = REPO / "skills" / "visual-auditor" / "scripts" / "audit_contrast.py"
    try:
        import playwright  # noqa: F401
    except ImportError:
        return
    result = subprocess.run(
        [
            sys.executable,
            str(script),
            "--fixture",
            str(fixture),
            "--route",
            "/",
            "--widths",
            "375",
            "--check",
            "--project-root",
            str(REPO / "fixtures" / "sample-vue-app"),
        ],
        cwd=script.parent,
    )
    assert result.returncode == 1


def test_probe_counts_the_elements_own_background() -> None:
    """A white button on a black section is black-on-white, not black-on-black."""
    import pytest

    sync_api = pytest.importorskip("playwright.sync_api")
    probe = (REPO / "skills" / "visual-auditor" / "scripts" / "contrast_probe.js").read_text(encoding="utf-8")
    html = """
    <body style="margin:0;background:#000">
      <section style="background:#000;padding:40px">
        <a href="#" style="display:inline-block;background:#fff;color:#000;padding:12px 20px;font:16px sans-serif">Agenda</a>
      </section>
    </body>
    """
    with sync_api.sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception as exc:  # browser binary not installed
            pytest.skip(f"chromium not available: {exc}")
        page = browser.new_page()
        page.set_content(html)
        result = page.evaluate(f"() => {{ {probe}\n return runContrastProbe(); }}")
        browser.close()
    errors = [v for v in result.get("violations", []) if v.get("severity") == "error"]
    assert errors == [], errors
