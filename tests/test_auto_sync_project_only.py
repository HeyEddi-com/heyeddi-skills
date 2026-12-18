"""Auto-sync writes only into project folders (verify_setup --check ran in /tmp and left .heyeddi/ behind)."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
COPIES = sorted((ROOT / "skills").glob("*/scripts/_auto_sync.py"))


def _load(path: Path):
    sys.path.insert(0, str(path.parent))
    try:
        spec = importlib.util.spec_from_file_location(f"_auto_sync_{path.parent.parent.name.replace('-', '_')}", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    finally:
        sys.path.remove(str(path.parent))


@pytest.mark.parametrize("path", COPIES, ids=lambda p: p.parent.parent.name)
def test_a_plain_folder_is_left_untouched(path, tmp_path):
    result = _load(path).ensure_heyeddi(tmp_path, once_per_process=False)
    assert result == {"status": "skipped", "reason": "not a project folder (no .git, .heyeddi or AGENTS.md)"}
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("marker", [".git", ".heyeddi"])
@pytest.mark.parametrize("path", COPIES, ids=lambda p: p.parent.parent.name)
def test_a_project_folder_still_gets_its_index(path, marker, tmp_path):
    (tmp_path / marker).mkdir()
    result = _load(path).ensure_heyeddi(tmp_path, once_per_process=False)
    assert result and result.get("status") != "skipped"
    assert (tmp_path / ".heyeddi" / "skills-index.json").is_file()


def test_verify_setup_check_writes_nothing_in_a_plain_folder(tmp_path):
    script = ROOT / "skills" / "heyeddi-setup" / "scripts" / "verify_setup.py"
    out = subprocess.run([sys.executable, str(script), "--check", "--project-root", str(tmp_path)], capture_output=True, text=True)
    assert json.loads(out.stdout)["complete"] is False
    assert list(tmp_path.iterdir()) == []
