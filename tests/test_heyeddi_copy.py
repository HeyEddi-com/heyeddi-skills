"""heyeddi-copy: messaging file, missing facts, stranger test measures, and its place beside the other skills."""
from __future__ import annotations

import json
import re
from pathlib import Path

from _skill_loader import load_skill_script

ROOT = Path(__file__).resolve().parents[1]
SKILL = "heyeddi-copy"
copy = load_skill_script(SKILL, "copy")

MESSAGING = """# Messaging
Promise: Review every pull request and run its CI, on one bill.
Reader: A developer on a small team who opens pull requests
Known to this reader: PR, CI
Story: Assumed: skip for now

## Names
| Write it as | Never write | What it is, in plain words |
|-------------|-------------|----------------------------|
| HeyEddi | Hey Eddi, Heyeddi | The company |

## Plain words
| Term | Plain words | Action |
|------|-------------|--------|
| overflow mode | when your GitHub minutes run out, jobs move to our servers | explain |
| sealed pipeline jobs | jobs that run in a locked box | avoid |
| ATS | applicant tracking system | explain |

## Proof
| Claim | Source | Date | May be public |
|-------|--------|------|---------------|
| Median review cost $0.18 | https://example.test/method | 2026-11-29 | yes |
"""


def project(tmp_path: Path, filled: bool = True) -> Path:
    copy.cmd_init(type("A", (), {"root": str(tmp_path)})())
    if filled:
        (tmp_path / ".heyeddi" / "brand" / "messaging.md").write_text(MESSAGING)
    return tmp_path


def run(args: list[str]) -> int:
    return copy.main(args)


def test_init_creates_messaging_and_never_overwrites(tmp_path):
    project(tmp_path, filled=False)
    f = tmp_path / ".heyeddi" / "brand" / "messaging.md"
    assert f.is_file() and (tmp_path / ".heyeddi" / "brand" / "copy").is_dir()
    f.write_text("mine")
    copy.cmd_init(type("A", (), {"root": str(tmp_path)})())
    assert f.read_text() == "mine"


def test_gaps_on_the_template_asks_three_with_a_recommendation(tmp_path):
    project(tmp_path, filled=False)
    data = copy.collect_gaps(tmp_path)
    assert data["missing"] == 5 and len(data["ask_now"]) == 3
    assert all(g["recommended"] for g in data["ask_now"])
    assert data["ask_later"][-1]["id"] == "story" and data["ask_later"][-1]["optional"]


def test_gaps_clear_when_filled_and_assumed_story_is_reported(tmp_path):
    project(tmp_path)
    data = copy.collect_gaps(tmp_path)
    assert data["missing"] == 0 and data["assumed_not_confirmed"] == ["story"]


def test_gaps_without_the_file_exits_two(tmp_path):
    assert run(["--root", str(tmp_path), "gaps"]) == 2


def test_unexplained_acronyms_are_found_and_explained_ones_are_not():
    text = "Paste a job description. We sync with your ATS. Later, JD means job description. The JD helps."
    found = {a["acronym"]: a["explained"] for a in copy.acronym_findings(text, {"AI"})}
    assert found["ATS"] is False and found["JD"] is True


def test_known_acronyms_come_from_the_messaging_file(tmp_path):
    project(tmp_path)
    assert {"PR", "CI", "API"} <= copy.known_acronyms(tmp_path)


def test_plain_words_hits_and_avoid_errors(tmp_path):
    project(tmp_path)
    text = "Turn on overflow mode today. Sealed pipeline jobs run for you."
    r = copy.analyse(text, tmp_path, "en")
    assert not r["ok"]
    assert any("sealed pipeline jobs" in e for e in r["errors"])
    assert any("overflow mode" in e for e in r["errors"])  # unexplained in the first screen


def test_an_explained_term_in_the_first_screen_is_fine(tmp_path):
    project(tmp_path)
    r = copy.analyse("Overflow mode means when your GitHub minutes run out, jobs move to our servers. Turn it on in settings.", tmp_path, "en")
    assert r["ok"], r["errors"]


def test_wrong_product_names_are_flagged(tmp_path):
    project(tmp_path)
    r = copy.analyse("Hey Eddi reviews code. Heyeddi runs your jobs. HeyEddi never merges anything for you.", tmp_path, "en")
    assert [w["found"] for w in r["wrong_names"]] == ["Hey Eddi", "Heyeddi"]
    assert not r["ok"]


def test_numbers_need_a_source_nearby():
    flagged = copy.unsourced_numbers("The median pull request cost $0.18.\n\nIt is fast and simple to set up and use.")
    assert len(flagged) == 1
    ok = copy.unsourced_numbers("The median pull request cost $0.18, counted on 29 November 2026 (source: https://example.test/method).")
    assert ok == []


def test_reading_ease_is_higher_for_short_plain_sentences():
    plain = copy.reading("The cat sat on the mat. The dog ran to the park. We like to play.", "en")
    dense = copy.reading("Organisational interoperability necessitates comprehensive standardisation of authentication mechanisms throughout heterogeneous infrastructures.", "en")
    assert plain["reading_ease"] > 80 > dense["reading_ease"]
    assert copy.reading("El gato come pescado en la casa. El perro corre por el parque.", "es")["reading_ease"] > 60


def test_long_sentences_are_counted():
    long_s = " ".join(["word"] * 30) + "."
    assert copy.reading(" ".join([long_s] * 3), "en")["long_sentences_over_25"] == 3


def test_html_text_drops_scripts_and_styles():
    t = copy.visible_text("<html><style>a{}</style><script>var x=1</script><h1>Hello there</h1><p>Plain words.</p></html>")
    assert "var x" not in t and "Hello there" in t and "Plain words." in t


def test_check_exit_codes(tmp_path, capsys):
    project(tmp_path)
    good = tmp_path / "good.md"
    good.write_text("# Review every pull request\n\nHeyEddi points to the exact line it is talking about. It never merges for you.\n")
    bad = tmp_path / "bad.md"
    bad.write_text("# Hey Eddi\n\nSealed pipeline jobs run on every push, so you can relax and ship.\n")
    assert run(["--root", str(tmp_path), "check", str(good), "--check"]) == 0
    assert run(["--root", str(tmp_path), "check", str(bad), "--check"]) == 1
    assert run(["--root", str(tmp_path), "check", str(bad)]) == 0
    assert run(["--root", str(tmp_path), "check", str(tmp_path / "nope.md")]) == 2
    capsys.readouterr()


def test_check_reports_the_first_screen_questions(tmp_path, capsys):
    project(tmp_path)
    f = tmp_path / "p.md"
    f.write_text("HeyEddi reviews your pull requests and points to the exact line it is talking about.\n")
    capsys.readouterr()
    run(["--root", str(tmp_path), "check", str(f)])
    out = json.loads(capsys.readouterr().out)
    assert out["first_screen_questions"] == ["Who is this for?", "What does it do, in words a stranger knows?", "What do I do next?"]
    assert "HeyEddi reviews" in out["first_screen_text"]


def test_a_page_with_no_visible_text_exits_two(tmp_path):
    f = tmp_path / "empty.html"
    f.write_text('<html><body><div id="app"></div><script>x()</script></body></html>')
    assert run(["--root", str(tmp_path), "check", str(f)]) == 2


def test_check_refuses_non_http_addresses(tmp_path):
    assert run(["--root", str(tmp_path), "check", "file:///etc/passwd"]) == 2


# ---- the skill's text and its place beside the other skills ----

def text(*parts: str) -> str:
    return (ROOT / "skills" / "/".join(parts)).read_text()


def test_the_skill_never_publishes_and_never_invents():
    t = text(SKILL, "SKILL.md")
    assert "Never publish, post, send, schedule or edit a live page" in t
    assert "Never invent" in t and "[FACT NEEDED" in t


def test_every_reference_in_the_skill_exists():
    t = text(SKILL, "SKILL.md")
    for rel in set(re.findall(r"`(reference/[a-z-]+\.md)`", t)):
        assert (ROOT / "skills" / SKILL / rel).is_file(), rel


def test_the_designer_and_the_gtm_content_skill_point_at_the_copywriter():
    assert "heyeddi-copy" in text("heyeddi-brand", "SKILL.md")
    assert "heyeddi-copy" in text("heyeddi-gtm-content", "SKILL.md")
    assert "heyeddi-copy" in text("heyeddi", "SKILL.md")


def test_images_and_video_stay_installable_alone():
    for name in ("heyeddi-images", "heyeddi-video"):
        assert "@heyeddi-copy" not in text(name, "SKILL.md")


def test_the_copy_skill_is_in_the_designer_pack():
    pack = json.loads((ROOT / "packs" / "heyeddi-designer.json").read_text())
    assert SKILL in pack["own"] and SKILL in pack["skills"]
