"""heyeddi-gtm-pricing: price scan, artifact spec, registration, guided decision link."""
from __future__ import annotations

import json
from pathlib import Path

from _skill_loader import load_skill_script

ROOT = Path(__file__).resolve().parents[1]
SKILL = "heyeddi-gtm-pricing"
scan = load_skill_script(SKILL, "price_scan")
checker = load_skill_script(SKILL, "check_artifacts")
HEADER = "competitor,plan,price,period,url,date_read,currency"


def csv_file(tmp_path, rows):
    path = tmp_path / "prices.csv"
    path.write_text(HEADER + "\n" + "\n".join(rows) + "\n")
    return path


def run(tmp_path, rows, mine=None, today="2026-12-19"):
    data = scan.load(csv_file(tmp_path, rows), scan.datetime.strptime(today, "%Y-%m-%d").date(), 90)
    return data, scan.summarize(data["rows"], mine, "USD")


def test_periods_become_a_price_per_month(tmp_path):
    data, _ = run(tmp_path, [
        "A,Team,49,month,https://a.test/p,2026-12-01,USD",
        "B,Team,480,year,https://b.test/p,2026-12-01,USD",
        "C,Free,0,free,https://c.test/p,2026-12-01,USD",
        "D,Setup,500,once,https://d.test/p,2026-12-01,USD",
    ])
    assert [r["per_month"] for r in data["rows"]] == [49.0, 40.0, 0.0]
    assert data["one_time"][0]["price"] == 500.0


def test_spread_and_position_never_a_recommendation(tmp_path):
    rows = [f"V{i},Pro,{p},month,https://v{i}.test/p,2026-12-01,USD" for i, p in enumerate([20, 30, 40, 50, 60])]
    _, summary = run(tmp_path, rows, mine=45)
    usd = summary["USD"]
    assert (usd["min"], usd["median"], usd["max"]) == (20, 40, 60)
    assert usd["vs_median"] == 1.12 and usd["cheaper_than"] == "2 of 5 paid plans"
    assert "caution" not in usd
    assert "recommend" not in json.dumps(summary).lower()


def test_flags_rows_with_no_source_a_stale_read_or_a_bad_value(tmp_path):
    data, _ = run(tmp_path, [
        "A,Pro,20,month,,2026-12-01,USD",
        "B,Pro,20,month,https://b.test/p,2026-01-01,USD",
        "C,Pro,lots,month,https://c.test/p,2026-12-01,USD",
        "D,Pro,20,fortnight,https://d.test/p,2026-12-01,USD",
        "E,Pro,20,month,https://e.test/p,2027-01-01,USD",
    ])
    problems = " | ".join(f["problem"] for f in data["flags"])
    for text in ("no URL", "days ago", "not a number", "fortnight", "in the future"):
        assert text in problems


def test_currencies_are_never_mixed_and_a_small_sample_is_called_small(tmp_path):
    _, summary = run(tmp_path, ["A,Pro,20,month,https://a.test,2026-12-01,USD", "B,Pro,30,month,https://b.test,2026-12-01,EUR"])
    assert set(summary) == {"EUR", "USD"}
    assert "fewer than 5" in summary["USD"]["caution"]


def test_cli_exit_codes(tmp_path):
    assert scan.main([str(tmp_path / "none.csv")]) == 2
    bad = tmp_path / "bad.csv"
    bad.write_text("competitor,plan\nA,B\n")
    assert scan.main([str(bad)]) == 2
    assert scan.main([str(csv_file(tmp_path, ["A,Pro,20,month,https://a.test,2026-12-01,USD"]))]) == 0


def test_checker_wants_a_pending_decision_section(tmp_path):
    spec = json.loads((ROOT / "skills" / SKILL / "scripts" / "artifacts.json").read_text())
    root = tmp_path / ".heyeddi" / "docs" / "gtm" / "pricing"
    root.mkdir(parents=True)
    (root / "options.md").write_text("# Options\n\n## Options\nAssumption: three tiers. Validate: ask five buyers\n\n## Pick\nOne\n")
    result = checker.check(tmp_path, spec, present_only=True)
    assert result["errors"] == 3  # Wrong if, Cheapest test, Decision


def test_registered_and_every_gtm_skill_points_at_the_guided_decision():
    pack = json.loads((ROOT / "packs" / "heyeddi-growth.json").read_text())
    assert SKILL in pack["own"] and SKILL in pack["skills"]
    assert (ROOT / "plugins" / "heyeddi-growth" / "skills" / SKILL / "SKILL.md").is_file()
    assert SKILL in [s["name"] for s in json.loads((ROOT / "skills-registry.json").read_text())["skills"]]
    assert (ROOT / "skills" / "heyeddi-gtm" / "reference" / "guided-decision.md").is_file()
    for name in ("heyeddi-gtm", "heyeddi-gtm-leads", "heyeddi-gtm-outbound", "heyeddi-gtm-content", "heyeddi-gtm-growth", "heyeddi-gtm-research", SKILL):
        assert "reference/guided-decision.md" in (ROOT / "skills" / name / "SKILL.md").read_text(), name


def test_guided_decision_keeps_its_five_steps_and_the_cap_on_questions():
    text = (ROOT / "skills" / "heyeddi-gtm" / "reference" / "guided-decision.md").read_text()
    for step in ("Restate", "Ask at most 3 questions", "Give 2 or 3 options", "Challenge the pick", "Stop for the person's decision"):
        assert step in text
