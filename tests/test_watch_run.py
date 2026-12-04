"""watch_run ends on every path and returns the run, the log tail, and the release."""
from __future__ import annotations

from pathlib import Path

import pytest

from _skill_loader import load_skill_script

RUN = {"databaseId": 5, "status": "completed", "conclusion": "success", "url": "https://github.com/o/r/actions/runs/5"}
LIVE = {**RUN, "status": "in_progress", "conclusion": ""}
BAD = {**RUN, "conclusion": "failure"}


class Clock:
    now = 0.0

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


def _watch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, polls: list, **kw) -> dict:
    mod = load_skill_script("heyeddi-ci-fails", "watch_run")
    monkeypatch.setattr(mod, "failed_log_tail", lambda root, url: "step 4 failed")
    clock, queue = Clock(), list(polls)
    read = lambda root, wf, sha: queue.pop(0) if len(queue) > 1 else queue[0]  # noqa: E731
    args = {"timeout_s": 60, "interval_s": 10, "grace_s": 30}
    args.update(kw)
    return mod.watch(tmp_path, "release.yml", "abc", read=read, sleep=clock.sleep, clock=clock, **args)


def test_success_after_waiting(tmp_path, monkeypatch) -> None:
    result = _watch(tmp_path, monkeypatch, [[], [LIVE], [RUN]])
    assert result["outcome"] == "green" and result["waited_seconds"] == 20


def test_failure_carries_the_log_tail_and_link(tmp_path, monkeypatch) -> None:
    result = _watch(tmp_path, monkeypatch, [[BAD]])
    assert result["outcome"] == "failed" and result["log_tail"] == "step 4 failed"
    assert result["run"]["url"].endswith("/runs/5")


def test_still_running_at_the_deadline(tmp_path, monkeypatch) -> None:
    assert _watch(tmp_path, monkeypatch, [[LIVE]])["outcome"] == "pending"


def test_no_run_for_the_commit(tmp_path, monkeypatch) -> None:
    result = _watch(tmp_path, monkeypatch, [[]])
    assert result["outcome"] == "none" and result["waited_seconds"] == 30


def test_unreadable_three_times(tmp_path, monkeypatch) -> None:
    assert _watch(tmp_path, monkeypatch, [None])["outcome"] == "unreadable"


def test_a_missing_release_tag_fails_a_green_run(tmp_path, monkeypatch) -> None:
    mod = load_skill_script("heyeddi-ci-fails", "watch_run")
    clock = Clock()
    result = mod.watch(
        tmp_path, "release.yml", "abc", tag="v9.9.9", timeout_s=60, interval_s=10, grace_s=30,
        read=lambda *a: [RUN], tag_url=lambda root, tag: None, sleep=clock.sleep, clock=clock,
    )
    assert result["outcome"] == "failed" and "v9.9.9" in result["log_tail"]


def test_a_present_release_tag_is_reported(tmp_path, monkeypatch) -> None:
    mod = load_skill_script("heyeddi-ci-fails", "watch_run")
    clock = Clock()
    result = mod.watch(
        tmp_path, "release.yml", "abc", tag="v1.0.0", timeout_s=60, interval_s=10, grace_s=30,
        read=lambda *a: [RUN], tag_url=lambda root, tag: "https://github.com/o/r/releases/tag/v1.0.0",
        sleep=clock.sleep, clock=clock,
    )
    assert result["outcome"] == "green" and result["release"]["url"].endswith("v1.0.0")
