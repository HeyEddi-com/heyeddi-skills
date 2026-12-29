"""The tree published for Anthropic's directory: real files only."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "scripts" / "build-directory-tree.py"


def build(out: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--out", str(out)],
        capture_output=True,
        text=True,
    )


def test_tree_has_no_symlinks_and_every_plugin_has_its_skills(tmp_path: Path) -> None:
    out = tmp_path / "tree"
    result = build(out)
    assert result.returncode == 0, result.stderr
    assert [p for p in out.rglob("*") if p.is_symlink()] == []
    packs = [json.loads(p.read_text()) for p in (REPO / "packs").glob("*.json")]
    assert packs
    for pack in packs:
        plugin = out / "plugins" / pack["plugin"]
        for skill in pack["skills"]:
            assert (plugin / "skills" / skill / "SKILL.md").is_file()
        assert (plugin / "README.md").is_file()
        assert (plugin / ".claude-plugin" / "plugin.json").is_file()
        assert (plugin / ".claude-plugin" / "icon.png").is_file()
        assert not (plugin / ".cursor-plugin").exists()
    assert (out / "LICENSE").is_file()
    assert (out / ".claude-plugin" / "marketplace.json").is_file()


def test_refuses_a_folder_that_has_files(tmp_path: Path) -> None:
    (tmp_path / "keep.txt").write_text("mine")
    result = build(tmp_path)
    assert result.returncode == 1
    assert (tmp_path / "keep.txt").read_text() == "mine"


def test_leaves_the_repo_links_in_place(tmp_path: Path) -> None:
    before = sorted(str(p) for p in (REPO / "plugins").rglob("*") if p.is_symlink())
    assert build(tmp_path / "tree").returncode == 0
    after = sorted(str(p) for p in (REPO / "plugins").rglob("*") if p.is_symlink())
    assert before == after


def test_every_plugin_readme_is_long_enough_for_the_listing() -> None:
    for readme in (REPO / "plugins").glob("*/README.md"):
        text = readme.read_text()
        assert len(text.split()) >= 60, readme
        assert "--marketplace" not in text, readme


def test_publish_pushes_real_files_and_skips_an_unchanged_tree(tmp_path: Path) -> None:
    remote = tmp_path / "remote.git"
    subprocess.run(["git", "init", "-q", "--bare", str(remote)], check=True)
    publish = [str(REPO / "scripts" / "publish-directory-branch.sh"), "--remote", str(remote)]
    first = subprocess.run(publish, capture_output=True, text=True)
    assert first.returncode == 0, first.stderr
    files = subprocess.run(
        ["git", "-C", str(remote), "ls-tree", "-r", "directory"],
        capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    assert files
    assert not [line for line in files if line.startswith("120000")]
    second = subprocess.run(publish, capture_output=True, text=True)
    assert "already matches" in second.stdout
