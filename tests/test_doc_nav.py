"""doc_nav.py: sources come from stack.json map, remote pages are cached and rebuilt on drift. No network."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "heyeddi" / "scripts" / "doc_nav.py"
spec = importlib.util.spec_from_file_location("doc_nav", SCRIPT)
nav = importlib.util.module_from_spec(spec)
spec.loader.exec_module(nav)

INDEX = "# Docs\n- [Scroll for Vue](https://docs.example.com/vue-scroll): scroll\n- [Spring](https://docs.example.com/spring): spring options\n"
PAGE = "# Spring\nintro\n## Options\nstiffness\n```\n# not a heading\n```\n## Other\nx\n"


@pytest.fixture
def project(tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    root = tmp_path / "repo"
    (root / ".heyeddi").mkdir(parents=True)
    (root / "docs").mkdir()
    (root / "docs" / "a.md").write_text(PAGE)
    (root / "docs" / "b.md").write_text("# Testing\nrun pytest\n")
    (root / ".heyeddi" / "stack.json").write_text(json.dumps({"map": {
        "docs": {"path": "docs", "about": "local docs"},
        "ext": {"url": "https://docs.example.com/llms.txt", "about": "remote docs"},
    }}))
    return root


class Net:
    """Stands in for the network: serves bodies with an ETag and counts requests."""

    def __init__(self, monkeypatch):
        self.pages = {"https://docs.example.com/llms.txt": INDEX, "https://docs.example.com/spring": PAGE}
        self.calls: list[tuple[str, bool]] = []
        monkeypatch.setattr(nav, "_get", self.get)

    def get(self, url, hosts, meta=None):
        self.calls.append((url, bool(meta)))
        body = self.pages[url]
        tag = f'"{hash(body)}"'
        if meta and meta.get("etag") == tag:
            return 304, "", {}
        return 200, body, {"ETag": tag}


def run(project, *argv):
    return nav.run(nav.build_parser().parse_args(["--project-root", str(project), *argv]), project)


def test_remote_hosts_come_only_from_the_map(project, monkeypatch):
    Net(monkeypatch)
    hosts = nav.allowed_hosts(nav.load_map(project))
    assert hosts == {"docs.example.com"}
    with pytest.raises(ValueError, match="map entry"):
        nav.fetch("https://evil.com/x", hosts)
    with pytest.raises(ValueError):
        nav.fetch("http://docs.example.com/x", hosts)


def test_a_cached_page_is_not_fetched_again_inside_the_ttl(project, monkeypatch):
    net = Net(monkeypatch)
    hosts = nav.allowed_hosts(nav.load_map(project))
    assert nav.fetch("https://docs.example.com/spring", hosts)[1] == "fetched"
    assert nav.fetch("https://docs.example.com/spring", hosts)[1] == "cached"
    assert len(net.calls) == 1


def test_an_old_cache_is_revalidated_and_a_304_keeps_it(project, monkeypatch):
    net = Net(monkeypatch)
    hosts = nav.allowed_hosts(nav.load_map(project))
    nav.fetch("https://docs.example.com/spring", hosts)
    monkeypatch.setattr(nav, "TTL", -1)
    assert nav.fetch("https://docs.example.com/spring", hosts)[1] == "unchanged"
    assert net.calls[-1][1] is True


def test_a_section_miss_refetches_once_and_finds_the_new_heading(project, monkeypatch, capsys):
    net = Net(monkeypatch)
    assert run(project, "outline", "ext:/spring") == 0
    net.pages["https://docs.example.com/spring"] = PAGE + "## Bounce\nnew\n"
    assert run(project, "section", "ext:/spring", "Bounce") == 0
    out = capsys.readouterr()
    assert "new" in out.out and "refetched" in out.err


def test_check_reports_drift_and_refresh_rebuilds(project, monkeypatch, capsys):
    net = Net(monkeypatch)
    assert run(project, "find", "ext", "spring") == 0
    assert run(project, "check") == 0
    net.pages["https://docs.example.com/llms.txt"] = INDEX + "- [New](https://docs.example.com/new): n\n"
    assert run(project, "check") == 1
    assert "refresh ext" in capsys.readouterr().out
    assert run(project, "refresh", "ext") == 0
    assert run(project, "check") == 0


def test_find_matches_every_word_in_the_remote_index(project, monkeypatch, capsys):
    Net(monkeypatch)
    run(project, "find", "ext", "vue", "scroll")
    assert "Scroll for Vue" in capsys.readouterr().out
    run(project, "find", "ext", "vue", "spring")
    assert "no match" in capsys.readouterr().out


def test_local_sources_are_read_live_with_outline_find_and_grep(project, capsys):
    run(project, "outline", "docs")
    assert "a.md" in capsys.readouterr().out
    run(project, "find", "docs", "options")
    assert "a.md:3  Options" in capsys.readouterr().out
    run(project, "grep", "docs", "pytest", "--context", "0")
    assert "== b.md" in capsys.readouterr().out
    (project / "docs" / "b.md").write_text("# Testing\nrun tox\n")
    run(project, "grep", "docs", "tox", "--context", "0")
    assert "tox" in capsys.readouterr().out


def test_paths_stay_inside_the_repo_and_skill_files_inside_their_skill(project):
    with pytest.raises(ValueError, match="outside"):
        nav.resolve(project, {}, "../../etc/passwd")
    skills = project / "skills" / "demo"
    (skills / "reference").mkdir(parents=True)
    (skills / "reference" / "x.md").write_text("# X\n")
    assert nav.resolve(project, {}, "skill:demo/reference/x.md")[0] == "local"
    with pytest.raises(ValueError):
        nav.resolve(project, {}, "skill:demo/../../repo/docs/a.md")


def test_outline_skips_headings_inside_code_fences():
    out = nav.outline(PAGE)
    assert "not a heading" not in out and "Options" in out


def test_the_script_runs_from_the_command_line(project):
    done = subprocess.run([sys.executable, str(SCRIPT), "--project-root", str(project), "list"], capture_output=True, text=True)
    assert done.returncode == 0 and "docs\tlocal" in done.stdout and "ext\tremote" in done.stdout


def test_a_redirect_to_another_host_is_refused_before_it_is_followed():
    handler = nav._SameHosts({"docs.example.com"})
    req = nav.urllib.request.Request("https://docs.example.com/a")
    for target in ("https://169.254.169.254/latest", "http://docs.example.com/b", "https://evil.com/x"):
        with pytest.raises(nav.urllib.error.URLError, match="refused"):
            handler.redirect_request(req, None, 302, "Found", {}, target)
    assert handler.redirect_request(req, None, 302, "Found", {}, "https://docs.example.com/b") is not None


def test_a_map_url_without_a_host_allows_nothing():
    assert nav.allowed_hosts({"x": {"url": "https:///nohost", "about": "x"}}) == set()
