"""Package model: homes, requirements, generated files, and the stack.json blocks that describe a project."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "lib"))
import packages as pk  # noqa: E402

TEMPLATE = ROOT / "templates" / "skill" / "scripts"
sys.path.insert(0, str(TEMPLATE))
import _skill_settings as settings  # noqa: E402

HEYEDDI_SCRIPTS = ROOT / "skills" / "heyeddi" / "scripts"
sys.path.insert(0, str(HEYEDDI_SCRIPTS))
import _connectors  # noqa: E402
import _data_routes  # noqa: E402
import docs_sync  # noqa: E402
import _inventory  # noqa: E402
import _overlap  # noqa: E402
import _profile  # noqa: E402
import _suggest  # noqa: E402


def test_every_skill_has_exactly_one_home() -> None:
    assert pk.problems(pk.load_packs()) == []


def test_requires_are_acyclic_and_bundles_start_with_dependencies() -> None:
    packs = pk.load_packs()
    for pid in packs:
        order = pk.closure(packs, pid)
        assert order[-1] == pid
        for i, name in enumerate(order):
            assert set(packs[name]["requires"]) <= set(order[:i]), (pid, name)


def test_cycle_is_reported() -> None:
    packs = {"a": {"requires": ["b"], "own": []}, "b": {"requires": ["a"], "own": []}}
    with pytest.raises(ValueError, match="cycle"):
        pk.closure(packs, "a")


def test_core_stands_alone_and_stays_the_always_on_spine() -> None:
    core = pk.load_packs()["core"]
    assert core["requires"] == []
    assert {"heyeddi", "heyeddi-setup", "heyeddi-local-first", "pre-merge-gate", "engineering-excellence", "heyeddi-communication"} <= set(core["own"])


def test_umbrella_ships_every_skill() -> None:
    packs = pk.load_packs()
    on_disk = {p.name for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").is_file()}
    assert set(packs["all"]["skills"]) == on_disk


def test_generated_files_are_current() -> None:
    proc = subprocess.run([sys.executable, str(ROOT / "scripts" / "build-packages.py"), "--check"], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr


def test_marketplaces_list_every_package() -> None:
    packs = pk.load_packs()
    for rel in (".claude-plugin/marketplace.json", ".cursor-plugin/marketplace.json"):
        names = {p["name"] for p in json.loads((ROOT / rel).read_text(encoding="utf-8"))["plugins"]}
        assert names == {p["plugin"] for p in packs.values()}, rel
    for pack in packs.values():
        manifest = json.loads((ROOT / "plugins" / pack["plugin"] / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        assert manifest["name"] == pack["plugin"] and manifest["version"] == pack["version"]


# ---- stack.json blocks -------------------------------------------------------------------------

GOOD = {
    "project": {"kind": "web-app", "stacks": ["vue", "fastapi"]},
    "skills": {"packages": ["core", "review"], "prefer": {"autonomy": "heyeddi"}, "overlap_policy": "explicit"},
    "environments": {
        "local": {"kind": "local", "url": "http://localhost:5173", "access": "full"},
        "staging": {"kind": "staging", "url": "https://stg.example.com", "branch": "dev", "access": "read-only", "login": "STAGING_TEST_USER"},
        "production": {"kind": "prod", "branch": "main"},
    },
    "deploy": {"strategy": "ci", "targets": {"production": {"method": "ci", "trigger": "merge:main", "approval": "user", "rollback": "redeploy the last tag"}}},
    "testing": {"layers": {"unit": {"command": "pytest"}}, "environments": {"staging": {"layers": ["smoke"], "login": "STAGING_TEST_USER"}}},
}


@pytest.mark.parametrize("key", list(GOOD))
def test_good_blocks_validate(key: str) -> None:
    assert settings.validate(key, GOOD[key]) is None


@pytest.mark.parametrize("path,value,fragment", [
    ("project.kind", "spaceship", "kind is one of"),
    ("environments.prod", {"kind": "prod", "access": "full"}, "only a local environment may be full"),
    ("environments.stg", {"kind": "staging", "url": "ftp://x"}, "url starts with"),
    ("deploy.targets.prod", {"method": "carrier-pigeon"}, "method is one of"),
    ("deploy.targets.prod", {"method": "ci", "surprise": 1}, "surprise"),
    ("testing.layers.vibes", {"command": "x"}, "layers are"),
    ("testing.layers.unit", {"paths": ["a"]}, "command"),
    ("testing.environments.stg", {"layers": ["telepathy"]}, "layers is a list"),
    ("skills.overlap_policy", "whatever", "overlap_policy is one of"),
    ("skills.prefer", {"autonomy": ""}, "prefer maps"),
])
def test_bad_values_name_the_field(path: str, value: object, fragment: str) -> None:
    problem = settings.validate(path, value)
    assert problem and fragment in problem, problem


def test_every_skill_copy_knows_the_new_keys() -> None:
    template = (TEMPLATE / "_skill_settings.py").read_bytes()
    stale = [str(p.relative_to(ROOT)) for p in ROOT.glob("skills/*/scripts/_skill_settings.py") if p.read_bytes() != template]
    assert not stale


# ---- inventory, overlaps, profile --------------------------------------------------------------

def _skill(folder: Path, name: str, description: str, author: str | None = None) -> None:
    (folder / name).mkdir(parents=True)
    extra = f"author: {author}\n" if author else ""
    (folder / name / "SKILL.md").write_text(f"---\nname: {name}\ndescription: {description}\n{extra}---\n# {name}\n", encoding="utf-8")


@pytest.fixture()
def machine(tmp_path: Path) -> tuple[Path, Path]:
    home, project = tmp_path / "home", tmp_path / "proj"
    project.mkdir()
    _skill(home / ".claude" / "skills", "heyeddi", "router", "HeyEddi-com")
    _skill(home / ".claude" / "skills", "heyeddi-orchestrator", "deprecated alias", "HeyEddi-com")
    _skill(home / ".claude" / "skills", "heyeddi-pr-review", "review a PR", "HeyEddi-com")
    plugin = home / ".claude" / "plugins" / "cache" / "mkt" / "superpowers" / "1.2.3"
    (plugin / ".claude-plugin").mkdir(parents=True)
    (plugin / ".claude-plugin" / "plugin.json").write_text('{"name": "superpowers"}', encoding="utf-8")
    for name in ("brainstorming", "using-git-worktrees", "test-driven-development", "requesting-code-review"):
        _skill(plugin / "skills", name, f"{name} helper")
    _skill(plugin / "skills", "totally-unrelated", "paints fences")
    # a removed copy and a second copy of one skill
    _skill(home / ".claude" / "plugins" / ".trash" / "x" / "skills", "brainstorming", "old copy")
    _skill(project / ".claude" / "skills", "heyeddi-pr-review", "a second install of the reviewer", "HeyEddi-com")
    return home, project


def test_scan_separates_heyeddi_from_third_party_and_skips_trash(machine: tuple[Path, Path]) -> None:
    home, project = machine
    inv = _inventory.scan(project, home, "all")
    qualified = {s["qualified"] for s in inv["skills"]}
    assert "superpowers:brainstorming" in qualified
    assert not any("old copy" in s["description"] for s in inv["skills"])
    assert inv["counts"]["heyeddi"] == 4  # heyeddi, orchestrator, pr-review twice (two paths)
    assert inv["packages"]["core"]["status"] == "partial"
    assert inv["packages"]["review"]["status"] == "partial"  # pr-respond missing


def test_overlaps_name_a_winner_and_flag_behavior_conflicts(machine: tuple[Path, Path]) -> None:
    home, project = machine
    inv = _inventory.scan(project, home, "all")
    out = _overlap.overlaps(inv["skills"])
    by_cap = {o["capability"]: o for o in out["overlaps"]}
    assert by_cap["autonomy"]["kind"] == "behavior-conflict"
    assert by_cap["autonomy"]["winner"] == "heyeddi" and "superpowers:brainstorming" in by_cap["autonomy"]["keep_for_explicit_use"]
    assert by_cap["worktrees"]["kind"] == "behavior-conflict"
    assert by_cap["code-review"]["winner"] == "heyeddi-pr-review"
    assert "router" not in by_cap, "heyeddi-orchestrator is an alias of heyeddi, not a second router"
    assert [d["skill"] for d in out["duplicates"]] == ["heyeddi-pr-review"]
    assert not any("totally-unrelated" in " ".join(o["skills"]) for o in out["overlaps"])


def test_prefer_and_policy_decide(machine: tuple[Path, Path]) -> None:
    home, project = machine
    skills = _inventory.scan(project, home, "all")["skills"]
    pick = {o["capability"]: o for o in _overlap.overlaps(skills, prefer={"code-review": "superpowers:requesting-code-review"})["overlaps"]}
    assert pick["code-review"]["winner"] == "superpowers:requesting-code-review" and pick["code-review"]["why"] == "skills.prefer"
    third = {o["capability"]: o for o in _overlap.overlaps(skills, policy="third_party")["overlaps"]}
    assert third["code-review"]["winner"] == "superpowers:requesting-code-review"
    assert third["autonomy"]["winner"] == "heyeddi", "always-on capabilities stay with HeyEddi whatever the policy says"
    explicit = {o["capability"]: o for o in _overlap.overlaps(skills, policy="explicit")["overlaps"]}
    assert explicit["code-review"]["winner"] is None


def test_third_party_only_overlaps_are_hidden_unless_asked() -> None:
    mk = lambda n: {"name": n, "qualified": n, "description": "", "origin": "third_party", "package": None, "path": f"/{n}", "version": None, "seen_in": [{"scope": "user"}], "source": "installed"}  # noqa: E731
    skills = [mk("docx"), mk("pdf")]
    assert _overlap.overlaps(skills)["overlaps"] == []
    assert len(_overlap.overlaps(skills, include_third_party_only=True)["overlaps"]) == 1


def test_profile_reads_files_and_names_its_evidence(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text(json.dumps({"dependencies": {"vue": "3", "quasar": "2"}, "devDependencies": {"vitest": "1", "@playwright/test": "1"}, "scripts": {"test": "vitest"}}))
    (tmp_path / "api").mkdir()
    (tmp_path / "api" / "pyproject.toml").write_text('[project]\ndependencies = ["fastapi", "pytest"]\n')
    (tmp_path / "firebase.json").write_text("{}")
    (tmp_path / ".github" / "workflows").mkdir(parents=True)
    (tmp_path / ".github" / "workflows" / "release.yml").write_text("jobs:\n  deploy:\n    steps:\n      - run: firebase deploy\n")
    stack = {"git": {"environments": {"production": "main", "staging": "dev"}}}
    prof = _profile.detect(tmp_path, stack)
    assert prof["project"]["kind"] == "web-app"
    assert {"vue", "fastapi", "firebase", "playwright"} <= set(prof["project"]["stacks"])
    assert prof["testing"]["layers"]["unit"]["command"] in ("npm test", "pytest")
    assert prof["testing"]["layers"]["e2e"]["command"] == "npx playwright test"
    assert prof["deploy"]["strategy"] == "ci"
    assert prof["environments"]["production"] == {"kind": "prod", "branch": "main", "access": "read-only"}
    assert prof["environments"]["local"]["access"] == "full"
    assert prof["evidence"]["vue"] == "package.json"
    for key in ("project", "environments", "testing", "deploy"):
        assert settings.validate(key, prof[key]) is None, key


def _run(*args: str, home: Path) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run([sys.executable, str(HEYEDDI_SCRIPTS / "skill_packages.py"), *args, "--home", str(home)], capture_output=True, text=True)
    assert proc.stdout or proc.returncode, proc.stderr
    return proc


def test_recommend_apply_and_check_round_trip(machine: tuple[Path, Path]) -> None:
    home, project = machine
    (project / ".heyeddi").mkdir()
    (project / ".heyeddi" / "stack.json").write_text(json.dumps({"git": {"environments": {"production": "main", "staging": "dev"}}}))
    (project / "package.json").write_text(json.dumps({"dependencies": {"vue": "3"}}))
    rec = json.loads(_run("recommend", "--project-root", str(project), "--scope", "all", home=home).stdout)
    assert rec["packages"]["vue-ui"]["status"] == "none"
    assert "heyeddi-pr-respond" in rec["install"]["missing_skills"]
    assert rec["suggested"]["winner_rule"] and all(s["relevant"] for s in rec["suggested"]["suggestions"])
    assert rec["stack_proposal"]["skills"]["packages"][0] == "core"
    dry = json.loads(_run("apply", "--project-root", str(project), home=home).stdout)
    assert dry["wrote"] is False and "project" in dry["added"]
    done = json.loads(_run("apply", "--project-root", str(project), "--write", "--accept-overlaps", home=home).stdout)
    assert done["wrote"] is True
    saved = json.loads((project / ".heyeddi" / "stack.json").read_text())
    assert saved["project"]["kind"] == "site" or saved["project"]["kind"] == "web-app"
    assert saved["skills"]["prefer"]["autonomy"] == "heyeddi"
    again = json.loads(_run("apply", "--project-root", str(project), "--write", home=home).stdout)
    assert again["added"] == [], "a second apply changes nothing"
    check = _run("check", "--project-root", str(project), home=home)
    assert json.loads(check.stdout)["ok"] is True


def test_check_flags_unsafe_deploy_and_read_only_gaps(tmp_path: Path) -> None:
    (tmp_path / ".heyeddi").mkdir()
    stack = {"environments": {"production": {"kind": "prod"}, "staging": {"kind": "staging", "access": "read-only"}},
             "deploy": {"targets": {"production": {"method": "ci", "approval": "auto"}, "qa": {"method": "manual"}}},
             "testing": {"environments": {"staging": {"layers": ["e2e"]}}}}
    (tmp_path / ".heyeddi" / "stack.json").write_text(json.dumps(stack))
    proc = _run("check", "--project-root", str(tmp_path), "--scope", "project", home=tmp_path)
    out = json.loads(proc.stdout)
    assert proc.returncode == 1 and not out["ok"]
    assert any("approval is auto on a prod" in p for p in out["problems"])
    assert any("deploy.targets.qa" in w for w in out["warnings"])
    assert any("read-only environment" in w for w in out["warnings"])


# ---- spec validation and export ----------------------------------------------------------------

def _load(script: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location(script.replace("-", "_"), ROOT / "scripts" / f"{script}.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_every_skill_meets_the_agent_skills_spec() -> None:
    validate = _load("validate-agent-skills")
    bad = {p.name: validate.check_skill(p)[0] for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").is_file()}
    assert {k: v for k, v in bad.items() if v} == {}


def test_validator_names_the_problem(tmp_path: Path) -> None:
    validate = _load("validate-agent-skills")
    folder = tmp_path / "Wrong_Name"
    folder.mkdir()
    (folder / "SKILL.md").write_text("---\nname: other\nversion: 1\n---\nbody\n")
    errors, warnings = validate.check_skill(folder)
    assert any("must equal the folder name" in e for e in errors)
    assert any("description is missing" in e for e in errors)
    assert any("'version'" in w for w in warnings)


def test_spec_clean_export_passes_the_strict_validator(tmp_path: Path) -> None:
    out = tmp_path / "core"
    run = subprocess.run([sys.executable, str(ROOT / "scripts" / "export-skills.py"), "--package", "core", "--out", str(out), "--spec-clean"], capture_output=True, text=True)
    assert run.returncode == 0, run.stderr
    strict = subprocess.run([sys.executable, str(ROOT / "scripts" / "validate-agent-skills.py"), "--skills-dir", str(out / "skills"), "--strict"], capture_output=True, text=True)
    assert strict.returncode == 0, strict.stdout
    assert "metadata:" in (out / "skills" / "heyeddi" / "SKILL.md").read_text()
    assert "version:" in (ROOT / "skills" / "heyeddi" / "SKILL.md").read_text(), "the SSOT keeps its fields"
    again = subprocess.run([sys.executable, str(ROOT / "scripts" / "export-skills.py"), "--package", "core", "--out", str(out)], capture_output=True, text=True)
    assert again.returncode == 1, "an export never writes into a folder that has files"


def test_install_script_resolves_a_package() -> None:
    proc = subprocess.run(["bash", "-c", "set -e; cd " + str(ROOT) + "; python3 - <<'PY'\nimport sys\nsys.path.insert(0,'scripts/lib')\nimport packages as pk\nprint(len(pk.bundle(pk.load_packs(),'ci')))\nPY"], capture_output=True, text=True)
    assert int(proc.stdout.strip()) == 16
    assert subprocess.run(["bash", "-n", str(ROOT / "scripts" / "install-skills.sh")]).returncode == 0


SUGGESTED = json.loads((ROOT / "skills/heyeddi/reference/suggested-skills.json").read_text(encoding="utf-8"))


def test_suggested_list_points_at_real_packages_routes_and_skills() -> None:
    packs = pk.load_packs()
    names = [e["plugin"] for e in SUGGESTED["plugins"]]
    assert len(names) == len(set(names))
    on_disk = {p.name for p in (ROOT / "skills").iterdir() if p.is_dir()}
    for e in SUGGESTED["plugins"]:
        assert e["relation"] in _suggest.RELATIONS, e["plugin"]
        assert set(e["pairs_with"]) <= set(packs), e["plugin"]
        assert set(e["routes"]) <= set(SUGGESTED["routes"]), e["plugin"]
        assert set(e["overlaps"]) <= on_disk, (e["plugin"], set(e["overlaps"]) - on_disk)
        if e["relation"] == "overlaps":
            assert e["overlaps"], e["plugin"]
        assert e["adds"] and e["use_when"], e["plugin"]


def test_suggest_marks_installed_and_puts_relevant_first() -> None:
    skills = [{"qualified": "sales:draft-outreach"}, {"qualified": "heyeddi-gtm"}]
    out = _suggest.suggest(skills, want={"gtm"})
    by = {s["plugin"]: s for s in out["suggestions"]}
    assert by["sales"]["status"] == "installed"
    assert by["marketing"]["status"] == "available" and by["marketing"]["relevant"]
    assert by["finance"]["status"] == "available" and not by["finance"]["relevant"]
    order = [s["plugin"] for s in out["suggestions"]]
    assert order.index("marketing") < order.index("finance") < order.index("sales")
    assert any(line.startswith("claude plugin install marketing@") for line in by["marketing"]["install"])
    assert _suggest.suggest(skills, want={"gtm"}, only_relevant=True)["suggestions"]
    assert all(s["relevant"] for s in _suggest.suggest(skills, want={"gtm"}, only_relevant=True)["suggestions"])


def test_packages_index_lists_suggestions_per_package() -> None:
    index = json.loads((ROOT / "skills/heyeddi/reference/packages.json").read_text(encoding="utf-8"))
    assert index["suggestedFile"] == "suggested-skills.json"
    assert "sales" in index["packages"]["gtm"]["suggests"]
    assert "finance" not in {p for v in index["packages"].values() for p in v["suggests"]}


def test_connectors_setting_validates_kind_and_access() -> None:
    assert settings.validate("connectors", {"crm": {"app": "hubspot", "access": "write"}, "email": {"access": "draft"}}) is None
    assert settings.validate("connectors.crm", {"app": "hubspot", "access": "read"}) is None
    assert "kinds are" in (settings.validate("connectors", {"fax": {"access": "read"}}) or "")
    assert "access is one of" in (settings.validate("connectors", {"crm": {"access": "send"}}) or "")
    assert settings.validate("connectors", {"crm": {"app": "hubspot", "token": "x"}}) is not None


def test_app_names_match_whole_words_only() -> None:
    assert _connectors.kind_of("plugin:sales:close") == ("crm", "close")
    assert _connectors.kind_of("mcp__google_calendar__list_events") == ("calendar", "google-calendar")
    assert _connectors.kind_of("mcp__hubspot__search_crm_objects") == ("crm", "hubspot")
    assert _connectors.kind_of("closed-source-thing") is None
    assert _connectors.kind_of("plugin:small-business:shopify") is None


def test_detect_reads_server_names_and_never_secrets(tmp_path: Path) -> None:
    home, project = tmp_path / "home", tmp_path / "project"
    (home / ".claude" / "plugins" / "p").mkdir(parents=True)
    project.mkdir()
    (project / ".mcp.json").write_text(json.dumps({"mcpServers": {"hubspot": {"command": "npx", "env": {"HUBSPOT_TOKEN": "pat-secret-value"}}}}))
    (home / ".claude" / "plugins" / "p" / ".mcp.json").write_text(json.dumps({"gmail": {"type": "http", "url": "https://example.test/mcp"}}))
    found = _connectors.detect(project, home)
    assert {(r["kind"], r["app"]) for r in found} == {("crm", "hubspot"), ("email", "gmail")}
    assert "pat-secret-value" not in json.dumps(found) and "example.test" not in json.dumps(found)


def test_connector_status_defaults_to_read_and_honours_stack() -> None:
    found = [{"kind": "crm", "app": "hubspot", "server": "hubspot", "file": "x"}]
    plain = _connectors.status({}, found)["kinds"]
    assert plain["crm"]["configured"] and plain["crm"]["access"] == "read"
    assert not plain["email"]["configured"] and plain["email"]["access"] == "none"
    stack = {"connectors": {"crm": {"access": "write"}, "email": {"app": "gmail", "access": "draft"}}}
    set_ = _connectors.status(stack, found)["kinds"]
    assert set_["crm"]["access"] == "write" and set_["email"]["app"] == "gmail" and set_["email"]["access"] == "draft"
    assert _connectors.status({"connectors": {"crm": {"access": "none"}}}, found)["kinds"]["crm"]["access"] == "none"


def test_connector_map_names_real_skills_and_kinds() -> None:
    data = json.loads((ROOT / "skills/heyeddi/reference/connectors.json").read_text(encoding="utf-8"))
    assert set(data["kinds"]) == set(settings.CONNECTOR_KINDS)
    apps = [a for k in data["kinds"].values() for a in k["apps"]]
    assert len(apps) == len(set(apps)), "one app belongs to one kind"
    for skill, uses in data["uses"].items():
        assert (ROOT / "skills" / skill / "SKILL.md").is_file(), skill
        assert set(uses) <= set(data["kinds"]), skill
        assert all(v["does"] and v["without"] for v in uses.values()), skill


def test_connected_apps_sections_match_the_map() -> None:
    proc = subprocess.run([sys.executable, str(ROOT / "scripts/sync-connected-apps.py"), "--check"], capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr


def test_no_skill_text_lets_a_connected_app_send_or_buy() -> None:
    for skill in json.loads((ROOT / "skills/heyeddi/reference/connectors.json").read_text(encoding="utf-8"))["uses"]:
        text = (ROOT / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
        assert "never sends, publishes, charges, deletes or spends" in text, skill


CONNECTORS = json.loads((ROOT / "skills/heyeddi/reference/connectors.json").read_text(encoding="utf-8"))


def test_data_types_match_the_settings_validator() -> None:
    assert tuple(CONNECTORS["data_types"]) == settings.DATA_TYPES
    for dtype, spec in CONNECTORS["data_types"].items():
        assert set(spec["kinds"]) <= set(settings.CONNECTOR_KINDS), dtype
        assert spec["write_needs"] in ("draft", "write"), dtype
        assert spec["repo"].startswith(".heyeddi/"), dtype


def test_data_setting_validates_places() -> None:
    assert settings.validate("data", {"leads": {"read_from": "crm", "write_to": "repo"}}) is None
    assert settings.validate("data.leads", {"write_to": "crm"}) is None
    assert "types are" in (settings.validate("data", {"gossip": {"read_from": "repo"}}) or "")
    assert "repo or a connector kind" in (settings.validate("data", {"leads": {"write_to": "fax"}}) or "")


def test_data_routes_read_from_confirmed_apps_and_write_to_the_repo_by_default() -> None:
    confirmed = {"crm": {"app": "hubspot", "how": "project MCP config"}}
    rows = {r["type"]: r for r in _data_routes.propose({}, confirmed)}
    assert rows["leads"]["read_from"] == "crm" and rows["leads"]["write_to"] == "repo"
    assert "connectors.crm.access to write" in rows["leads"]["why_write"]
    assert rows["metrics"]["read_from"] == "repo", "no analytics app confirmed"
    assert set(rows) == set(settings.DATA_TYPES)


def test_a_write_is_routed_to_an_app_only_when_stack_json_allows_it() -> None:
    confirmed = {"crm": {"app": "hubspot", "how": "stack.json connectors"}, "email": {"app": "gmail", "how": "stack.json connectors"}}
    stack = {"connectors": {"crm": {"app": "hubspot", "access": "write"}, "email": {"app": "gmail", "access": "draft"}}}
    rows = {r["type"]: r for r in _data_routes.propose(stack, confirmed)}
    assert rows["leads"]["write_to"] == "crm"
    assert rows["drafts"]["write_to"] == "email", "draft access is enough for drafts"
    assert rows["touches"]["write_to"] == "crm"
    stack["connectors"]["crm"]["access"] = "read"
    assert {r["type"]: r for r in _data_routes.propose(stack, confirmed)}["leads"]["write_to"] == "repo"
    stack["connectors"]["crm"]["access"] = "none"
    assert {r["type"]: r for r in _data_routes.propose(stack, confirmed)}["leads"]["read_from"] != "crm"


def test_existing_data_choices_are_never_overwritten() -> None:
    rows = _data_routes.propose({"data": {"leads": {"read_from": "repo", "write_to": "repo"}}}, {"crm": {"app": "hubspot", "how": "x"}})
    assert "leads" not in {r["type"] for r in rows}


def test_check_rejects_a_write_the_access_does_not_allow() -> None:
    errs, warns = _data_routes.problems({"connectors": {"crm": {"access": "read"}}, "data": {"leads": {"write_to": "crm"}}})
    assert any("access is read; write is needed" in e for e in errs)
    errs, _ = _data_routes.problems({"connectors": {"crm": {"access": "none"}}, "data": {"leads": {"read_from": "crm"}}})
    assert any("access is none" in e for e in errs)
    errs, warns = _data_routes.problems({"connectors": {"crm": {"access": "write"}}, "data": {"leads": {"write_to": "crm"}}})
    assert errs == [] and any("leaves the repository" in w for w in warns)


def _init(project: Path, home: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(HEYEDDI_SCRIPTS / "heyeddi_init.py"), "--project-root", str(project), "--home", str(home), *extra],
                          capture_output=True, text=True, timeout=180)


@pytest.fixture()
def fresh_project(tmp_path: Path) -> tuple[Path, Path]:
    project, home = tmp_path / "project", tmp_path / "home"
    project.mkdir()
    home.mkdir()
    subprocess.run(["git", "init", "-q", str(project)], check=True)
    (project / "package.json").write_text(json.dumps({"dependencies": {"vue": "3"}}))
    (project / ".mcp.json").write_text(json.dumps({"mcpServers": {"hubspot": {"command": "npx", "env": {"TOKEN": "secret-xyz"}}}}))
    return project, home


def test_init_dry_run_writes_nothing(fresh_project: tuple[Path, Path]) -> None:
    project, home = fresh_project
    before = sorted(p.name for p in project.iterdir())
    proc = _init(project, home, "--dry-run")
    assert proc.returncode == 0, proc.stderr
    out = json.loads(proc.stdout)
    assert [s["step"] for s in out["steps"]] == list(range(1, 10)) and out["dry_run"] is True
    assert sorted(p.name for p in project.iterdir()) == before


def test_init_sets_up_a_project_once_and_never_leaks_a_secret(fresh_project: tuple[Path, Path]) -> None:
    project, home = fresh_project
    first = _init(project, home, "--connected", "email=gmail")
    assert first.returncode == 0, first.stderr
    stack = json.loads((project / ".heyeddi" / "stack.json").read_text())
    assert stack["connectors"]["crm"] == {"app": "hubspot", "access": "read"}
    assert stack["connectors"]["email"] == {"app": "gmail", "access": "read"}
    assert stack["data"]["leads"] == {"read_from": "crm", "write_to": "repo"}
    assert set(stack["data"]) == set(settings.DATA_TYPES)
    assert "secret-xyz" not in json.dumps(stack) and "secret-xyz" not in first.stdout
    assert (project / "AGENTS.md").is_file()
    again = json.loads(_init(project, home, "--connected", "email=gmail").stdout)
    assert again["steps"][6]["added"] == [], "a second run changes nothing"


def test_init_follows_a_raised_access_only_with_redo_data(fresh_project: tuple[Path, Path]) -> None:
    project, home = fresh_project
    assert _init(project, home).returncode == 0
    path = project / ".heyeddi" / "stack.json"
    stack = json.loads(path.read_text())
    stack["connectors"]["crm"]["access"] = "write"
    path.write_text(json.dumps(stack))
    _init(project, home)
    assert json.loads(path.read_text())["data"]["leads"]["write_to"] == "repo", "saved choices are never overwritten"
    assert _init(project, home, "--redo-data").returncode == 0
    assert json.loads(path.read_text())["data"]["leads"]["write_to"] == "crm"


def test_init_rejects_a_bad_connected_flag(fresh_project: tuple[Path, Path]) -> None:
    project, home = fresh_project
    proc = _init(project, home, "--dry-run", "--connected", "fax=acme")
    assert proc.returncode != 0 and "KIND=APP" in (proc.stdout + proc.stderr)


def test_manifest_lists_init_and_the_new_commands() -> None:
    manifest = json.loads((ROOT / "skills/heyeddi/manifest.json").read_text(encoding="utf-8"))
    tools = {x["name"]: x for x in manifest["tools"]}
    assert "heyeddi_init" in tools
    assert {"suggest", "connectors"} <= set(tools["skill_packages"]["parameters"]["properties"]["command"]["enum"])
    assert {"connectors", "data"} <= set(manifest["settings"])


DOCS_MAP = json.loads((ROOT / "skills/heyeddi/reference/docs-map.json").read_text(encoding="utf-8"))


def test_docs_map_entries_are_complete_and_point_at_real_things() -> None:
    paths = [d["path"] for d in DOCS_MAP["docs"]]
    assert len(paths) == len(set(paths))
    for d in DOCS_MAP["docs"]:
        assert "scaffold" not in d, f"{d['path']}: no doc is created from a template"
        assert (ROOT / "skills" / d["owner"] / "SKILL.md").is_file(), d["owner"]
        assert d["purpose"] and d["update_when"] and isinstance(d["watch"], list), d["path"]
        if d.get("data"):
            assert d["data"] in settings.DATA_TYPES, d["path"]
    for skill in DOCS_MAP["registries"]["skills"]:
        assert (ROOT / "skills" / skill / "scripts" / "artifacts.json").is_file(), skill
    assert DOCS_MAP["marker"].startswith("<!--")
    assert not any(p.endswith("reuse-catalog.md") for p in paths), "a catalog nobody fills holds no facts"


def test_docs_are_built_only_for_wanted_packages_and_carry_their_data_route() -> None:
    stack = {"skills": {"packages": ["core", "product"]}, "data": {"backlog": {"read_from": "ticketing", "write_to": "repo"}}}
    by = {e["path"]: e for e in docs_sync.build(ROOT, stack)}
    assert ".heyeddi/docs/product/backlog.md" in by and ".heyeddi/docs/engineering/decisions.md" in by
    assert ".heyeddi/docs/ops/threat-model.md" not in by, "ops is not a wanted package"
    assert not [p for p in by if p.startswith(".heyeddi/docs/gtm/")], "gtm is not a wanted package"
    assert by[".heyeddi/docs/product/backlog.md"]["data"] == {"type": "backlog", "read_from": "ticketing", "write_to": "repo"}
    gtm = {e["path"]: e for e in docs_sync.build(ROOT, {"skills": {"packages": ["core", "gtm"]}})}
    assert gtm[".heyeddi/docs/gtm/icp.md"]["headings"]
    assert not [p for p in gtm if "<" in p]


def _docs(project: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(HEYEDDI_SCRIPTS / "docs_sync.py"), *args, "--project-root", str(project)], capture_output=True, text=True, timeout=120)


def _written(project: Path) -> list[str]:
    return sorted(p.relative_to(project).as_posix() for p in (project / ".heyeddi" / "docs").rglob("*") if p.is_file())


def test_init_creates_no_doc_from_a_template(fresh_project: tuple[Path, Path]) -> None:
    project, home = fresh_project
    assert _init(project, home).returncode == 0
    assert _written(project) == [".heyeddi/docs/README.md", ".heyeddi/docs/docs-map.json"], "only the map and its instructions"


def test_sync_keeps_notes_and_never_creates_or_overwrites(fresh_project: tuple[Path, Path]) -> None:
    project, home = fresh_project
    assert _init(project, home).returncode == 0
    readme = project / ".heyeddi/docs/README.md"
    readme.write_text(readme.read_text() + "\nMy own note.\n")
    out = json.loads(_docs(project, "sync").stdout)
    assert out["updated"] == [] and "My own note." in readme.read_text(), "text outside the markers is kept"
    assert _written(project) == [".heyeddi/docs/README.md", ".heyeddi/docs/docs-map.json"]


def test_check_reports_drift_generic_docs_and_stale_hints(fresh_project: tuple[Path, Path]) -> None:
    project, home = fresh_project
    assert _init(project, home).returncode == 0
    assert json.loads(_docs(project, "check").stdout)["ok"]
    (project / ".heyeddi/docs/README.md").write_text("# edited\n")
    eng = project / ".heyeddi/docs/engineering"
    eng.mkdir(parents=True)
    (eng / "architecture.md").write_text("# Architecture\n\nRead `.heyeddi/stack.json` and summarize here after `@project-engineering` scaffold.\n")
    (eng / "reuse-catalog.md").write_text("| *(empty: agent fills after audit)* | | |\n")
    proc = _docs(project, "check")
    bad = json.loads(proc.stdout)
    assert proc.returncode == 1 and not bad["ok"]
    assert ".heyeddi/docs/README.md" in bad["drift"]
    assert {".heyeddi/docs/engineering/architecture.md", ".heyeddi/docs/engineering/reuse-catalog.md"} <= set(bad["stubs"])
    assert "docs_sync.py sync" in bad["fix"] and "delete it" in bad["fix"]
    (eng / "architecture.md").write_text("# Architecture\n\nThe router sends every request to a skill script.\n")
    (eng / "reuse-catalog.md").unlink()
    _docs(project, "sync")
    assert json.loads(_docs(project, "check").stdout)["ok"]
    subprocess.run(["git", "-C", str(project), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(project), "-c", "user.name=t", "-c", "user.email=t@example.test", "commit", "-qm", "init"], check=True)
    (project / "src" / "router").mkdir(parents=True)
    (project / "src" / "router" / "index.ts").write_text("export {}")
    stale = json.loads(_docs(project, "check", "--since", "HEAD").stdout)["maybe_stale"]
    assert any(s["path"] == ".heyeddi/docs/engineering/architecture.md" for s in stale)


def test_check_fails_on_a_map_entry_that_points_at_nothing_and_lists_gaps(fresh_project: tuple[Path, Path]) -> None:
    project, home = fresh_project
    assert _init(project, home).returncode == 0
    stack = json.loads((project / ".heyeddi/stack.json").read_text())
    ok = json.loads(_docs(project, "check").stdout)
    assert ok["index"]["problems"] == [] and any(g.startswith("map.architecture") for g in ok["index"]["gaps"])
    stack["map"] = {"architecture": {"path": "docs/architecture.md", "about": "how the parts fit"}}
    (project / ".heyeddi/stack.json").write_text(json.dumps(stack))
    bad = json.loads(_docs(project, "check").stdout)
    assert not bad["ok"] and "docs/architecture.md does not exist" in bad["index"]["problems"][0]
    (project / "docs").mkdir()
    (project / "docs/architecture.md").write_text("")
    assert "is empty" in json.loads(_docs(project, "check").stdout)["index"]["problems"][0]
    (project / "docs/architecture.md").write_text("# Architecture\n\nViews call composables; composables call the api.\n")
    good = json.loads(_docs(project, "check").stdout)
    assert good["ok"] and not any(g.startswith("map.architecture") for g in good["index"]["gaps"])


def test_incomplete_docs_name_the_missing_headings(fresh_project: tuple[Path, Path]) -> None:
    project, home = fresh_project
    assert _init(project, home).returncode == 0
    (project / ".heyeddi/docs/product").mkdir(parents=True)
    (project / ".heyeddi/docs/product/backlog.md").write_text("# Backlog\n\n## Now\n")
    inc = json.loads(_docs(project, "check").stdout)["incomplete"]
    assert inc and inc[0]["path"] == ".heyeddi/docs/product/backlog.md" and "Shipped" in inc[0]["missing_headings"]


def _gate_row(project: Path) -> tuple[str, str, str]:
    """Run the gate's docs-sync check in its own process: the gate has its own copy of the shared helpers."""
    code = ("import json, sys; from pathlib import Path; import pre_merge_gate as g; rows = []; "
            "g.run_docs_sync_check(Path(sys.argv[1]), rows); print(json.dumps(rows[0]))")
    proc = subprocess.run([sys.executable, "-c", code, str(project)], cwd=ROOT / "skills" / "pre-merge-gate" / "scripts",
                          capture_output=True, text=True, timeout=120)
    assert proc.returncode == 0, proc.stderr
    return tuple(json.loads(proc.stdout))  # type: ignore[return-value]


def test_the_merge_gate_checks_the_docs_map(fresh_project: tuple[Path, Path]) -> None:
    project, home = fresh_project
    assert _gate_row(project)[:2] == ("docs-sync", "SKIP"), "no docs map yet"
    assert _init(project, home).returncode == 0
    row = _gate_row(project)
    assert row[1] == "PASS" and "map.architecture" in row[2], "gaps are listed, not blocking"
    eng = project / ".heyeddi/docs/engineering"
    eng.mkdir(parents=True)
    (eng / "architecture.md").write_text("Read `.heyeddi/stack.json` and summarize here after `@project-engineering` scaffold.\n")
    row = _gate_row(project)
    assert row[1] == "FAIL" and "architecture.md" in row[2] and "write each stub" in row[2]


RELEASE_PACKAGES = ROOT / "scripts" / "release-packages.py"


def _release_module():
    import importlib.util
    spec = importlib.util.spec_from_file_location("release_packages", RELEASE_PACKAGES)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_every_package_but_the_umbrella_gets_its_own_release() -> None:
    rp = _release_module()
    packs = rp.load_packs(ROOT)
    assert {p["pack"] for p in packs} == {p.stem for p in (ROOT / "packs").glob("*.json")} - {"heyeddi-skills"}
    tags = [rp.tag_of(p) for p in packs]
    assert len(tags) == len(set(tags)) and all(t.startswith(p["pack"] + "-v") for t, p in zip(tags, packs))
    assert "heyeddi-core-v" in " ".join(tags) and "heyeddi-ci-skills-v" in " ".join(tags)


def test_package_release_notes_say_how_to_install_and_what_is_required() -> None:
    rp = _release_module()
    packs = rp.load_packs(ROOT)
    vue = next(p for p in packs if p["pack"] == "heyeddi-vue")
    text = rp.notes(vue, packs, "HeyEddi-com/heyeddi-skills")
    assert "/plugin install heyeddi-vue@heyeddi-skills" in text
    assert "npx skills add HeyEddi-com/heyeddi-skills" in text and "--skill vue-design-system" in text
    assert "Requires: `heyeddi-core`" in text
    assert f"tree/{rp.tag_of(vue)}" in text
    core = rp.notes(next(p for p in packs if p["pack"] == "heyeddi-core"), packs, "HeyEddi-com/heyeddi-skills")
    assert "Requires: nothing" in core


def test_release_archive_holds_the_real_skill_files(tmp_path: Path) -> None:
    import tarfile
    rp = _release_module()
    core = next(p for p in rp.load_packs(ROOT) if p["pack"] == "heyeddi-core")
    skills = ROOT / "plugins" / core["plugin"] / "skills"
    if not skills.is_dir():
        pytest.skip("plugins/ skills are synced at release time (scripts/sync-plugins.sh --link)")
    out = rp.archive(ROOT, core, tmp_path)
    with tarfile.open(out) as tar:
        names = tar.getnames()
    assert out.name == f"heyeddi-core-{core['version']}.tar.gz"
    assert any(n.endswith("heyeddi/SKILL.md") for n in names)


def test_release_dry_run_lists_every_package() -> None:
    proc = subprocess.run([sys.executable, str(RELEASE_PACKAGES), "--dry-run"], capture_output=True, text=True, timeout=60)
    assert proc.returncode == 0, proc.stderr
    lines = [line for line in proc.stdout.splitlines() if line]
    assert len(lines) == len(list((ROOT / "packs").glob("*.json"))) - 1
    assert all(line.split()[0] in ("release", "exists") for line in lines)


# research tools: catalog, project state, picking by job

import _tools  # noqa: E402


def test_tools_setting_takes_a_state_and_the_name_of_a_key_never_a_value() -> None:
    assert settings.validate("tools", {"virlo": {"state": "not-signed-up", "key_env": "VIRLO_API_KEY"}, "last30days": {"state": "ready"}}) is None
    assert settings.validate("tools.virlo", {"state": "ready"}) is None
    assert "NAME of an env var" in (settings.validate("tools", {"virlo": {"key_env": "sk-live-abc123"}}) or "")
    assert "state is one of" in (settings.validate("tools", {"virlo": {"state": "maybe"}}) or "")
    assert "has only" in (settings.validate("tools", {"virlo": {"password": "x"}}) or "")


def test_every_catalog_tool_has_a_known_job_and_a_source() -> None:
    cat = _tools.catalog()
    for name, row in cat["tools"].items():
        assert row["job"] in cat["jobs"], name
        assert row["get"].startswith("http") or row["get"].startswith("Already"), name
        assert settings.validate("tools", {name: {k: row[k] for k in ("job", "kind", "account") if k in row}}) is None, name


def test_free_sources_are_ready_and_a_free_account_waits_until_the_user_signs_up() -> None:
    rows = {r["name"]: r for r in _tools.merged({})}
    assert rows["meta-ad-library"]["state"] == "ready"
    assert rows["playad"]["state"] == "not-signed-up"
    assert rows["claude-ads"]["state"] == "off" and "suggest" in rows["claude-ads"]["next"]


def test_pick_prefers_no_account_and_never_a_paid_tool() -> None:
    out = _tools.status({"tools": {"virlo": {"state": "ready"}, "scrapecreators-skills": {"state": "ready"}}}, "video-data", {})
    assert out["pick"] == "virlo"  # free trial beats paid
    assert out["tools"][-1]["name"] in ("scrapecreators-skills", "head-of-content-instagram")
    only_paid = _tools.status({"tools": {"scrapecreators-skills": {"state": "ready"}}}, "video-data", {})
    assert only_paid["pick"] is None
    assert _tools.status({}, "competitor-ads", {})["pick"] == "google-ads-transparency"


def test_a_key_is_reported_set_or_unset_and_the_value_never_appears() -> None:
    stack = {"tools": {"virlo": {"state": "ready", "key_env": "VIRLO_API_KEY"}}}
    unset = [r for r in _tools.merged(stack, {}) if r["name"] == "virlo"][0]
    assert unset["key"] == "unset" and "VIRLO_API_KEY" in unset["next"]
    secret = "sk-very-secret-value"
    shown = json.dumps(_tools.status(stack, "video-data", {"VIRLO_API_KEY": secret}))
    assert '"key": "set"' in shown and secret not in shown
