"""Agent permission policy: presets, env detection, hard limits, legacy keys."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "skills" / "heyeddi-local-first" / "scripts"
sys.path.insert(0, str(SCRIPTS))

import check_permission  # noqa: E402
from check_permission import check  # noqa: E402
from permission_policy import load_stack, resolve_policy  # noqa: E402

GIT = {"environments": {"production": "main", "staging": "staging"}, "default_branch": "main"}


@pytest.fixture(autouse=True)
def pr_base(monkeypatch: pytest.MonkeyPatch) -> dict:
    """Stand in for `gh pr view`: set base["name"] to the PR's target branch."""
    base = {"name": "main"}
    monkeypatch.setattr(check_permission, "_pr_base", lambda *_: base["name"], raising=False)
    return base


def _stack(preset: str | None = None, **agent: object) -> dict:
    data: dict = {"git": dict(GIT), "agent": dict(agent)}
    if preset:
        data["agent"]["preset"] = preset
    return data


def _decision(command: str, stack: dict) -> str:
    return check(command, cwd=None, stack=stack).decision


BALANCED = [
    ("git commit -m 'feat: x'", "auto"),
    ("git push origin feat/login", "auto"),
    ("git push -u origin HEAD:feat/login", "auto"),
    ("git push origin main", "ask"),
    ("gh pr create --fill", "auto"),
    ("gh pr comment 12 --body hi", "auto"),
    ("gh pr view 12", "auto"),
    ("gh pr merge 12 --squash", "ask"),
    ("gh release create v1.2.0", "ask"),
    ("npm publish", "ask"),
    ("git push origin v1.2.0", "ask"),
    ("gcloud logging read 'severity>=ERROR' --project=acme-prod", "auto"),
    ("kubectl --context prod logs pod/api-1", "auto"),
    ("gcloud run deploy api --project=acme-dev", "auto"),
    ("gcloud run deploy api --project=acme-staging", "ask"),
    ("gcloud run deploy api --project=acme-prod", "deny"),
    ("psql $PROD_DATABASE_URL -c 'select count(*) from users'", "auto"),
    ("psql $PROD_DATABASE_URL -c 'update users set x=1'", "deny"),
    ("psql -c 'delete from users'", "auto"),  # local socket, no remote host
    ("terraform plan", "auto"),
    ("pytest -n 2", "auto"),
]


@pytest.mark.parametrize(("command", "expected"), BALANCED)
def test_balanced_preset(command: str, expected: str) -> None:
    assert _decision(command, _stack("balanced")) == expected


def test_missing_stack_defaults_to_balanced_not_a_block() -> None:
    assert _decision("git commit -m x", {}) == "auto"
    assert _decision("git push origin feat/x", {}) == "auto"
    assert resolve_policy({})["preset"] == "balanced"


def test_cautious_asks_on_routine_git_and_denies_staging_writes() -> None:
    stack = _stack("cautious")
    assert _decision("git commit -m x", stack) == "ask"
    assert _decision("gh pr create", stack) == "ask"
    assert _decision("gcloud logging read x --project=acme-prod", stack) == "auto"
    assert _decision("kubectl --context staging apply -f k.yaml", stack) == "deny"


def test_autonomous_runs_merge_and_release_but_prod_write_still_asks(pr_base: dict) -> None:
    pr_base["name"] = "staging"
    stack = _stack("autonomous")
    assert _decision("gh pr merge 3", stack) == "auto"
    assert _decision("gh release create v2", stack) == "auto"
    assert _decision("kubectl --context staging apply -f k.yaml", stack) == "auto"
    assert _decision("gcloud run deploy api --project=acme-prod", stack) == "ask"


def test_prod_write_can_never_be_auto() -> None:
    stack = _stack("autonomous", permissions={"write": {"prod": "auto"}})
    assert resolve_policy(stack)["write"]["prod"] == "ask"
    assert _decision("gcloud run deploy api --project=acme-prod", stack) == "ask"


@pytest.mark.parametrize(
    "command",
    [
        "git push --force origin main",
        "git push origin +main",
        "git push origin --delete staging",
        "psql $PROD_URL -c 'drop table users'",
        "terraform destroy -var env=prod",
        "gcloud sql instances delete acme-prod-db",
        "gh repo delete acme/app --yes",
    ],
)
def test_hard_limits_hold_under_autonomous(command: str) -> None:
    verdict = check(command, cwd=None, stack=_stack("autonomous"))
    assert verdict.decision == "deny", command
    assert verdict.hard_limit, command


def test_force_push_to_feature_branch_is_a_normal_push() -> None:
    assert _decision("git push --force-with-lease origin feat/x", _stack("balanced")) == "auto"


def test_overrides_win_over_preset(pr_base: dict) -> None:
    pr_base["name"] = "staging"
    stack = _stack("balanced", permissions={"merge": "auto", "write": {"staging": "auto"}})
    assert _decision("gh pr merge 4", stack) == "auto"
    assert _decision("gcloud run deploy api --project=acme-staging", stack) == "auto"


def test_legacy_commit_push_ask_no_longer_blocks() -> None:
    stack = {"git": dict(GIT), "agent": {"commit": "ask", "push": "ask"}}
    assert _decision("git commit -m x", stack) == "auto"
    assert _decision("git push origin feat/x", stack) == "auto"
    assert _decision("git push origin main", stack) == "ask"


def test_asking_before_commit_is_still_possible_through_permissions() -> None:
    stack = _stack("balanced", permissions={"commit": "ask"})
    assert _decision("git commit -m x", stack) == "ask"


def test_scaffold_does_not_write_legacy_keys() -> None:
    scaffold = ROOT / "skills" / "project-engineering" / "scaffold" / "heyeddi" / "stack.json"
    stack = json.loads(scaffold.read_text(encoding="utf-8"))
    assert not {"git", "agent", "setup"} & set(stack), "prefs belong to heyeddi-setup"


def test_explicit_targets_beat_name_heuristics() -> None:
    stack = _stack("balanced")
    stack["targets"] = {"prod": ["acme-7781"]}
    assert _decision("gcloud run deploy api --project=acme-7781", stack) == "deny"


def test_unnamed_remote_write_is_treated_as_prod() -> None:
    assert _decision("gcloud run deploy api", _stack("balanced")) == "deny"


def test_chained_command_takes_the_strictest_segment() -> None:
    cmd = "git commit -m x && git push origin feat/x && gh pr merge 9"
    assert _decision(cmd, _stack("balanced")) == "ask"


def _cli(command: str, root: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "check_permission.py"), "--command", command, "--cwd", str(root), "--check", *extra],
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_exit_codes_and_approval(tmp_path: Path) -> None:
    (tmp_path / ".heyeddi").mkdir()
    (tmp_path / ".heyeddi" / "stack.json").write_text(json.dumps(_stack("balanced")))
    assert _cli("git commit -m x", tmp_path).returncode == 0
    asked = _cli("gh pr merge 1", tmp_path)
    assert asked.returncode == 2
    assert json.loads(asked.stdout)["decision"] == "ask"
    assert _cli("gh pr merge 1", tmp_path, "--approved").returncode == 0
    assert _cli("gcloud run deploy api --project=acme-prod", tmp_path, "--approved").returncode == 1


# Review finding (PR #64): env detection must not be spoofable into a laxer env.
@pytest.mark.parametrize(
    "command",
    [
        "gcloud run deploy api --project=10.0.0.5 # dev",
        "gcloud run deploy api --project=p\"\"rod-acme # dev",
        "kubectl apply -f k.yaml --context=10.1.1.1 --labels team=dev",
        "gcloud run deploy api --project=acme-7781 --tag=dev",
        "psql -h 10.0.0.9 -c 'update users set x=1' # localhost",
        "psql -h 10.0.0.9 -c 'update users set x=1' --set=dev",
    ],
)
def test_env_spoofing_cannot_downgrade_a_write(command: str) -> None:
    assert _decision(command, _stack("balanced")) == "deny", command


def test_quoted_prod_name_is_still_prod() -> None:
    verdict = check("gcloud run deploy api --project=acme-p\"\"rod", cwd=None, stack=_stack("autonomous"))
    assert verdict.env == "prod"


def test_explicit_dev_target_only_counts_in_a_target_flag() -> None:
    stack = _stack("balanced")
    stack["targets"] = {"dev": ["acme-dev-123"]}
    assert _decision("gcloud run deploy api --project=acme-dev-123", stack) == "auto"
    assert _decision("gcloud run deploy api --project=10.0.0.5 --description=acme-dev-123", stack) == "deny"


def test_legit_target_flags_still_resolve() -> None:
    stack = _stack("balanced")
    assert _decision("gcloud run deploy api --project acme-dev", stack) == "auto"
    assert _decision("kubectl --context staging apply -f k.yaml", stack) == "ask"
    assert _decision("psql -h localhost -c 'update users set x=1'", stack) == "auto"


@pytest.mark.parametrize("branch", ["staging", "dev", "test", "feat/stack-parent"])
def test_merge_below_production_needs_no_user(pr_base: dict, branch: str) -> None:
    pr_base["name"] = branch
    verdict = check("gh pr merge 4 --squash", cwd=None, stack=_stack())
    assert verdict.decision == "auto"
    assert "pre_merge_gate" in verdict.reason


@pytest.mark.parametrize("preset", ["cautious", "balanced", "autonomous"])
def test_production_merge_and_push_always_wait_for_the_user(pr_base: dict, preset: str) -> None:
    pr_base["name"] = "main"
    assert _decision("gh pr merge 4", _stack(preset)) == "ask"
    assert _decision("git push origin main", _stack(preset)) == "ask"


@pytest.mark.parametrize(
    "command",
    ["gh pr merge 4 --admin", "cd ../other && gh pr merge 4", "gh api -X PUT repos/o/r/pulls/4/merge"],
)
def test_merge_that_skips_checks_or_hides_its_target_asks(pr_base: dict, command: str) -> None:
    pr_base["name"] = "staging"
    assert _decision(command, _stack()) == "ask"


def test_unknown_merge_target_is_treated_as_production(pr_base: dict) -> None:
    pr_base["name"] = ""
    assert _decision("gh pr merge 4", _stack()) == "ask"


def test_worktree_without_stack_json_uses_the_main_checkouts(tmp_path: Path) -> None:
    main, tree = tmp_path / "main", tmp_path / "wt"
    git = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com"]
    subprocess.run([*git, "init", "-q", str(main)], check=True)
    subprocess.run([*git, "-C", str(main), "commit", "-qm", "r", "--allow-empty"], check=True)
    subprocess.run([*git, "-C", str(main), "worktree", "add", "-q", str(tree)], check=True)
    (main / ".heyeddi").mkdir()
    (main / ".heyeddi" / "stack.json").write_text('{"git": {"environments": {"production": "release"}}}', encoding="utf-8")
    assert load_stack(tree)["git"]["environments"]["production"] == "release"


CHEAP_READS = [
    "gcloud logging read 'severity>=ERROR' --project=acme-prod --limit=50",
    "gcloud run services describe api --project=acme-staging",
    "kubectl --context prod get pods",
    "psql $PROD_DATABASE_URL -c \"select id from events where kind = 'delete' limit 20\"",
    "psql $PROD_DATABASE_URL -c \"select replace(name, 'a', 'b') from users limit 5\"",
    "psql $PROD_DATABASE_URL -c '\\dt'",
    "mongosh $PROD_MONGO_URL --eval 'db.users.find({role: \"update\"}).limit(5)'",
    "bq query --project_id=acme-prod --maximum_bytes_billed=1000000000 'SELECT 1'",
    "bq query --dry_run 'SELECT * FROM acme-prod.ds.t'",
    "gsutil cp gs://acme-prod-logs/2026-11-28.json ./tmp/",
    "gcloud storage cat gs://acme-prod-config/app.yaml",
    "aws s3 cp s3://acme-prod-exports/report.csv . --profile prod",
]


@pytest.mark.parametrize("preset", ["cautious", "balanced", "autonomous"])
@pytest.mark.parametrize("command", CHEAP_READS)
def test_cheap_reads_run_in_every_environment_under_every_preset(command: str, preset: str) -> None:
    assert _decision(command, _stack(preset)) == "auto", command


COSTLY_READS = [
    "bq query --project_id=acme-prod 'SELECT * FROM ds.events'",
    "gsutil -m cp -r gs://acme-prod-logs ./logs",
    "gsutil rsync -r gs://acme-prod-logs ./logs",
    "gcloud storage cp --recursive gs://acme-prod-logs ./logs",
    "aws s3 sync s3://acme-prod-exports ./exports --profile prod",
    "pg_dump $PROD_DATABASE_URL -f prod.sql",
    "mysqldump -h db.acme-prod.internal app",
    "mongodump --uri $PROD_MONGO_URL",
]


@pytest.mark.parametrize("command", COSTLY_READS)
def test_costly_reads_ask_once(command: str) -> None:
    verdict = check(command, cwd=None, stack=_stack("balanced"))
    assert (verdict.decision, verdict.action) == ("ask", "read_costly"), command


def test_costly_read_can_be_opened_by_override() -> None:
    stack = _stack("balanced", permissions={"read_costly": "auto"})
    assert _decision("pg_dump $PROD_DATABASE_URL -f prod.sql", stack) == "auto"


def test_local_dump_is_free() -> None:
    assert _decision("pg_dump -h localhost app -f app.sql", _stack("balanced")) == "auto"


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("psql $PROD_DATABASE_URL -c \"update users set role = 'admin'\"", "deny"),
        ("psql $PROD_DATABASE_URL -c \"select 1; insert into t values (1)\"", "deny"),
        ("bq query --project_id=acme-prod 'DELETE FROM ds.t WHERE true'", "deny"),
        ("bq query --project_id=acme-staging --maximum_bytes_billed=10 'UPDATE ds.t SET x=1'", "ask"),
        ("gsutil cp ./local.json gs://acme-prod-config/app.json", "deny"),
        ("aws s3 cp ./report.csv s3://acme-prod-exports/ --profile prod", "deny"),
        ("gcloud run deploy api --project=acme-prod", "deny"),
        ("terraform apply -var env=prod", "deny"),
    ],
)
def test_writes_and_prod_changes_stay_gated(command: str, expected: str) -> None:
    assert _decision(command, _stack("balanced")) == expected, command
