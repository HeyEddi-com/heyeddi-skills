"""Production changes: warn about the consequences, take one yes for that exact command, then run."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "skills" / "heyeddi-local-first" / "scripts"
CI_FAILS = ROOT / "skills" / "heyeddi-ci-fails" / "scripts"
sys.path.insert(0, str(GATE))

from check_permission import check  # noqa: E402

GIT = {"environments": {"production": "main", "staging": "staging"}, "default_branch": "main"}
DEPLOY = "gcloud run deploy api --project=acme-prod"
PRESETS = ["cautious", "balanced", "autonomous"]


def _stack(preset: str = "balanced", **permissions: object) -> dict:
    return {"git": dict(GIT), "agent": {"preset": preset, "permissions": permissions}}


def _verdict(command: str, stack: dict | None = None, cwd: Path | None = None):
    return check(command, cwd=cwd, stack=stack or _stack())


def _cli(root: Path, command: str, *extra: str) -> tuple[int, dict]:
    (root / ".heyeddi").mkdir(exist_ok=True)
    (root / ".heyeddi" / "stack.json").write_text(json.dumps(_stack()), encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, str(GATE / "check_permission.py"), "--check", "--cwd", str(root), "--command", command, *extra],
        capture_output=True, text=True, check=False,
    )
    return proc.returncode, json.loads(proc.stdout)


PROD_WRITES = [
    DEPLOY,
    "terraform apply plan.out",
    "firebase deploy --only hosting --project acme-prod",
    "kubectl rollout restart deploy/api --context prod",
    "psql $PROD_DATABASE_URL -c 'update users set x=1 where id=2'",
]
DESTRUCTIVE = [
    "psql $PROD_DATABASE_URL -c 'delete from jobs where id=2'",
    "psql $PROD_DATABASE_URL -c 'drop table users'",
    "mongosh $PROD_MONGO_URL --eval 'db.users.deleteMany({})'",
    "kubectl delete pod api-1 --context prod",
    "gcloud run services delete old --project acme-prod",
    "terraform destroy -target=module.cache -var env=prod",
    "git push --force origin main",
    "git push origin +main",
    "git push origin --delete staging",
]


@pytest.mark.parametrize("preset", PRESETS)
@pytest.mark.parametrize("command", [*PROD_WRITES, *DESTRUCTIVE])
def test_production_changes_ask_and_say_what_happens(command: str, preset: str) -> None:
    verdict = _verdict(command, _stack(preset))
    assert verdict.decision == "ask", command
    assert verdict.consequences and verdict.undo, command
    assert verdict.destructive == (command in DESTRUCTIVE), command


@pytest.mark.parametrize("preset", PRESETS)
@pytest.mark.parametrize(
    "command",
    [
        "gh repo delete acme/app --yes",
        "gh api -X DELETE repos/acme/app",
        "psql $PROD_DATABASE_URL -c 'DROP DATABASE app'",
        "mongosh $PROD_MONGO_URL --eval 'db.dropDatabase()'",
        "redis-cli -u $PROD_REDIS_URL FLUSHALL",
        "gcloud sql instances delete acme-prod-db",
        "gcloud projects delete acme-prod",
        "aws rds delete-db-instance --db-instance-identifier main --profile prod",
        "terraform destroy -var env=prod",
        "terraform apply -destroy -var env=prod",
    ],
)
def test_wiping_a_repository_or_all_of_production_stays_refused(command: str, preset: str) -> None:
    verdict = _verdict(command, _stack(preset))
    assert (verdict.decision, verdict.hard_limit) == ("deny", True), command


def test_wipe_words_inside_a_value_do_not_refuse() -> None:
    verdict = _verdict("psql $PROD_DATABASE_URL -c \"update notes set t='drop database x' where id=1\"")
    assert (verdict.decision, verdict.destructive) == ("ask", False)


@pytest.mark.parametrize("command", [DEPLOY, DESTRUCTIVE[0]])
def test_a_project_can_still_deny_production_writes(command: str) -> None:
    assert _verdict(command, _stack(write={"prod": "deny"})).decision == "deny"


def test_a_project_can_still_deny_protected_pushes() -> None:
    assert _verdict("git push --force origin main", _stack(push_protected="deny")).decision == "deny"


@pytest.mark.parametrize(
    ("command", "words"),
    [
        ("psql $PROD_DATABASE_URL -c 'update users set x=1'", "every row"),
        ("psql $PROD_DATABASE_URL -c 'delete from users; select 1 where true'", "every row"),
        ("terraform apply", "names no environment"),
        ("git push --force origin main", "commits"),
        ("npm publish", "version"),
    ],
)
def test_warning_names_the_specific_risk(command: str, words: str) -> None:
    assert words in " ".join(_verdict(command).consequences), command


def test_where_clause_removes_the_every_row_warning() -> None:
    assert "every row" not in " ".join(_verdict(PROD_WRITES[-1]).consequences)


def test_chained_changes_list_every_consequence() -> None:
    verdict = _verdict(f"{DEPLOY} && {DESTRUCTIVE[0]}")
    text = " ".join(verdict.consequences)
    assert verdict.destructive and "version" in text and "rows" in text


# --- the approval covers one exact command -----------------------------------------------------


def test_approval_runs_only_the_command_it_was_given_for(tmp_path: Path) -> None:
    code, asked = _cli(tmp_path, DEPLOY)
    assert code == 2
    assert DEPLOY in asked["question"] and asked["undo"] in asked["question"]
    assert all(line in asked["question"] for line in asked["consequences"])
    assert _cli(tmp_path, DEPLOY, "--approved")[0] == 2
    assert _cli(tmp_path, DEPLOY, "--approved", asked["approval_id"])[0] == 0
    assert _cli(tmp_path, DEPLOY + " --no-traffic", "--approved", asked["approval_id"])[0] == 2


def test_approval_never_lifts_a_refusal(tmp_path: Path) -> None:
    code, body = _cli(tmp_path, "gh repo delete acme/app")
    assert code == 1
    assert _cli(tmp_path, "gh repo delete acme/app", "--approved", body.get("approval_id", "x"))[0] == 1


def test_question_hides_credentials(tmp_path: Path) -> None:
    _, body = _cli(tmp_path, "PGPASSWORD=hunter2 psql postgres://app:s3cret@db.acme-prod.com/app -c 'update t set x=1 where id=1'")
    assert "s3cret" not in body["question"] and "hunter2" not in body["question"]


# --- deploy commands the gate used to miss ------------------------------------------------------


@pytest.mark.parametrize(
    "command",
    [
        "vercel --prod",
        "npx vercel deploy --prod",
        "vercel rollback",
        "netlify deploy --prod",
        "npx wrangler deploy --env production",
        "wrangler secret put KEY",
        "fly deploy",
        "railway up",
        "heroku ps:restart -a acme",
        "supabase db push",
        "sls deploy --stage prod",
        "cdk deploy",
        "gh workflow run deploy-prod.yml",
        "gh workflow run deploy.yml -f environment=production",
        "gh workflow run deploy.yml",
        "gh api -X POST repos/o/r/actions/workflows/deploy-prod.yml/dispatches -f ref=main",
        "gcloud builds triggers run release --project acme-prod",
        "gcloud run services update-traffic api --to-latest --project acme-prod",
        "gcloud run jobs execute migrate --project acme-prod",
        "gcloud compute instance-groups managed rolling-action restart web --project acme-prod",
    ],
)
def test_missed_production_deploys_now_ask(command: str) -> None:
    verdict = _verdict(command, _stack("autonomous"))
    assert (verdict.decision, verdict.env) == ("ask", "prod"), command


@pytest.mark.parametrize(
    "command",
    [
        "vercel",
        "vercel logs api",
        "netlify deploy",
        "wrangler dev",
        "wrangler deploy --dry-run",
        "fly logs",
        "fly deploy --app acme-dev",
        "sls deploy --stage dev",
        "cdk diff",
        "gh workflow run ci.yml",
        "gh workflow list",
        "gcloud run services describe update-worker --project acme-prod",
        "gcloud builds triggers list --project acme-prod",
    ],
)
def test_previews_reads_and_dev_deploys_still_run(command: str) -> None:
    assert _verdict(command).decision == "auto", command


def test_staging_workflow_follows_the_staging_level() -> None:
    command = "gh workflow run deploy.yml -f environment=staging"
    assert _verdict(command).env == "staging"
    assert _verdict(command, _stack("autonomous")).decision == "auto"


def test_workflow_file_says_where_it_deploys(tmp_path: Path) -> None:
    folder = tmp_path / ".github" / "workflows"
    folder.mkdir(parents=True)
    (folder / "ship.yml").write_text("jobs:\n  go:\n    environment: production\n", encoding="utf-8")
    assert _verdict("gh workflow run ship.yml", cwd=tmp_path).env == "prod"


def test_package_script_is_judged_by_what_it_runs(tmp_path: Path) -> None:
    scripts = {"ship": "vercel --prod", "build": "vite build", "loop": "npm run loop", "up": "vercel"}
    (tmp_path / "package.json").write_text(json.dumps({"scripts": scripts}), encoding="utf-8")
    assert _verdict("npm run ship", cwd=tmp_path).decision == "ask"
    assert _verdict("pnpm ship", cwd=tmp_path).decision == "ask"
    assert _verdict("npm run up -- --prod", cwd=tmp_path).decision == "ask"
    assert _verdict("npm run build", cwd=tmp_path).decision == "auto"
    assert _verdict("npm run loop", cwd=tmp_path).decision == "auto"


# --- Cursor hooks follow the same policy ---------------------------------------------------------


def _hook(name: str, payload: dict, root: Path, **permissions: object) -> dict:
    (root / ".heyeddi").mkdir(exist_ok=True)
    (root / ".heyeddi" / "stack.json").write_text(json.dumps(_stack(**permissions)), encoding="utf-8")
    proc = subprocess.run(
        [sys.executable, str(GATE / name)], input=json.dumps({"cwd": str(root), **payload}),
        capture_output=True, text=True, check=True,
    )
    return json.loads(proc.stdout)


def test_shell_hook_shows_the_consequences(tmp_path: Path) -> None:
    out = _hook("hook_before_shell.py", {"command": DEPLOY}, tmp_path)
    assert out["permission"] == "ask"
    assert "Undo:" in out["user_message"] and "version" in out["user_message"]


@pytest.mark.parametrize(
    ("payload", "expected"),
    [
        ({"tool_name": "firebase_deploy", "tool_input": {}}, "ask"),
        ({"tool_name": "firebase_deploy", "tool_input": {"project_id": "acme-dev"}}, "allow"),
        ({"tool_name": "firebase_deploy", "tool_input": json.dumps({"projectId": "acme-prod"})}, "ask"),
        ({"tool_name": "run_terminal", "tool_input": {"command": DEPLOY}}, "ask"),
        ({"tool_name": "run_terminal", "tool_input": {"command": "gcloud run deploy api --project=acme-dev"}}, "allow"),
        ({"tool_name": "run_terminal", "tool_input": {"command": "gcloud projects delete acme-prod"}}, "deny"),
    ],
)
def test_mcp_hook_follows_the_policy(tmp_path: Path, payload: dict, expected: str) -> None:
    assert _hook("hook_before_mcp.py", payload, tmp_path)["permission"] == expected


def test_mcp_hook_respects_a_project_deny(tmp_path: Path) -> None:
    payload = {"tool_name": "firebase_deploy", "tool_input": {}}
    assert _hook("hook_before_mcp.py", payload, tmp_path, write={"prod": "deny"})["permission"] == "deny"


def test_installed_hooks_run_outside_the_skill(tmp_path: Path) -> None:
    cursor = tmp_path / "cursor"
    subprocess.run([sys.executable, str(GATE / "install_user_hook.py"), "--cursor-dir", str(cursor)], check=True, capture_output=True)
    proc = subprocess.run(
        [sys.executable, str(cursor / "hooks" / "hook_before_shell.py")],
        input=json.dumps({"command": DEPLOY, "cwd": str(tmp_path)}), capture_output=True, text=True, check=True,
    )
    assert json.loads(proc.stdout)["permission"] == "ask"


# --- a production merge takes a yes to a question that names the PR -------------------------------


@pytest.mark.parametrize(
    ("asked", "answer", "expected"),
    [
        ("Merge PR 7 into main? It deploys production.", "yes", 0),
        ("Merge PR 7 into main? It deploys production.", "Yes, merge it", 0),
        ("Merge PR 7 into main? It deploys production.", "ok, go ahead", 0),
        ("Merge PR 7 into main? It deploys production.", "no", 1),
        ("Merge PR 7 into main? It deploys production.", "yes but wait for CI", 1),
        ("Merge PR 7 into main? It deploys production.", "looks interesting", 1),
        ("Merge PR 8 into main?", "yes", 1),
        ("Merge PR 77 into main?", "yes", 1),
        ("Shall I continue with 7?", "yes", 1),
        ("", "yes", 1),
        ("", "authorize merge", 0),
    ],
)
def test_production_merge_accepts_a_yes_to_the_question(tmp_path: Path, asked: str, answer: str, expected: int) -> None:
    proc = subprocess.run(
        [sys.executable, str(CI_FAILS / "assert_no_merge.py"), "--check", "--project-root", str(tmp_path),
         "--planned-command", "gh pr merge 7 --squash", "--base", "main", "--asked", asked, "--user-text", answer],
        capture_output=True, text=True, check=False,
    )
    assert proc.returncode == expected, proc.stdout + proc.stderr


@pytest.mark.parametrize(
    "command",
    [
        "gcloud run deploy api --image gcr.io/x/remove-bg --project acme-prod",
        "gcloud run deploy remove-bg --project acme-prod",
        "gcloud run deploy dropbox-sync --project acme-prod",
        "kubectl --context prod apply -f k8s/delete-job.yaml",
    ],
)
def test_a_name_is_not_a_verb(command: str) -> None:
    verdict = _verdict(command)
    assert verdict.decision == "ask" and not verdict.destructive
    assert "Deletes" not in " ".join(verdict.consequences)


@pytest.mark.parametrize(
    "command",
    [
        "terraform destroy -target=module.cache",
        "aws lambda delete-function --function-name x --profile prod",
        "aws s3 sync ./dist s3://acme-prod --delete --profile prod",
        "heroku apps:destroy acme",
        "bash -c 'kubectl --context prod delete pod x'",
    ],
)
def test_real_deletions_say_so(command: str) -> None:
    verdict = _verdict(command)
    assert verdict.destructive and "Deletes" in " ".join(verdict.consequences), command


def test_a_harmless_script_name_does_not_hide_a_publish(tmp_path: Path) -> None:
    (tmp_path / "package.json").write_text(json.dumps({"scripts": {"publish": "echo hi"}}), encoding="utf-8")
    assert _verdict("pnpm publish", cwd=tmp_path).action == "release"


@pytest.mark.parametrize(
    ("command", "decision"),
    [
        ('terraform "destroy"', "deny"),
        ("terraform apply --destroy", "deny"),
        ("/usr/bin/terraform destroy", "deny"),
        ("terraform apply -target=module.a -destroy", "ask"),
    ],
)
def test_wipe_check_reads_words_not_spelling(command: str, decision: str) -> None:
    assert _verdict(command).decision == decision


@pytest.mark.parametrize(
    "command",
    [
        "fly deploy --token s3cret",
        "mysql -h db.acme-prod.com -ps3cret -e 'update t set x=1'",
        "curl -X POST -H 'Authorization: Bearer s3cret' https://run.googleapis.com/v1/x",
    ],
)
def test_question_hides_flag_credentials(tmp_path: Path, command: str) -> None:
    code, body = _cli(tmp_path, command)
    assert code == 2 and "s3cret" not in body["question"]


@pytest.mark.parametrize("answer", ["merge conflicts look bad", "ok?", "yes? which one"])
def test_an_unclear_answer_is_not_a_yes(tmp_path: Path, answer: str) -> None:
    test_production_merge_accepts_a_yes_to_the_question(tmp_path, "Merge PR 7 into main?", answer, 1)
