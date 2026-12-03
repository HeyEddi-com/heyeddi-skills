"""The Stop hook that refuses a turn ending while this session's own work is unfinished.

It measures git state and the pre-merge gate's stamp, never the wording of the reply.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / "skills"
sys.path.insert(0, str(SKILLS / "heyeddi" / "scripts"))

import finish_guard  # noqa: E402
import worktree_guard  # noqa: E402

SESSION = "sess-1"


def _git(cwd: Path, *args: str) -> str:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    env.update(GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@e", GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@e")
    proc = subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True, text=True, env=env)
    return proc.stdout.strip()


@pytest.fixture()
def repo(tmp_path: Path) -> tuple[Path, Path]:
    """A main checkout with an origin, and a pushed feature worktree owned by SESSION."""
    origin = tmp_path / "origin.git"
    _git(tmp_path, "init", "-q", "--bare", "-b", "main", str(origin))
    main = tmp_path / "main"
    _git(tmp_path, "init", "-q", "-b", "main", str(main))
    (main / "a.txt").write_text("a\n")
    _git(main, "add", ".")
    _git(main, "commit", "-qm", "init")
    _git(main, "remote", "add", "origin", str(origin))
    _git(main, "push", "-q", "-u", "origin", "main")
    wt = tmp_path / "wt" / "feature"
    _git(main, "worktree", "add", "-q", "-b", "feat", str(wt))
    (wt / "b.txt").write_text("b\n")
    _git(wt, "add", ".")
    _git(wt, "commit", "-qm", "feat")
    _git(wt, "push", "-q", "-u", "origin", "feat")
    git_dir = Path(_git(wt, "rev-parse", "--absolute-git-dir"))
    (git_dir / finish_guard.MARKER_NAME).write_text(json.dumps({"owner": SESSION}))
    return main, wt


def _stamp(wt: Path) -> None:
    git_dir = Path(_git(wt, "rev-parse", "--absolute-git-dir"))
    (git_dir / finish_guard.SIGNOFF_NAME).write_text(json.dumps({"head": _git(wt, "rev-parse", "HEAD")}))


def _event(main: Path, **extra: object) -> dict:
    return {"session_id": SESSION, "cwd": str(main), "stop_hook_active": False, **extra}


def test_no_signoff_at_head_blocks_once(repo: tuple[Path, Path]) -> None:
    main, _ = repo
    assert "pre-merge-gate --signoff has not passed" in finish_guard.decide(_event(main))
    assert finish_guard.decide(_event(main, stop_hook_active=True)) == ""


def test_signed_off_and_pushed_work_passes(repo: tuple[Path, Path]) -> None:
    main, wt = repo
    _stamp(wt)
    assert finish_guard.decide(_event(main)) == ""


def test_uncommitted_changes_block(repo: tuple[Path, Path]) -> None:
    main, wt = repo
    _stamp(wt)
    (wt / "c.txt").write_text("c\n")
    assert "uncommitted changes" in finish_guard.decide(_event(main))


def test_unpushed_commit_blocks_and_an_old_stamp_counts_as_missing(repo: tuple[Path, Path]) -> None:
    main, wt = repo
    _stamp(wt)
    (wt / "c.txt").write_text("c\n")
    _git(wt, "add", ".")
    _git(wt, "commit", "-qm", "more")
    reason = finish_guard.decide(_event(main))
    assert "1 commit(s) not pushed" in reason
    assert "has not passed" in reason


def test_merged_work_passes(repo: tuple[Path, Path]) -> None:
    main, wt = repo
    _git(wt, "push", "-q", "origin", "feat:main")
    _git(main, "fetch", "-q", "origin")
    assert finish_guard.decide(_event(main)) == ""


def test_other_sessions_worktrees_are_ignored(repo: tuple[Path, Path]) -> None:
    main, _ = repo
    assert finish_guard.decide({**_event(main), "session_id": "someone-else"}) == ""


def test_wording_alone_never_blocks(tmp_path: Path) -> None:
    event = {"session_id": SESSION, "cwd": str(tmp_path), "last_assistant_message": "Should I start phase 2?"}
    assert finish_guard.decide(event) == ""


def test_gate_stamp_name_matches_the_hook() -> None:
    gate = (SKILLS / "pre-merge-gate" / "scripts" / "pre_merge_gate.py").read_text(encoding="utf-8")
    assert f'SIGNOFF_STAMP = "{finish_guard.SIGNOFF_NAME}"' in gate


def test_install_registers_the_stop_hook(tmp_path: Path) -> None:
    worktree_guard.install(tmp_path)
    worktree_guard.install(tmp_path)
    data = json.loads((tmp_path / "settings.json").read_text())
    assert len(data["hooks"]["Stop"]) == 1
    assert (tmp_path / "hooks" / "finish_guard.py").is_file()


def test_chat_modes_never_end_a_turn_on_the_agents_own_next_step() -> None:
    modes = SKILLS / "heyeddi-communication" / "reference" / "modes"
    for path in modes.glob("*.md"):
        text = path.read_text(encoding="utf-8")
        assert "the action you take now" not in text, path.name
        assert "Next: rerun pytest" not in text, path.name
