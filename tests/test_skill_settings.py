"""Each skill checks the stack.json / preferences.json keys it reads (shared _skill_settings.py)."""
from __future__ import annotations

import hashlib
import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "templates" / "skill" / "scripts" / "_skill_settings.py"
SETUP = ROOT / "skills" / "heyeddi-setup" / "scripts"


def _module():
    spec = importlib.util.spec_from_file_location("skill_settings_under_test", TEMPLATE)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


S = _module()


def _manifests() -> list[Path]:
    return sorted(ROOT.glob("skills/*/manifest.json"))


def _git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def _repo(tmp_path: Path, stack: dict | None) -> Path:
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    if stack is not None:
        (repo / ".heyeddi").mkdir()
        (repo / ".heyeddi" / "stack.json").write_text(json.dumps(stack), encoding="utf-8")
    return repo


def _skill(tmp_path: Path, keys: list[str]) -> Path:
    skill = tmp_path / "skills" / "demo"
    (skill / "scripts").mkdir(parents=True)
    (skill / "manifest.json").write_text(json.dumps({"skill": "demo", "settings": keys}), encoding="utf-8")
    (skill / "scripts" / "_skill_settings.py").write_bytes(TEMPLATE.read_bytes())
    return skill


def _run_check(skill: Path, repo: Path, home: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(skill / "scripts" / "_skill_settings.py"), "--project-root", str(repo)],
        capture_output=True, text=True, env={"HEYEDDI_HOME": str(home), "PATH": "/usr/bin:/bin"}, check=False,
    )


@pytest.fixture()
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    folder = tmp_path / "home"
    folder.mkdir()
    monkeypatch.setenv("HEYEDDI_HOME", str(folder))
    return folder


def test_every_declared_key_is_registered() -> None:
    bad = []
    for manifest in _manifests():
        for key in json.loads(manifest.read_text(encoding="utf-8")).get("settings", []):
            if key not in S.KEYS:
                bad.append(f"{manifest.parent.name}: {key}")
    assert not bad, "manifest settings name keys missing from _skill_settings.KEYS: " + ", ".join(bad)


def test_every_skill_with_settings_ships_the_same_check_and_says_to_run_it() -> None:
    want = hashlib.sha256(TEMPLATE.read_bytes()).hexdigest()
    problems = []
    for manifest in _manifests():
        skill = manifest.parent
        if not json.loads(manifest.read_text(encoding="utf-8")).get("settings"):
            continue
        copy = skill / "scripts" / "_skill_settings.py"
        if not copy.is_file() or hashlib.sha256(copy.read_bytes()).hexdigest() != want:
            problems.append(f"{skill.name}: scripts/_skill_settings.py differs from the template")
        if f"{skill.name}/scripts/_skill_settings.py" not in (skill / "SKILL.md").read_text(encoding="utf-8"):
            problems.append(f"{skill.name}: SKILL.md does not tell the agent to run the settings check")
    assert not problems, "\n".join(problems)


def test_every_copy_anywhere_matches_the_template() -> None:
    want = TEMPLATE.read_bytes()
    stale = [str(p.relative_to(ROOT)) for p in ROOT.glob("skills/*/scripts/_skill_settings.py") if p.read_bytes() != want]
    assert not stale, f"copy templates/skill/scripts/_skill_settings.py over: {stale}"


def test_missing_stack_resolves_defaults_and_exits_zero(tmp_path: Path, home: Path) -> None:
    repo = _repo(tmp_path, None)
    skill = _skill(tmp_path, ["git.pr_base", "agent.preset", "api_port"])
    proc = _run_check(skill, repo, home)
    assert proc.returncode == 0, proc.stderr
    out = json.loads(proc.stdout)
    assert out["stack_json"] is None
    assert out["settings"]["agent.preset"] == {"value": "balanced", "source": "default"}
    assert out["settings"]["git.pr_base"]["value"] == "main"
    assert out["settings"]["api_port"] == {"value": 8090, "source": "default"}
    assert not (repo / ".heyeddi").exists(), "the check never writes"


def test_project_value_wins_and_is_marked_project(tmp_path: Path, home: Path) -> None:
    repo = _repo(tmp_path, {"git": {"pr_base": "dev"}, "communication": {"mode": "caveman"}})
    (home / "preferences.json").write_text(json.dumps({"communication": {"mode": "audhd"}}), encoding="utf-8")
    out = S.resolve(repo, ["git.pr_base", "communication.mode"])
    assert out["settings"]["git.pr_base"] == {"value": "dev", "source": "project"}
    assert out["settings"]["communication.mode"] == {"value": "caveman", "source": "project"}


def test_person_key_comes_from_preferences_but_project_key_does_not(tmp_path: Path, home: Path) -> None:
    repo = _repo(tmp_path, {})
    prefs = {"communication": {"mode": "audhd"}, "agent": {"preset": "autonomous"}}
    (home / "preferences.json").write_text(json.dumps(prefs), encoding="utf-8")
    out = S.resolve(repo, ["communication.mode", "agent.preset"])
    assert out["settings"]["communication.mode"] == {"value": "audhd", "source": "personal"}
    assert out["settings"]["agent.preset"] == {"value": "balanced", "source": "default"}


def test_invalid_value_exits_one_and_names_key_and_file(tmp_path: Path, home: Path) -> None:
    repo = _repo(tmp_path, {"agent": {"preset": "yolo"}})
    skill = _skill(tmp_path, ["agent.preset"])
    proc = _run_check(skill, repo, home)
    assert proc.returncode == 1
    assert "agent.preset must be one of cautious, balanced, autonomous" in proc.stderr
    assert "stack.json" in proc.stderr


def test_invalid_key_the_skill_does_not_read_does_not_block_it(tmp_path: Path, home: Path) -> None:
    repo = _repo(tmp_path, {"agent": {"preset": "yolo"}})
    skill = _skill(tmp_path, ["git.pr_base"])
    assert _run_check(skill, repo, home).returncode == 0


def test_worktree_without_stack_reads_main_checkout(tmp_path: Path, home: Path) -> None:
    repo = _repo(tmp_path, {"git": {"pr_base": "dev"}})
    (repo / ".gitignore").write_text(".heyeddi/\n", encoding="utf-8")
    _git(repo, "add", ".gitignore")
    _git(repo, "-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "init")
    wt = tmp_path / "wt"
    _git(repo, "worktree", "add", "-q", str(wt))
    assert S.find_stack(wt) == (repo / ".heyeddi" / "stack.json").resolve()
    assert S.resolve(wt, ["git.pr_base"])["settings"]["git.pr_base"]["source"] == "project"


def test_validate_covers_keys_setup_used_to_reject() -> None:
    assert S.validate("agent.permissions", {"read_costly": "ask"}) is None
    assert S.validate("agent.permissions.read_costly", "auto") is None
    assert S.validate("targets", {"prod": ["acme-prod"]}) is None
    assert S.validate("targets.staging", ["acme-stg"]) is None
    assert S.validate("targets", {"qa": ["x"]}) is not None
    assert S.validate("web_port", 5173) is None
    assert S.validate("web_port", 70000) is not None
    assert S.validate("api_port", True) is not None
    assert S.validate("backends", ["fastapi", "firebase"]) is None
    assert S.validate("frontend", "react") is not None
    assert S.validate("tools", {}) == "unknown key: tools"


def test_check_all_lists_unknown_keys_and_invalid_legacy(tmp_path: Path, home: Path) -> None:
    repo = _repo(tmp_path, {"tools": {"x": 1}, "agent": {"commit": "maybe"}, "frontend": "vue"})
    out = S.check_all(repo)
    assert out["unknown"] == ["tools.x"]
    assert any("agent.commit" in line for line in out["invalid"])
    assert out["settings"]["frontend"] == {"value": "vue", "source": "project"}


def _setup(script: str, repo: Path, home: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SETUP / script), "--project-root", str(repo), *args],
        capture_output=True, text=True, check=False,
        env={"HEYEDDI_HOME": str(home), "PATH": "/usr/bin:/bin"},
    )


def test_write_setup_refuses_invalid_merge_stack(tmp_path: Path, home: Path) -> None:
    repo = _repo(tmp_path, None)
    proc = _setup("write_setup.py", repo, home, "--merge-stack", "--json", '{"web_port": "5173"}')
    assert proc.returncode == 1
    assert "web_port must be a port number" in proc.stderr
    assert not (repo / ".heyeddi" / "stack.json").exists()


def test_write_setup_accepts_read_costly_and_targets(tmp_path: Path, home: Path) -> None:
    repo = _repo(tmp_path, None)
    patch = {"agent": {"permissions": {"read_costly": "auto"}}, "targets": {"prod": ["acme-prod"]}}
    proc = _setup("write_setup.py", repo, home, "--merge-stack", "--json", json.dumps(patch))
    assert proc.returncode == 0, proc.stderr
    stack = json.loads((repo / ".heyeddi" / "stack.json").read_text(encoding="utf-8"))
    assert stack["targets"] == {"prod": ["acme-prod"]}


def test_verify_setup_check_fails_on_invalid_value(tmp_path: Path, home: Path) -> None:
    repo = _repo(tmp_path, None)
    assert _setup("write_setup.py", repo, home, "--defaults").returncode == 0
    path = repo / ".heyeddi" / "stack.json"
    stack = json.loads(path.read_text(encoding="utf-8"))
    stack["design"]["penpot"] = "sometimes"
    path.write_text(json.dumps(stack), encoding="utf-8")
    proc = _setup("verify_setup.py", repo, home, "--check")
    assert proc.returncode == 1
    assert "design.penpot must be one of auto, on, off" in proc.stderr


def test_verify_setup_skill_shows_that_skills_keys(tmp_path: Path, home: Path) -> None:
    repo = _repo(tmp_path, {"git": {"pr_base": "dev"}})
    proc = _setup("verify_setup.py", repo, home, "--skill", "engineering-excellence")
    assert proc.returncode == 0, proc.stderr
    out = json.loads(proc.stdout)
    assert out["settings"] == {
        "git.pr_base": {"value": "dev", "source": "project"},
        "ai": {"value": {}, "source": "default"},
        "map": {"value": {}, "source": "default"},
    }


AI_ROW = {
    "model": "model-a",
    "thinking": ["off", "low", "high"],
    "input_usd": 0.3,
    "output_usd": 2.5,
    "checked": "2026-12-07",
}


def _ai(**row_changes) -> dict:
    row = {**AI_ROW, **row_changes}
    return {"provider": "acme", "max_age_days": 30, "providers": {"acme": {"docs": "https://acme.test/models", "tiers": {"route": row}}}}


def test_ai_key_takes_models_per_provider_and_tier() -> None:
    assert S.validate("ai", _ai()) is None
    assert S.validate("ai", _ai(sunset="2027-01-31", note="effort list not read")) is None
    assert S.validate("ai", {}) is None


@pytest.mark.parametrize(
    ("value", "words"),
    [
        (_ai(model=""), "model"),
        (_ai(thinking=["off", "loud"]), "thinking"),
        (_ai(thinking=[]), "thinking"),
        (_ai(input_usd=0), "input_usd"),
        (_ai(output_usd="cheap"), "output_usd"),
        (_ai(checked="last week"), "checked"),
        (_ai(sunset="soon"), "sunset"),
        ({**_ai(), "max_age_days": 0}, "max_age_days"),
        ({**_ai(), "providers": {"acme": {"docs": "http://acme.test", "tiers": {}}}}, "docs"),
        ({**_ai(), "providers": {"acme": {"tiers": {"huge": AI_ROW}}}}, "huge"),
        ({**_ai(), "extra": 1}, "extra"),
    ],
)
def test_ai_key_names_what_is_wrong(value: dict, words: str) -> None:
    problem = S.validate("ai", value)
    assert problem and problem.startswith("ai must be") and words in problem


def test_write_setup_merges_an_ai_patch_and_refuses_a_bad_one(tmp_path: Path, home: Path) -> None:
    repo = _repo(tmp_path, {"communication": {"mode": "direct"}})
    ok = _setup("write_setup.py", repo, home, "--json", json.dumps({"ai": _ai()}))
    assert ok.returncode == 0, ok.stderr
    stack = json.loads((repo / ".heyeddi" / "stack.json").read_text(encoding="utf-8"))
    assert stack["ai"]["providers"]["acme"]["tiers"]["route"]["model"] == "model-a"
    assert stack["communication"]["mode"] == "direct"
    bad = _setup("write_setup.py", repo, home, "--json", json.dumps({"ai": _ai(thinking=["loud"])}))
    assert bad.returncode == 1 and "ai must be" in bad.stderr
