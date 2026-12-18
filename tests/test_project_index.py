"""stack.json is the project index: commands, test layers, key files. It is checked, detected and shown at session start."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEYEDDI = ROOT / "skills" / "heyeddi" / "scripts"
sys.path.insert(0, str(HEYEDDI))
sys.path.insert(0, str(ROOT / "templates" / "skill" / "scripts"))

import _index  # noqa: E402
import _profile  # noqa: E402
import _skill_settings as settings  # noqa: E402
import heyeddi_session_start as session  # noqa: E402


def test_commands_and_map_validate() -> None:
    assert settings.validate("commands", {"install": "uv sync", "lint": "ruff check ."}) is None
    assert "non-empty command" in settings.validate("commands", {"lint": ""})
    assert "testing.layers.unit" in settings.validate("commands", {"unit": "pytest"}), "tests live in testing.layers"
    assert settings.validate("map", {"architecture": {"path": "docs/a.md", "about": "how it fits"}}) is None
    assert "relative to the repo" in settings.validate("map", {"x": {"path": "../a.md", "about": "x"}})
    assert "relative to the repo" in settings.validate("map", {"x": {"path": "/etc/passwd", "about": "x"}})
    assert "about" in settings.validate("map", {"x": {"path": "a.md"}})
    assert settings.validate("map.architecture", {"path": "a.md", "about": "x"}) is None
    assert settings.validate("project", {"about": "A skills hub", "kind": "library"}) is None


def test_detection_reads_commands_and_files_that_exist(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text(json.dumps({"scripts": {"dev": "vite", "build": "vite build", "lint": "eslint .", "weird": "x"}}))
    (tmp_path / "README.md").write_text("# App\n")
    (tmp_path / "tests").mkdir()
    (tmp_path / "fixtures" / "demo").mkdir(parents=True)
    (tmp_path / "fixtures" / "demo" / "package.json").write_text(json.dumps({"scripts": {"build": "demo"}, "dependencies": {"flutter": "1"}}))
    found = _profile.detect(tmp_path)
    assert found["commands"] == {"install": "npm install", "dev": "npm run dev", "build": "npm run build", "lint": "npm run lint"}
    assert set(found["map"]) == {"readme", "tests"} and found["map"]["readme"]["path"] == "README.md"
    assert "flutter" not in found["project"]["stacks"], "a fixture is not this project"
    assert found["evidence"]["commands.build"] == "package.json"


def test_uv_and_pytest_give_the_real_commands(tmp_path: Path) -> None:
    (tmp_path / "pyproject.toml").write_text('[project]\nname="x"\n[dependency-groups]\ndev=["pytest","ruff"]\n')
    (tmp_path / "uv.lock").write_text("")
    found = _profile.detect(tmp_path)
    assert found["testing"]["layers"]["unit"]["command"] == "uv run pytest"
    assert found["commands"] == {"install": "uv sync", "lint": "uv run ruff check ."}


def test_gaps_name_the_key_that_fills_them_and_dangling_paths_are_problems(tmp_path: Path) -> None:
    assert [g.split(" ")[0] for g in _index.gaps({})] == ["project.about", "testing.layers", "commands", "map.architecture"]
    full = {"project": {"about": "x"}, "testing": {"layers": {"unit": {"command": "t"}}}, "commands": {"install": "i"},
            "map": {"architecture": {"path": "A.md", "about": "x"}}}
    assert _index.gaps(full) == []
    assert "A.md does not exist" in _index.problems(tmp_path, full)[0]
    (tmp_path / "A.md").write_text("real")
    assert _index.problems(tmp_path, full) == []
    escape = {"map": {"x": {"path": "../outside", "about": "x"}}}
    assert "does not exist" in _index.problems(tmp_path, escape)[0], "a path leaving the repo is never read"


def test_session_start_shows_how_to_run_test_and_where_to_look(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "arch.md").write_text("The api writes through the store.\n")
    (tmp_path / ".heyeddi").mkdir()
    (tmp_path / ".heyeddi" / "stack.json").write_text(json.dumps({
        "project": {"about": "Invoices for freelancers", "kind": "api", "stacks": ["fastapi"]},
        "commands": {"install": "uv sync", "dev": "uv run fastapi dev"},
        "testing": {
            "layers": {"unit": {"command": "uv run pytest -n 2"}, "smoke": {"command": "uv run pytest tests/smoke"}},
            "environments": {"local": {"layers": ["unit", "smoke"]}, "staging": {"layers": ["smoke"], "login": "STAGING_TEST_USER"}},
        },
        "environments": {"local": {"kind": "local", "access": "full"}, "staging": {"kind": "staging", "access": "read-only"}},
        "map": {"architecture": {"path": "docs/arch.md", "about": "how the api and store fit"}},
    }))
    text = session.project_brief(tmp_path)
    assert text and "Invoices for freelancers" in text
    assert "install: `uv sync`" in text and "unit: `uv run pytest -n 2`" in text
    assert "staging runs smoke (login: STAGING_TEST_USER)" in text
    assert "architecture: docs/arch.md (how the api and store fit)" in text
    assert "Not written down yet" not in text
    (tmp_path / ".heyeddi" / "stack.json").write_text(json.dumps({"project": {"kind": "api", "stacks": []}}))
    assert "Not written down yet: project.about" in session.project_brief(tmp_path)


def test_a_map_entry_has_a_path_or_a_url_but_not_both(tmp_path):
    import importlib.util
    spec = importlib.util.spec_from_file_location("ss", Path(__file__).resolve().parents[1] / "templates" / "skill" / "scripts" / "_skill_settings.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    ok = {"a": {"path": "docs", "about": "x"}, "b": {"url": "https://docs.example.com/llms.txt", "about": "y"}}
    assert mod._check_map(ok) is None
    assert mod._check_map({"a": {"path": "docs", "url": "https://x.dev/", "about": "x"}})
    assert mod._check_map({"a": {"about": "x"}})
    assert mod._check_map({"a": {"url": "http://x.dev/llms.txt", "about": "x"}})
    assert mod._check_map({"a": {"url": "https://x.dev/llms.txt"}})


def test_a_motion_dependency_adds_the_motion_docs_source(tmp_path):
    (tmp_path / "package.json").write_text(json.dumps({"dependencies": {"motion-v": "^1.0.0"}}))
    row = _profile.detect(tmp_path)["map"]["motion"]
    assert row["url"] == "https://motion.dev/llms.txt" and "path" not in row
    (tmp_path / "package.json").write_text(json.dumps({"dependencies": {"vue": "^3"}}))
    assert "motion" not in _profile.detect(tmp_path)["map"]
