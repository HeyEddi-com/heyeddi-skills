"""A single new page is easy to find by default: site_audit --page, and the finish check runs it."""
from __future__ import annotations

from pathlib import Path

from _skill_loader import REPO, load_skill_script

GOOD = """<!DOCTYPE html><html lang="en"><head><meta name="viewport" content="width=device-width">
<title>Invoice reminders for small workshops | Ledgerly</title>
<meta name="description" content="Ledgerly sends invoice reminders for small workshops and shows who has not paid yet.">
<meta property="og:title" content="Invoice reminders"><meta property="og:description" content="See who has not paid.">
<script type="application/ld+json">{"@context":"https://schema.org","@type":"SoftwareApplication","name":"Ledgerly"}</script>
</head><body><h1>Shipped. Still not paid.</h1><p>Invoice reminders for small workshops, sent for you.</p>
<p>%s</p></body></html>""" % ("See who owes you and send a reminder in one press. " * 4)


def _ids(html: str, **kw) -> dict[str, str]:
    site = load_skill_script("heyeddi-site-visibility", "site_audit")
    report = site.Report()
    site.audit_page(html, "page.html", report, **kw)
    return {f.id: f.severity for f in report.findings}


def test_a_short_finished_page_has_no_errors_and_lists_what_needs_the_domain() -> None:
    ids = _ids(GOOD)
    assert set(ids.values()) == {"info"}
    assert set(ids) == {"canonical-missing", "og-image-missing"}


def test_missing_basics_are_errors_on_a_page_we_make() -> None:
    bare = GOOD.replace("<meta property=\"og:title\"", "<meta name=\"x\"").split("<script")[0] + "</head><body><h1>Shipped</h1></body></html>"
    ids = _ids(bare)
    assert ids["schema-missing"] == ids["open-graph"] == "error"


def test_an_invented_address_fails() -> None:
    for url in ("https://example.com/", "https://www.example.org/x", "http://localhost:5173/"):
        assert _ids(GOOD.replace("</head>", f'<link rel="canonical" href="{url}"></head>'))["placeholder-address"] == "error"
    assert "placeholder-address" not in _ids(GOOD.replace("</head>", '<link rel="canonical" href="https://ledgerly.io/"></head>'))


def test_title_that_the_page_never_mentions_is_a_warning() -> None:
    assert _ids(GOOD.replace("Invoice reminders for small workshops | Ledgerly", "Accounting platform enterprise solutions"))["title-not-on-page"] == "warn"
    assert "title-not-on-page" not in _ids(GOOD)


def test_text_that_only_exists_after_scripts_run_is_an_error() -> None:
    assert _ids(GOOD, rendered_words=400)["needs-javascript"] == "error"
    assert "needs-javascript" not in _ids(GOOD, rendered_words=50)


def test_page_option_reads_one_file_and_skips_site_files(tmp_path: Path, capsys) -> None:
    site = load_skill_script("heyeddi-site-visibility", "site_audit")
    page = tmp_path / "hifi.html"
    page.write_text(GOOD, encoding="utf-8")
    assert site.main(["--page", str(page), "--check"]) == 0
    out = capsys.readouterr().out
    assert "sitemap" not in out and "robots" not in out


def test_finish_check_reports_seo_by_mode() -> None:
    audit = load_skill_script("visual-auditor", "audit_premium")
    bare = "<html><body><h1>Hi</h1></body></html>"
    errors, warns = audit.seo(bare, "persuade", 1)
    assert any("title-missing" in e for e in errors)
    errors, warns = audit.seo(bare, "read", 1)
    assert errors == [] and any("title-missing" in w for w in warns)
    assert audit.seo(bare, "operate", 1) == ([], [])


def test_finish_check_says_so_when_the_seo_skill_is_not_installed(monkeypatch, tmp_path: Path) -> None:
    audit = load_skill_script("visual-auditor", "audit_premium")
    monkeypatch.setattr(audit, "SITE_AUDIT", tmp_path / "missing.py")
    errors, warns = audit.seo(GOOD, "persuade", 50)
    assert errors == [] and "not checked" in warns[0]


def test_design_and_copy_rules_ask_for_it() -> None:
    read = lambda *p: REPO.joinpath("skills", *p).read_text(encoding="utf-8")  # noqa: E731
    assert "be-found.md" in read("heyeddi-copy", "SKILL.md") and "be-found.md" in read("taste-penpot", "SKILL.md")
    assert "be-found.md" in read("heyeddi-copy", "reference", "pain-first.md")
    rules = read("heyeddi-copy", "reference", "be-found.md")
    assert "site_audit.py" in rules and "--page" in rules
