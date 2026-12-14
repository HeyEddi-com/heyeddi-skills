"""Always-on engineering excellence: plan gate, change gate, pre-merge wiring."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
ENG_SCRIPTS = ROOT / "skills" / "engineering-excellence" / "scripts"
PRE_MERGE = ROOT / "skills" / "pre-merge-gate" / "scripts" / "pre_merge_gate.py"
ORCH_SCRIPTS = ROOT / "skills" / "heyeddi" / "scripts"

sys.path.insert(0, str(ENG_SCRIPTS))
sys.path.insert(0, str(ORCH_SCRIPTS))

from audit_engineering import audit_engineering  # noqa: E402
from check_engineering_plan import check_engineering_plan  # noqa: E402
from _next_skill import suggest_next_skill  # noqa: E402


def _init_docs(project: Path) -> None:
    """A documented project: stack.json points map.architecture at a real file. Nothing is templated."""
    (project / ".heyeddi").mkdir(parents=True, exist_ok=True)
    (project / "ARCHITECTURE.md").write_text("# Architecture\n\nThe api calls the store; the store owns every write.\n", encoding="utf-8")
    (project / ".heyeddi" / "stack.json").write_text(
        json.dumps({"map": {"architecture": {"path": "ARCHITECTURE.md", "about": "how the parts fit"}}}), encoding="utf-8")


def _dangling_docs(project: Path) -> None:
    (project / ".heyeddi").mkdir(parents=True, exist_ok=True)
    (project / ".heyeddi" / "stack.json").write_text(
        json.dumps({"map": {"architecture": {"path": "ARCHITECTURE.md", "about": "how the parts fit"}}}), encoding="utf-8")


def test_init_writes_only_the_budget(tmp_path: Path) -> None:
    proc = subprocess.run([sys.executable, str(ENG_SCRIPTS / "init_engineering_docs.py"), "--project-root", str(tmp_path)],
                          cwd=str(ENG_SCRIPTS), capture_output=True, text=True)
    assert proc.returncode == 0, proc.stderr
    assert sorted(p.name for p in (tmp_path / ".heyeddi/docs/engineering").iterdir()) == ["budget.json"]


def test_plan_gate_warns_when_no_architecture_is_indexed(tmp_path: Path) -> None:
    result = check_engineering_plan(tmp_path, plan_text=None, plan_label="(none)")
    assert result["ok"] is True and result["error_count"] == 0
    assert result["always_on"] is True
    assert any("map.architecture" in f["message"] for f in result["findings"])


def test_plan_gate_errors_when_the_indexed_file_is_missing_or_empty(tmp_path: Path) -> None:
    _dangling_docs(tmp_path)
    result = check_engineering_plan(tmp_path, plan_text=None, plan_label="(none)")
    assert result["ok"] is False and result["error_count"] == 1
    (tmp_path / "ARCHITECTURE.md").write_text("", encoding="utf-8")
    assert check_engineering_plan(tmp_path, plan_text=None, plan_label="(none)")["ok"] is False


def test_plan_gate_passes_with_a_real_architecture_note(tmp_path: Path) -> None:
    _init_docs(tmp_path)
    result = check_engineering_plan(tmp_path, plan_text=None, plan_label="(none)")
    assert result["ok"] is True
    assert result["finding_count"] == 0
    assert "architecture" in " ".join(result["checklist"])


def test_audit_errors_when_the_indexed_file_is_missing(tmp_path: Path) -> None:
    (tmp_path / "src").mkdir()
    _dangling_docs(tmp_path)
    result = audit_engineering(tmp_path)
    assert result["ok"] is False
    errors = [f for f in result["findings"] if f["severity"] == "error"]
    assert errors
    assert all(f["principle"] == "Documentation" for f in errors)


def test_audit_check_cli_exit_codes(tmp_path: Path) -> None:
    script = ENG_SCRIPTS / "audit_engineering.py"
    _dangling_docs(tmp_path)
    missing = subprocess.run(
        [sys.executable, str(script), "--project-root", str(tmp_path), "--check"],
        cwd=str(ENG_SCRIPTS),
        capture_output=True,
        text=True,
    )
    assert missing.returncode != 0

    _init_docs(tmp_path)
    ok = subprocess.run(
        [sys.executable, str(script), "--project-root", str(tmp_path), "--check"],
        cwd=str(ENG_SCRIPTS),
        capture_output=True,
        text=True,
    )
    assert ok.returncode == 0
    payload = json.loads(ok.stdout)
    assert payload["ok"] is True


def test_audit_warn_does_not_fail_check(tmp_path: Path) -> None:
    _init_docs(tmp_path)
    src = tmp_path / "src"
    src.mkdir()
    fat = src / "FatView.vue"
    fat.write_text("\n".join(f"// line {i}" for i in range(450)), encoding="utf-8")
    result = audit_engineering(tmp_path)
    warns = [f for f in result["findings"] if f["severity"] == "warn"]
    errors = [f for f in result["findings"] if f["severity"] == "error"]
    assert warns
    assert not errors
    assert result["ok"] is True


def test_audit_extreme_file_is_error(tmp_path: Path) -> None:
    _init_docs(tmp_path)
    src = tmp_path / "src"
    src.mkdir()
    fat = src / "GodFile.vue"
    fat.write_text("\n".join(f"// line {i}" for i in range(850)), encoding="utf-8")
    result = audit_engineering(tmp_path)
    assert result["ok"] is False
    assert any(
        f["severity"] == "error" and f["principle"] == "KISS" for f in result["findings"]
    )


def test_pre_merge_includes_engineering_audit(tmp_path: Path) -> None:
    """Gate wires engineering-audit; hub sibling resolve → PASS when docs exist."""
    _init_docs(tmp_path)
    proc = subprocess.run(
        [
            sys.executable,
            str(PRE_MERGE),
            "--project-root",
            str(tmp_path),
            "--skip-backend",
            "--skip-duplicate-ui",
            "--skip-prose-audit",
            "--skip-visual-audit",
            "--skip-setup-audit",
        ],
        cwd=str(PRE_MERGE.parent),
        capture_output=True,
        text=True,
    )
    out = (proc.stdout or "") + (proc.stderr or "")
    assert "engineering-audit" in out
    assert "| engineering-audit | PASS |" in out or "| engineering-audit | SKIP |" in out
    if "| engineering-audit | PASS |" in out:
        assert proc.returncode == 0


def test_pre_merge_skip_engineering_flag(tmp_path: Path) -> None:
    proc = subprocess.run(
        [
            sys.executable,
            str(PRE_MERGE),
            "--project-root",
            str(tmp_path),
            "--skip-backend",
            "--skip-duplicate-ui",
            "--skip-prose-audit",
            "--skip-visual-audit",
            "--skip-engineering-audit",
            "--skip-setup-audit",
        ],
        cwd=str(PRE_MERGE.parent),
        capture_output=True,
        text=True,
    )
    out = (proc.stdout or "") + (proc.stderr or "")
    assert "| engineering-audit | SKIP |" in out
    assert proc.returncode == 0


def test_next_skill_handoff_to_engineering(tmp_path: Path) -> None:
    result = suggest_next_skill(tmp_path, current_skill="heyeddi-handoff", current_route="/settings")
    assert result["next"]["skill"] == "engineering-excellence"
    assert "audit_engineering" in result["next"]["prompt"]
    assert "/settings" in result["next"]["prompt"]


def test_next_skill_engineering_to_visual(tmp_path: Path) -> None:
    result = suggest_next_skill(
        tmp_path,
        current_skill="engineering-excellence",
        current_route="/settings",
        current_mode="audit",
    )
    assert result["next"]["skill"] == "visual-auditor"


def test_always_on_docs_exist() -> None:
    assert (ROOT / "docs" / "always-on-skills.md").is_file()
    assert (
        ROOT / "skills" / "engineering-excellence" / "reference" / "engineering-always-on.md"
    ).is_file()
    assert (
        ROOT / "skills" / "heyeddi-setup" / "reference" / "setup-always-on.md"
    ).is_file()
    assert (ROOT / "skills" / "heyeddi" / "reference" / "always-on.md").is_file()


def test_engineering_skill_declares_always_on() -> None:
    body = (ROOT / "skills" / "engineering-excellence" / "SKILL.md").read_text(encoding="utf-8")
    assert "ALWAYS-ON" in body or "Always on" in body
    assert "check_engineering_plan" in body
    manifest = json.loads(
        (ROOT / "skills" / "engineering-excellence" / "manifest.json").read_text(encoding="utf-8")
    )
    names = {t["name"] for t in manifest["tools"]}
    assert "check_engineering_plan" in names
    assert "audit_engineering" in names


def test_pipeline_includes_engineering_excellence_handoff_section() -> None:
    skill_md = ROOT / "skills" / "engineering-excellence" / "SKILL.md"
    assert "## When the task is complete: suggest next skills" in skill_md.read_text(
        encoding="utf-8"
    )


@pytest.mark.parametrize(
    "skill_name",
    [
        "heyeddi",
        "heyeddi-handoff",
        "project-engineering",
        "flutter-engineering",
        "design-handoff-flutter",
        "pre-merge-gate",
    ],
)
def test_implementers_mention_engineering_gate(skill_name: str) -> None:
    body = (ROOT / "skills" / skill_name / "SKILL.md").read_text(encoding="utf-8")
    assert "engineering" in body.lower()
    assert (
        "audit_engineering" in body
        or "check_engineering_plan" in body
        or "engineering-audit" in body
    )


def test_plan_gate_checklist_names_event_driven_rules(tmp_path: Path) -> None:
    _init_docs(tmp_path)
    result = check_engineering_plan(tmp_path, None, "plan.md")
    assert any("event-driven-work.md" in item for item in result["checklist"])


@pytest.mark.parametrize("plan", [
    "Add a UserManagerFactory and AbstractBaseService for future scale.",
    "Add a Cloud Scheduler cron that runs every minute. Uses claude-opus-5-5 and a Firestore listener.",
    "Fix the click listener on the realtime badge.",
])
def test_plan_gate_never_judges_plan_words(tmp_path: Path, plan: str) -> None:
    # Words are the agent's to judge from the checklist; a script matching them only adds noise.
    _init_docs(tmp_path)
    result = check_engineering_plan(tmp_path, plan_text=plan, plan_label="plan.md")
    assert result["ok"] is True
    assert result["findings"] == []
    assert any("move the bill" in item for item in result["checklist"])

