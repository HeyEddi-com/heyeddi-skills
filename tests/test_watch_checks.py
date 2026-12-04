"""watch_checks ends on every path and returns the result the agent needs."""
from __future__ import annotations

from pathlib import Path

import pytest

from _skill_loader import load_skill_script

OK = {"name": "unit", "status": "COMPLETED", "conclusion": "SUCCESS"}
RUNNING = {"name": "e2e", "status": "IN_PROGRESS", "conclusion": ""}
BAD = {
    "name": "lint",
    "status": "COMPLETED",
    "conclusion": "FAILURE",
    "detailsUrl": "https://github.com/o/r/actions/runs/123/job/9",
}


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


def _run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, polls: list, **kw) -> dict:
    mod = load_skill_script("heyeddi-ci-fails", "watch_checks")
    monkeypatch.setattr(mod, "failed_log_tail", lambda root, url: "boom: line 3" if url else None)
    clock, queue = Clock(), list(polls)

    def read(root, pr):
        return queue.pop(0) if len(queue) > 1 else queue[0]

    args = {"timeout_s": 60, "interval_s": 10, "grace_s": 30}
    args.update(kw)
    return mod.watch(tmp_path, 7, read=read, sleep=clock.sleep, clock=clock, **args)


def _pr(*rollup: dict, sha: str = "a1") -> dict:
    return {"headRefOid": sha, "statusCheckRollup": list(rollup)}


def test_green_when_every_check_passed(tmp_path, monkeypatch) -> None:
    result = _run(tmp_path, monkeypatch, [_pr(RUNNING), _pr(OK)])
    assert result["outcome"] == "green" and result["waited_seconds"] == 10
    assert "pre_merge_gate" in result["next"]


def test_first_failure_returns_its_name_link_and_log(tmp_path, monkeypatch) -> None:
    result = _run(tmp_path, monkeypatch, [_pr(BAD, RUNNING)])
    assert result["outcome"] == "failed"
    assert result["failing"][0]["name"] == "lint"
    assert result["failing"][0]["detailsUrl"].endswith("/job/9")
    assert result["failing"][0]["log_tail"] == "boom: line 3"
    assert result["pending"] == ["e2e"]


def test_no_fail_fast_waits_for_the_rest(tmp_path, monkeypatch) -> None:
    result = _run(tmp_path, monkeypatch, [_pr(BAD, RUNNING), _pr(BAD, OK)], fail_fast=False)
    assert result["outcome"] == "failed" and result["waited_seconds"] == 10


def test_deadline_names_the_pending_checks(tmp_path, monkeypatch) -> None:
    result = _run(tmp_path, monkeypatch, [_pr(OK, RUNNING)])
    assert result["outcome"] == "pending" and result["pending"] == ["e2e"]
    assert result["waited_seconds"] == 60


def test_no_check_registered_ends_after_the_grace(tmp_path, monkeypatch) -> None:
    result = _run(tmp_path, monkeypatch, [_pr()])
    assert result["outcome"] == "none" and result["waited_seconds"] == 30


def test_a_check_that_registers_late_is_still_seen(tmp_path, monkeypatch) -> None:
    result = _run(tmp_path, monkeypatch, [_pr(), _pr(), _pr(OK)])
    assert result["outcome"] == "green"


def test_a_new_push_ends_the_wait(tmp_path, monkeypatch) -> None:
    result = _run(tmp_path, monkeypatch, [_pr(RUNNING), _pr(RUNNING, sha="b2")])
    assert result["outcome"] == "moved" and result["head_sha"] == "b2"


def test_three_unreadable_reads_in_a_row_end_the_wait(tmp_path, monkeypatch) -> None:
    result = _run(tmp_path, monkeypatch, [None])
    assert result["outcome"] == "unreadable"


def test_one_unreadable_read_is_survived(tmp_path, monkeypatch) -> None:
    result = _run(tmp_path, monkeypatch, [None, _pr(OK)])
    assert result["outcome"] == "green"


def test_every_outcome_has_an_exit_code_and_a_next_step(tmp_path, monkeypatch) -> None:
    mod = load_skill_script("heyeddi-ci-fails", "watch_checks")
    assert set(mod.EXIT) == {"green", "failed", "pending", "none", "moved", "unreadable"}
    assert len(set(mod.EXIT.values())) == len(mod.EXIT)
