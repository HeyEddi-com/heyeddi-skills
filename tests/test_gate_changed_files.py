"""The gate judges prose and engineering findings only in changed files (row 488).

A violation already in an unchanged file is reported as information; one in a file the
branch changes fails. The contrast audit looks for a Python that has Playwright first.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

from _skill_loader import load_skill_script

ROOT = Path(__file__).resolve().parents[1]
GATE_DIR = ROOT / "skills" / "pre-merge-gate" / "scripts"
PRE_MERGE = GATE_DIR / "pre_merge_gate.py"
PROSE = ROOT / "skills" / "heyeddi-design" / "scripts" / "verify_prose.py"
ENGINEERING = ROOT / "skills" / "engineering-excellence" / "scripts" / "audit_engineering.py"

DASHED = "<template><p>Save — then leave.</p></template>\n"
CLEAN = "<template><p>Save, then leave.</p></template>\n"
LONG = "<template><div /></template>\n" + "// line\n" * 900


def _git(root: Path, *args: str) -> None:
    subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        cwd=root,
        check=True,
        capture_output=True,
    )


def _write(root: Path, rel: str, text: str) -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


@pytest.fixture()
def repo(tmp_path: Path) -> Path:
    """A `main` branch whose old files already break both audits, then a feature branch."""
    _write(tmp_path, "src/OldView.vue", DASHED)
    _write(tmp_path, "src/OldLong.vue", LONG)
    _write(tmp_path, "src/Touched.vue", CLEAN)
    _git(tmp_path, "init", "-q", "-b", "main")
    _git(tmp_path, "add", "-A")
    _git(tmp_path, "commit", "-qm", "base")
    _git(tmp_path, "checkout", "-q", "-b", "feature")
    return tmp_path


def _audit(script: Path, root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(script), "--project-root", str(root), "--check", *args],
        cwd=script.parent,
        capture_output=True,
        text=True,
    )


def _gate(root: Path, *args: str) -> str:
    skips = ("--skip-backend", "--skip-duplicate-ui", "--skip-visual-audit", "--skip-setup-audit",
             "--skip-cost-estimate", "--skip-flutter")
    proc = subprocess.run(
        [sys.executable, str(PRE_MERGE), "--project-root", str(root), *skips, *args],
        cwd=GATE_DIR,
        capture_output=True,
        text=True,
    )
    return proc.stdout + proc.stderr


def _row(out: str, name: str) -> str:
    return next(line for line in out.splitlines() if line.startswith(f"| {name} |"))


# --- audits: opt-in --files, default unchanged ---


def test_prose_without_files_flag_keeps_judging_the_whole_repo(repo: Path) -> None:
    assert _audit(PROSE, repo).returncode == 1


def test_prose_violation_in_unchanged_file_does_not_fail(repo: Path) -> None:
    proc = _audit(PROSE, repo, "--files", "src/Touched.vue")
    data = json.loads(proc.stdout)
    assert proc.returncode == 0
    assert data["ok"] is True and data["issue_count"] == 0
    assert data["repo_issue_count"] == 1


def test_prose_violation_in_changed_file_fails(repo: Path) -> None:
    _write(repo, "src/Touched.vue", DASHED)
    proc = _audit(PROSE, repo, "--files", "src/Touched.vue")
    assert proc.returncode == 1
    assert "src/Touched.vue" in proc.stderr


def test_prose_empty_file_list_blocks_nothing(repo: Path) -> None:
    assert _audit(PROSE, repo, "--files").returncode == 0


def test_engineering_without_files_flag_keeps_judging_the_whole_repo(repo: Path) -> None:
    assert _audit(ENGINEERING, repo).returncode == 1


def test_engineering_error_in_unchanged_file_does_not_fail(repo: Path) -> None:
    proc = _audit(ENGINEERING, repo, "--files", "src/Touched.vue")
    data = json.loads(proc.stdout)
    assert proc.returncode == 0
    assert data["error_count"] == 0 and data["repo_error_count"] >= 1


def test_engineering_editing_a_long_file_still_fails(repo: Path) -> None:
    proc = _audit(ENGINEERING, repo, "--files", "src/OldLong.vue")
    assert proc.returncode == 1
    assert "src/OldLong.vue" in proc.stderr


# --- changed-file detection ---


def test_changed_files_are_relative_to_the_merge_base(repo: Path) -> None:
    changed_mod = load_skill_script("pre-merge-gate", "_changed_files")
    _write(repo, "src/Touched.vue", DASHED)
    _git(repo, "commit", "-qam", "edit")
    _write(repo, "src/New.vue", CLEAN)
    names, how = changed_mod.changed_files(repo, None)
    assert names == ["src/New.vue", "src/Touched.vue"]
    assert "main" in how


def test_changed_files_are_relative_to_the_project_root(repo: Path) -> None:
    changed_mod = load_skill_script("pre-merge-gate", "_changed_files")
    _write(repo, "src/Touched.vue", DASHED)
    _write(repo, "other/x.md", "x\n")
    names, _ = changed_mod.changed_files(repo / "src", None)
    assert names == ["Touched.vue"]


def test_changed_files_outside_git_is_unknown(tmp_path: Path) -> None:
    changed_mod = load_skill_script("pre-merge-gate", "_changed_files")
    assert changed_mod.changed_files(tmp_path, None)[0] is None


# --- gate end to end ---


def test_gate_passes_when_only_old_files_have_findings(repo: Path) -> None:
    out = _gate(repo)
    assert "| prose-audit | PASS |" in out
    assert "repo-wide 1 (info)" in _row(out, "prose-audit")
    assert "| engineering-audit | PASS |" in out
    assert "(info)" in _row(out, "engineering-audit")


def test_gate_fails_on_a_finding_in_a_changed_file(repo: Path) -> None:
    _write(repo, "src/Touched.vue", DASHED)
    _git(repo, "commit", "-qam", "edit")
    out = _gate(repo)
    assert "| prose-audit | FAIL |" in out
    assert "1 issue(s) in 1 changed file(s)" in _row(out, "prose-audit")


def test_gate_all_files_flag_restores_repo_wide_judging(repo: Path) -> None:
    out = _gate(repo, "--all-files")
    assert "| prose-audit | FAIL |" in out
    assert "| engineering-audit | FAIL |" in out


# --- contrast: Playwright lookup ---


def _gate_module():
    if str(GATE_DIR) not in sys.path:
        sys.path.insert(0, str(GATE_DIR))
    import pre_merge_gate  # noqa: PLC0415

    return pre_merge_gate


def test_playwright_lookup_prefers_the_configured_python(tmp_path: Path, monkeypatch) -> None:
    changed_mod = load_skill_script("pre-merge-gate", "_changed_files")
    fake = tmp_path / "py"
    fake.write_text("", encoding="utf-8")
    monkeypatch.setenv("HEYEDDI_PLAYWRIGHT_PYTHON", str(fake))
    monkeypatch.setattr(
        changed_mod, "_playwright_executable", lambda python, root: python if python == str(fake) else None
    )
    assert changed_mod.playwright_python(tmp_path) == str(fake)


def test_playwright_lookup_falls_back_to_python_on_path(tmp_path: Path, monkeypatch) -> None:
    changed_mod = load_skill_script("pre-merge-gate", "_changed_files")
    fake = tmp_path / "python3"
    fake.write_text("", encoding="utf-8")
    monkeypatch.delenv("HEYEDDI_PLAYWRIGHT_PYTHON", raising=False)
    monkeypatch.setattr(changed_mod.shutil, "which", lambda name: str(fake) if name == "python3" else None)
    monkeypatch.setattr(
        changed_mod, "_playwright_executable", lambda python, root: python if python == str(fake) else None
    )
    assert changed_mod.playwright_python(tmp_path) == str(fake)


def test_playwright_lookup_returns_none_when_no_python_has_it(tmp_path: Path, monkeypatch) -> None:
    changed_mod = load_skill_script("pre-merge-gate", "_changed_files")
    monkeypatch.setattr(changed_mod, "_playwright_executable", lambda python, root: None)
    assert changed_mod.playwright_python(tmp_path) is None


@pytest.fixture()
def ui_project(tmp_path: Path) -> Path:
    _write(tmp_path, "package.json", '{"dependencies": {"vue": "3"}}')
    _write(tmp_path, ".heyeddi/product.md", "Routes: `/home`\n")
    return tmp_path


@pytest.mark.parametrize(
    ("changed", "status", "words"),
    [
        (["README.md"], "SKIP", "changes no UI files"),
        (["src/HomeView.vue"], "FAIL", "Install Playwright for Python"),
        (None, "FAIL", "HEYEDDI_PLAYWRIGHT_PYTHON"),
    ],
)
def test_contrast_without_playwright(ui_project: Path, monkeypatch, changed, status, words) -> None:
    gate = _gate_module()
    monkeypatch.setattr(gate, "playwright_python", lambda root: None)
    monkeypatch.setattr(gate, "find_skill_script", lambda *a: Path(__file__))
    rows: list[tuple[str, str, str]] = []
    gate.run_visual_checks(ui_project, rows, require=True, changed=changed)
    assert rows == [("contrast-audit", status, rows[0][2])]
    assert words in rows[0][2]


def test_contrast_runs_with_the_python_that_has_playwright(ui_project: Path, monkeypatch) -> None:
    gate = _gate_module()
    used: list[str | None] = []
    monkeypatch.setenv("DEV_SERVER_URL", "http://127.0.0.1:9")
    monkeypatch.setattr(gate, "playwright_python", lambda root: "/opt/pw/python")
    monkeypatch.setattr(gate, "find_skill_script", lambda *a: Path(__file__))
    monkeypatch.setattr(gate, "run_skill_script", lambda *a, python=None: used.append(python) or "ok")
    rows: list[tuple[str, str, str]] = []
    gate.run_visual_checks(ui_project, rows, require=True, changed=["src/HomeView.vue"])
    assert used == ["/opt/pw/python"]
    assert rows == [("contrast-audit/home", "PASS", "ok")]


def test_base_ref_overrides_the_default_branch(repo: Path) -> None:
    changed_mod = load_skill_script("pre-merge-gate", "_changed_files")
    _write(repo, "src/Touched.vue", DASHED)
    _git(repo, "commit", "-qam", "edit")
    _git(repo, "branch", "dev")
    names, how = changed_mod.changed_files(repo, None, "dev")
    assert names == [] and "dev" in how


def test_old_audit_without_files_flag_falls_back_to_whole_repo(monkeypatch) -> None:
    gate = _gate_module()
    calls: list[list[str]] = []

    def fake(root, skill, script, args, python=None):
        calls.append(args)
        return "[exit 2]\nerror: unrecognized arguments: --files a.vue" if "--files" in args else '{"ok": true}'

    monkeypatch.setattr(gate, "run_skill_script", fake)
    out, scope, how = gate.run_scoped_audit(Path("."), "heyeddi-design", "s.py", ["--check"], ["a.vue"])
    assert calls == [["--check", "--files", "a.vue"], ["--check"]]
    assert out == '{"ok": true}' and scope is None and "update it" in how


def test_stack_pr_base_is_the_default_base(repo: Path) -> None:
    changed_mod = load_skill_script("pre-merge-gate", "_changed_files")
    _git(repo, "branch", "dev")
    _write(repo, ".heyeddi/stack.json", '{"git": {"pr_base": "dev"}}')
    assert changed_mod.default_branch_ref(repo) == "dev"


def test_generated_reports_are_not_changed_files(repo: Path) -> None:
    _write(repo, ".heyeddi/docs/cost-estimate-2026-01-01.md", "Cost — none.\n")
    out = _gate(repo)
    assert "in 0 changed file(s)" in _row(out, "prose-audit")


def test_playwright_probe_returns_the_real_interpreter(tmp_path: Path) -> None:
    """A pyenv shim resolves per folder; the gate must run the interpreter the probe found."""
    changed_mod = load_skill_script("pre-merge-gate", "_changed_files")
    probe = [sys.executable, "-c", "import playwright.sync_api"]
    has_it = subprocess.run(probe, capture_output=True).returncode == 0
    found = changed_mod._playwright_executable(sys.executable, tmp_path)
    assert found == (sys.executable if has_it else None)


def test_playwright_lookup_uses_the_poetry_env(tmp_path: Path, monkeypatch) -> None:
    changed_mod = load_skill_script("pre-merge-gate", "_changed_files")
    env_python = tmp_path / "env" / "bin" / "python"
    _write(tmp_path, "env/bin/python", "")
    monkeypatch.delenv("HEYEDDI_PLAYWRIGHT_PYTHON", raising=False)
    monkeypatch.setattr(changed_mod, "_poetry_python", lambda root: str(env_python))
    monkeypatch.setattr(changed_mod.shutil, "which", lambda name: None)
    monkeypatch.setattr(
        changed_mod, "_playwright_executable", lambda python, root: python if python == str(env_python) else None
    )
    assert changed_mod.playwright_python(tmp_path) == str(env_python)
