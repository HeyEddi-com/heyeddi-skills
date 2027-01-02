"""heyeddi-site-visibility: where third-party pages mention the brand or only a competitor."""
from __future__ import annotations

import json

import pytest

from _skill_loader import load_skill_script

mentions = load_skill_script("heyeddi-site-visibility", "mention_check")

FILLER = "<p>" + "word " * 100 + "</p>"
RIVALS = [("Rival", "rival.com")]


def page(body: str) -> str:
    return f"<html><body>{body}{FILLER}</body></html>"


def check(url: str, html: str, status: int = 200) -> dict:
    return mentions.check_page(url, status, html, ["Acme Tool"], "acme.dev", RIVALS)


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        ('<a href="https://docs.acme.dev/x">Acme Tool</a> and Rival', "linked"),
        ("<p>We like ACME tool and Rival.</p>", "unlinked"),
        ('<a href="https://www.rival.com">the best one</a>', "gap"),
        ("<p>Nothing about anyone. Rivalry and AcmeToolbox do not count.</p>", "absent"),
    ],
)
def test_status_says_what_the_page_does(body, expected):
    assert check("https://blog.example.com/best-tools", page(body))["status"] == expected


def test_names_inside_scripts_do_not_count():
    assert check("https://x.com/a", page("<script>var a='Acme Tool'</script>"))["status"] == "absent"


@pytest.mark.parametrize(("status", "html"), [(403, ""), (200, "<div id='app'></div>")])
def test_a_page_that_cannot_be_read_is_never_reported_as_absent(status, html):
    assert check("https://reddit.com/r/x", html, status)["status"] == "unread"


def test_own_and_competitor_sites_are_not_opportunities():
    assert check("https://acme.dev/blog", page("Acme Tool"))["status"] == "own"
    assert check("https://rival.com/vs", page("Acme Tool"))["status"] == "competitor_site"


@pytest.mark.parametrize(
    ("url", "kind"),
    [
        ("https://www.reddit.com/r/devops/1", "community"),
        ("https://youtu.be/abc", "video"),
        ("https://www.g2.com/products/rival", "review-or-directory"),
        ("https://github.com/a/awesome-ci", "list"),
        ("https://blog.example.com/10-best-ci-tools", "list"),
        ("https://en.wikipedia.org/wiki/CI", "encyclopedia"),
        ("https://news.example.com/story", "article"),
    ],
)
def test_kind_of_source(url, kind):
    assert mentions.kind_of(url) == kind


def test_report_orders_the_easiest_work_first():
    pages = {
        "https://a.example/1": (200, page("Rival")),
        "https://b.example/2": (200, page("Acme Tool")),
        "https://c.example/3": (403, ""),
    }
    report = mentions.run(list(pages), ["Acme Tool"], "acme.dev", RIVALS, fetcher=pages.__getitem__)
    assert [r["status"] for r in report["pages"]] == ["unlinked", "gap", "unread"]
    assert report["counts"] == {"unlinked": 1, "gap": 1, "unread": 1}


@pytest.mark.parametrize("url", ["file:///etc/passwd", "http://127.0.0.1/x", "http://10.0.0.5/", "http://169.254.169.254/latest", "http://[::1]/"])
def test_urls_from_search_results_cannot_reach_local_addresses(url):
    assert mentions.fetch(url) == (0, "")


def test_cli_reads_a_url_file(tmp_path, capsys, monkeypatch):
    urls = tmp_path / "urls.txt"
    urls.write_text("# buyer search\nhttps://a.example/1\nhttps://a.example/1\n\n")
    monkeypatch.setattr(mentions, "fetch", lambda url: (200, page("Rival")))
    code = mentions.main(["--brand", "Acme Tool", "--domain", "https://www.acme.dev/", "--competitor", "Rival=rival.com", "--urls", str(urls), "--json"])
    data = json.loads(capsys.readouterr().out)
    assert code == 0 and data["counts"] == {"gap": 1}


def test_a_competitor_named_like_a_word_needs_its_capital():
    rivals = [("Notion", "notion.so")]
    prose = mentions.check_page("https://x.com/a", 200, page("<p>No notion of state.</p>"), ["Acme Tool"], "acme.dev", rivals)
    named_one = mentions.check_page("https://x.com/b", 200, page("<p>We moved to Notion.</p>"), ["Acme Tool"], "acme.dev", rivals)
    assert (prose["status"], named_one["status"]) == ("absent", "gap")


def test_other_sellers_sites_are_not_targets():
    pages = {"https://blog.vendor.io/best-tools": (200, page("Rival"))}
    report = mentions.run(list(pages), ["Acme Tool"], "acme.dev", RIVALS, fetcher=pages.__getitem__, rival_domains=["vendor.io"])
    assert report["counts"] == {"competitor_site": 1}


def test_cli_takes_rival_domains(tmp_path, capsys, monkeypatch):
    urls = tmp_path / "urls.txt"
    urls.write_text("https://vendor.io/list\n")
    monkeypatch.setattr(mentions, "fetch", lambda url: (200, page("Rival")))
    mentions.main(["--brand", "Acme Tool", "--domain", "acme.dev", "--rival-domain", "https://www.vendor.io/", "--urls", str(urls), "--json"])
    assert json.loads(capsys.readouterr().out)["counts"] == {"competitor_site": 1}


@pytest.mark.parametrize("url", ["https://sourceforge.net/software/ai-workspaces/", "https://slashdot.org/software/ai-workspaces/"])
def test_software_directories_are_directories(url):
    assert mentions.kind_of(url) == "review-or-directory"


@pytest.mark.parametrize(
    "head",
    [
        '<meta name="author" content="Ana Ruiz">',
        '<script type="application/ld+json">{"@graph":[{"@type":"Article","author":{"@type":"Person","name":"Ana Ruiz"}}]}</script>',
        '<script type="application/ld+json">[{"author":[{"name":"Ana Ruiz"}]}]</script>',
        '<a rel="author" href="/team/ana">Ana Ruiz</a>',
        '<span itemprop="author"><link itemprop="name" content="Ana Ruiz"></span>',
    ],
)
def test_the_writer_of_a_page_is_named(head):
    assert check("https://mag.example.com/story", page(head + "Rival"))["author"] == "Ana Ruiz"


def test_bad_structured_data_does_not_stop_the_check():
    row = check("https://mag.example.com/a", page('<script type="application/ld+json">{not json</script>Rival'))
    assert row["status"] == "gap" and "author" not in row


def test_only_contacts_the_page_publishes_are_listed():
    body = '<a href="mailto:tips@mag.example.com?subject=x">tips</a> <a href="/contact">c</a> <a href="/write-for-us/">w</a> <a href="https://other.com/contact">o</a> Rival'
    row = check("https://mag.example.com/story", page(body))
    assert row["contacts"] == ["tips@mag.example.com", "https://mag.example.com/contact", "https://mag.example.com/write-for-us/"]


def test_people_are_grouped_and_the_busiest_come_first():
    def by(name):
        return (200, page(f'<meta name="author" content="{name}">Rival'))

    pages = {"https://a.example/1": by("Bo"), "https://b.example/2": by("Ana"), "https://b.example/3": by("Ana"), "https://rival.com/4": by("Rival Staff")}
    report = mentions.run(list(pages), ["Acme Tool"], "acme.dev", RIVALS, fetcher=pages.__getitem__)
    assert [(p["name"], p["site"], len(p["pages"])) for p in report["people"]] == [("Ana", "b.example", 2), ("Bo", "a.example", 1)]
    assert "Ana (b.example)" in mentions.format_text(report)


def test_a_competitors_own_channel_is_not_a_person_to_ask():
    pages = {"https://youtube.com/watch?v=1": (200, page('<link itemprop="name" content="Rival">Rival'))}
    assert mentions.run(list(pages), ["Acme Tool"], "acme.dev", RIVALS, fetcher=pages.__getitem__)["people"] == []
