"""heyeddi-gtm-research: outlier finder, artifact spec, registration."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from _skill_loader import load_skill_script

ROOT = Path(__file__).resolve().parents[1]
SKILL = "heyeddi-gtm-research"
outliers = load_skill_script(SKILL, "outliers")
checker = load_skill_script(SKILL, "check_artifacts")


def write_csv(tmp_path, rows, header="account,url,views,date,hook"):
    path = tmp_path / "videos.csv"
    path.write_text(header + "\n" + "\n".join(rows) + "\n")
    return path


def steady(account, views, n=6):
    return [f"{account},https://x.test/{account}/{i},{views},2026-12-0{i + 1}," for i in range(n)]


@pytest.mark.parametrize("raw,expected", [("12,400", 12400), ("12.4K", 12400), ("1.2M", 1_200_000), ("980", 980), ("", None), ("n/a", None), ("-5", None)])
def test_parse_views(raw, expected):
    assert outliers.parse_views(raw) == expected


def test_outlier_is_measured_against_its_own_account(tmp_path):
    rows = steady("small", 2000) + steady("big", 190_000)
    rows.append("small,https://x.test/small/hit,40K,2026-12-10,Stop doing this")
    rows.append("big,https://x.test/big/ok,200K,2026-12-10,")
    rows_, _ = outliers.load(write_csv(tmp_path, rows))
    result = outliers.find(rows_, 3.0, 5)
    urls = [o["url"] for o in result["outliers"]]
    assert urls == ["https://x.test/small/hit"]
    assert result["outliers"][0]["ratio"] == 20.0
    assert result["outliers"][0]["hook"] == "Stop doing this"


def test_account_with_too_few_posts_is_listed_not_scored(tmp_path):
    rows = steady("tiny", 100, n=3) + ["tiny,https://x.test/tiny/hit,90000,,"]
    rows_, _ = outliers.load(write_csv(tmp_path, rows))
    result = outliers.find(rows_, 3.0, 5)
    assert result["outliers"] == []
    assert result["too_few_posts"] == {"tiny": 4}


def test_bad_rows_are_counted_not_guessed(tmp_path):
    rows = steady("a", 1000) + ["a,https://x.test/a/0,5000,,", "a,https://x.test/a/bad,lots,,", ",https://x.test/none,10,,"]
    rows_, skipped = outliers.load(write_csv(tmp_path, rows))
    assert skipped == {"unreadable_views": 1, "duplicate_url": 1, "no_account": 1}
    assert len(rows_) == 6


def test_missing_column_is_an_error(tmp_path):
    with pytest.raises(ValueError, match="views"):
        outliers.load(write_csv(tmp_path, ["a,b"], header="account,url"))


def test_cli_exit_codes(tmp_path, capsys):
    assert outliers.main([str(tmp_path / "nope.csv")]) == 2
    path = write_csv(tmp_path, steady("a", 1000) + ["a,https://x.test/a/hit,9000,,"])
    assert outliers.main([str(path), "--format", "csv"]) == 0
    assert "https://x.test/a/hit" in capsys.readouterr().out


def test_checker_accepts_a_written_file_and_flags_missing_headings(tmp_path):
    spec = json.loads((ROOT / "skills" / SKILL / "scripts" / "artifacts.json").read_text())
    root = tmp_path / ".heyeddi" / "docs" / "gtm" / "research"
    root.mkdir(parents=True)
    (root / "intent-signals.md").write_text("# Intent\nStatus: draft | Updated: 2026-12-19 | Owner: me\n\n## Buying moments\nEvidence: hiring (source: https://example.com/jobs, 2026-12-19)\n")
    result = checker.check(tmp_path, spec, present_only=True)
    assert result["errors"] == 3
    assert result["evidence"] == 1
    assert all(f["file"] == "research/intent-signals.md" for f in result["findings"])


def test_checker_passes_when_no_file_is_written_yet(tmp_path):
    spec = json.loads((ROOT / "skills" / SKILL / "scripts" / "artifacts.json").read_text())
    assert checker.check(tmp_path, spec)["errors"] == 0


def test_skill_is_registered_everywhere_it_must_be():
    pack = json.loads((ROOT / "packs" / "heyeddi-growth.json").read_text())
    assert SKILL in pack["own"] and SKILL in pack["skills"]
    assert (ROOT / "plugins" / "heyeddi-growth" / "skills" / SKILL / "SKILL.md").is_file()
    assert SKILL in (ROOT / "skills.sh.json").read_text()
    assert SKILL in [s["name"] for s in json.loads((ROOT / "skills-registry.json").read_text())["skills"]]
    assert f"`{SKILL}`" in (ROOT / "README.md").read_text()


def test_no_reference_tells_the_agent_to_send_or_pay():
    text = "\n".join(p.read_text() for p in (ROOT / "skills" / SKILL).rglob("*.md")).lower()
    assert "never** post, reply, like, follow, connect, dm, or send" in text
