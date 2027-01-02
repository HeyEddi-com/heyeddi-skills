"""Tests for the Antigravity global plugin installer and generated hook adapters."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = REPO_ROOT / "skills"
INSTALLER = SKILLS_DIR / "heyeddi" / "scripts" / "install_antigravity_plugin.py"
WORKTREE_SCRIPT = SKILLS_DIR / "heyeddi" / "scripts" / "session_worktree.py"

sys.path.insert(0, str(SKILLS_DIR / "heyeddi" / "scripts"))
import session_worktree as sw  # noqa: E402

CLEAN_ENV = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}


def _run_installer(target: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(INSTALLER), "--antigravity-dir", str(target), *extra],
        capture_output=True,
        text=True,
        timeout=30,
    )


def _run_hook(
    plugin_dir: Path,
    script: str,
    payload: dict,
    *,
    env_extra: dict[str, str] | None = None,
) -> dict:
    env = CLEAN_ENV.copy()
    env["HEYEDDI_SKILLS_DIR"] = str(SKILLS_DIR)
    if env_extra:
        env.update(env_extra)
    proc = subprocess.run(
        [sys.executable, str(plugin_dir / "hooks" / script)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        cwd=str(plugin_dir),
        env=env,
        timeout=30,
    )
    assert proc.returncode == 0, f"{script} failed rc={proc.returncode} stderr={proc.stderr}"
    assert proc.stderr == "", f"{script} unexpected stderr={proc.stderr!r}"
    return json.loads(proc.stdout)


@pytest.fixture()
def plugin_dir(tmp_path: Path) -> Path:
    res = _run_installer(tmp_path)
    assert res.returncode == 0, res.stdout + res.stderr
    return tmp_path / "plugins" / "heyeddi-global"


def test_install_creates_files_and_check_detects_drift(tmp_path: Path) -> None:
    res = _run_installer(tmp_path)
    assert res.returncode == 0, res.stdout + res.stderr
    data = json.loads(res.stdout)
    assert data["ok"] is True

    plugin_dir = tmp_path / "plugins" / "heyeddi-global"
    manifest = json.loads((plugin_dir / "plugin.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "heyeddi-global"
    hooks_cfg = json.loads((plugin_dir / "hooks.json").read_text(encoding="utf-8"))
    assert set(hooks_cfg) == {
        "heyeddi-session-start",
        "heyeddi-local-first-gate",
        "heyeddi-worktree-guard",
        "heyeddi-machine-limits",
        "heyeddi-finish-guard",
    }
    rules = plugin_dir / "rules" / "AGENTS.md"
    assert rules.is_file()
    assert rules.stat().st_size < 24000
    assert "trigger: always_on" in rules.read_text(encoding="utf-8")
    assert "<!-- heyeddi-always-on:" not in rules.read_text(encoding="utf-8")

    expected_hooks = (
        "agy_session_start.py",
        "agy_before_shell.py",
        "agy_before_mcp.py",
        "agy_worktree_guard.py",
        "agy_limit_background.py",
        "agy_finish_guard.py",
    )
    for name in expected_hooks:
        assert (plugin_dir / "hooks" / name).is_file()

    ok_check = _run_installer(tmp_path, "--check")
    assert ok_check.returncode == 0, ok_check.stdout
    assert json.loads(ok_check.stdout)["ok"] is True

    (plugin_dir / "hooks" / "agy_before_shell.py").write_text("# drifted\n", encoding="utf-8")
    stale_check = _run_installer(tmp_path, "--check")
    assert stale_check.returncode == 1
    assert "stale: hooks/agy_before_shell.py" in json.loads(stale_check.stdout)["problems"]

    (plugin_dir / "rules" / "AGENTS.md").unlink()
    missing_check = _run_installer(tmp_path, "--check")
    assert missing_check.returncode == 1
    assert "missing: rules/AGENTS.md" in json.loads(missing_check.stdout)["problems"]


def test_invalid_plugin_name_rejected(tmp_path: Path) -> None:
    res = _run_installer(tmp_path, "--plugin-name", "Bad Name!")
    assert res.returncode == 2
    assert json.loads(res.stdout)["ok"] is False


def test_before_shell_allows_read_asks_for_apply_and_denies_a_wipe(plugin_dir: Path) -> None:
    allow = _run_hook(
        plugin_dir,
        "agy_before_shell.py",
        {"cwd": str(REPO_ROOT), "toolCall": {"name": "run_command", "args": {"CommandLine": "ls -la"}}},
    )
    assert allow == {"decision": "allow"}

    for command, decision, words in (("terraform apply", "ask", "Undo:"), ("terraform destroy", "deny", "Blocked")):
        out = _run_hook(
            plugin_dir,
            "agy_before_shell.py",
            {"cwd": str(REPO_ROOT), "toolCall": {"name": "run_command", "args": {"CommandLine": command}}},
        )
        assert out["decision"] == decision and words in out["reason"]


def test_before_mcp_asks_for_firebase_write_and_allows_read(plugin_dir: Path) -> None:
    asked = _run_hook(
        plugin_dir,
        "agy_before_mcp.py",
        {
            "cwd": str(REPO_ROOT),
            "toolCall": {
                "name": "call_mcp_tool",
                "args": {"ServerName": "firebase", "ToolName": "firebase_deploy", "Arguments": {}},
            },
        },
    )
    assert asked["decision"] == "ask" and "Undo:" in asked["reason"]

    allow = _run_hook(
        plugin_dir,
        "agy_before_mcp.py",
        {
            "cwd": str(REPO_ROOT),
            "toolCall": {
                "name": "call_mcp_tool",
                "args": {"ServerName": "neon", "ToolName": "list_projects", "Arguments": {}},
            },
        },
    )
    assert allow == {"decision": "allow"}


def test_worktree_guard_allows_status_and_denies_foreign_edit(
    plugin_dir: Path, tmp_path: Path
) -> None:
    main = tmp_path / "repo"
    owned = tmp_path / "wts" / "repo" / "owned"
    home = tmp_path / "heyeddi-home"
    main.mkdir()
    home.mkdir()
    (home / "preferences.json").write_text(
        json.dumps({"git": {"worktree_root": str(tmp_path / "wts")}}),
        encoding="utf-8",
    )

    def git(cwd: Path, *args: str) -> None:
        subprocess.run(
            ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
            cwd=cwd,
            check=True,
            capture_output=True,
            env=CLEAN_ENV,
        )

    git(main, "init", "-q", "-b", "main")
    git(main, "commit", "-qm", "base", "--allow-empty")
    git(main, "worktree", "add", "-q", "-b", "feature", str(owned))
    prev = os.environ.get("HEYEDDI_HOME")
    os.environ["HEYEDDI_HOME"] = str(home)
    try:
        sw.claim(owned, "s-owner", task="t", pr=None)
    finally:
        if prev is None:
            os.environ.pop("HEYEDDI_HOME", None)
        else:
            os.environ["HEYEDDI_HOME"] = prev

    allow = _run_hook(
        plugin_dir,
        "agy_worktree_guard.py",
        {
            "cwd": str(main),
            "conversationId": "s-other",
            "toolCall": {"name": "run_command", "args": {"CommandLine": "git status"}},
        },
        env_extra={"HEYEDDI_HOME": str(home)},
    )
    assert allow == {"decision": "allow"}

    deny = _run_hook(
        plugin_dir,
        "agy_worktree_guard.py",
        {
            "cwd": str(main),
            "conversationId": "s-other",
            "toolCall": {"name": "edit_file", "args": {"Path": str(owned / "src" / "app.py")}},
        },
        env_extra={"HEYEDDI_HOME": str(home)},
    )
    assert deny["decision"] == "deny"
    assert "~/.agents/skills/heyeddi/scripts/session_worktree.py" in deny["reason"]
    assert "~/.claude/hooks/" not in deny["reason"]


def test_limit_background_gates_memory_and_skips_foreground(plugin_dir: Path) -> None:
    deny = _run_hook(
        plugin_dir,
        "agy_limit_background.py",
        {"cwd": str(REPO_ROOT), "toolCall": {"name": "invoke_subagent", "args": {}}},
        env_extra={"HEYEDDI_MIN_FREE_MB": "999999"},
    )
    assert deny["decision"] == "deny"

    fg_allow = _run_hook(
        plugin_dir,
        "agy_limit_background.py",
        {
            "cwd": str(REPO_ROOT),
            "toolCall": {"name": "run_command", "args": {"CommandLine": "pytest", "WaitMsBeforeAsync": 5000}},
        },
        env_extra={"HEYEDDI_MIN_FREE_MB": "999999"},
    )
    assert fg_allow == {"decision": "allow"}


def test_finish_guard_skips_non_normal_or_active_continuation(plugin_dir: Path) -> None:
    assert _run_hook(
        plugin_dir,
        "agy_finish_guard.py",
        {
            "cwd": str(REPO_ROOT),
            "conversationId": "conv-1",
            "terminationReason": "ERROR",
            "continuationActive": False,
        },
    ) == {}
    assert _run_hook(
        plugin_dir,
        "agy_finish_guard.py",
        {
            "cwd": str(REPO_ROOT),
            "conversationId": "conv-1",
            "terminationReason": "NO_TOOL_CALL",
            "continuationActive": True,
        },
    ) == {}


def test_session_start_injects_conversation_id(plugin_dir: Path) -> None:
    res = _run_hook(
        plugin_dir,
        "agy_session_start.py",
        {"cwd": str(REPO_ROOT), "conversationId": "conv-xyz", "workspacePaths": [str(REPO_ROOT)]},
    )
    msg = res["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert "conv-xyz" in msg
    assert "HeyEddi session start" in msg
