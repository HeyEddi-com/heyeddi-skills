"""watch_checks ends on every path and returns the result the agent needs."""
from __future__ import annotations

from pathlib import Path

import pytest

from _skill_loader import load_skill_script

ACTIONS = {"__typename": "CheckRun", "workflowName": "CI"}
OK = {**ACTIONS, "name": "unit", "status": "COMPLETED", "conclusion": "SUCCESS"}
RUNNING = {**ACTIONS, "name": "e2e", "status": "IN_PROGRESS", "conclusion": ""}
BAD = {
    **ACTIONS,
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

    args = {"timeout_s": 60, "interval_s": 10, "grace_s": 30, "local": lambda root, branch: None,
            "workflows": lambda root: True}
    args.update(kw)
    return mod.watch(tmp_path, 7, read=read, sleep=clock.sleep, clock=clock, **args)


def _pr(*rollup: dict, sha: str = "a1") -> dict:
    return {"headRefOid": sha, "headRefName": "feat/x", "statusCheckRollup": list(rollup)}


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


# --- Guard: external checks finish before GitHub Actions creates its jobs -------------------

def _app_check(name: str, status: str = "COMPLETED", conclusion: str = "SUCCESS") -> dict:
    """A check run from another GitHub App (HeyEddi Code Review): no workflowName."""
    return {"__typename": "CheckRun", "workflowName": "", "name": name, "status": status, "conclusion": conclusion}


RUNNERS = _app_check("HeyEddi Actions runners")
REVIEWER_QUEUED = _app_check("HeyEddi Reviewer", "QUEUED", "")


def _job(name: str, status: str = "COMPLETED", conclusion: str = "SUCCESS") -> dict:
    return {**ACTIONS, "name": name, "status": status, "conclusion": conclusion}


def test_gateway_146_timeline_is_not_green_before_actions_jobs_exist(tmp_path, monkeypatch) -> None:
    """heyeddi-api-gateway#146: Actions runners passed at 03:08:17Z; tests and e2e started at 03:10:10Z."""
    polls = [
        _pr(RUNNERS),
        _pr(RUNNERS, REVIEWER_QUEUED),
        _pr(RUNNERS, REVIEWER_QUEUED, _job("tests", "IN_PROGRESS", ""), _job("e2e-emulator", "QUEUED", "")),
        _pr(RUNNERS, REVIEWER_QUEUED, _job("tests"), _job("e2e-emulator")),
        _pr(RUNNERS, _app_check("HeyEddi Reviewer"), _job("tests"), _job("e2e-emulator")),
    ]
    result = _run(tmp_path, monkeypatch, polls, timeout_s=300)
    assert result["outcome"] == "green" and result["waited_seconds"] == 40


def test_external_check_alone_ends_as_none_after_the_grace(tmp_path, monkeypatch) -> None:
    result = _run(tmp_path, monkeypatch, [_pr(RUNNERS)])
    assert result["outcome"] == "none" and result["waited_seconds"] == 30
    assert "no GitHub Actions job" in result["detail"]


def test_external_check_alone_is_green_without_workflows(tmp_path, monkeypatch) -> None:
    result = _run(tmp_path, monkeypatch, [_pr(RUNNERS)], workflows=lambda root: False)
    assert result["outcome"] == "green" and result["waited_seconds"] == 0


def test_workflows_are_looked_up_once(tmp_path, monkeypatch) -> None:
    calls: list[Path] = []
    _run(tmp_path, monkeypatch, [_pr(RUNNERS)], workflows=lambda root: calls.append(root) or True)
    assert len(calls) == 1


def test_judge_requires_an_actions_job_only_when_asked() -> None:
    mod = load_skill_script("heyeddi-ci-fails", "watch_checks")
    assert mod.judge([RUNNERS], fail_fast=True)[0] == "green"
    assert mod.judge([RUNNERS], fail_fast=True, require_actions=True)[0] is None
    assert mod.judge([RUNNERS, OK], fail_fast=True, require_actions=True)[0] == "green"


# --- Guard: right after a push the PR still shows the previous commit -----------------------

def test_waits_until_the_pr_head_reaches_the_local_commit(tmp_path, monkeypatch) -> None:
    polls = [_pr(OK, sha="old"), _pr(OK, sha="old"), _pr(RUNNING, sha="new"), _pr(OK, sha="new")]
    result = _run(tmp_path, monkeypatch, polls, local=lambda root, branch: "new")
    assert result["outcome"] == "green" and result["head_sha"] == "new" and result["waited_seconds"] == 30


def test_old_commit_failure_is_not_reported_after_a_push(tmp_path, monkeypatch) -> None:
    polls = [_pr(BAD, sha="old"), _pr(OK, sha="new")]
    result = _run(tmp_path, monkeypatch, polls, local=lambda root, branch: "new")
    assert result["outcome"] == "green" and result["head_sha"] == "new"


def test_unpushed_local_commit_ends_as_none_with_the_reason(tmp_path, monkeypatch) -> None:
    result = _run(tmp_path, monkeypatch, [_pr(OK, sha="old")], local=lambda root, branch: "new")
    assert result["outcome"] == "none" and result["head_sha"] is None
    assert "not the local commit" in result["detail"]


def test_local_head_is_used_only_on_the_pr_branch(tmp_path, monkeypatch) -> None:
    mod = load_skill_script("heyeddi-ci-fails", "watch_checks")
    sha = "a" * 40
    answers = {("git", "branch", "--show-current"): "feat/x", ("git", "rev-parse", "HEAD"): sha}
    monkeypatch.setattr(mod, "run_command", lambda cmd, root, timeout=0: answers[tuple(cmd)])
    assert mod.local_head(tmp_path, "feat/x") == sha
    assert mod.local_head(tmp_path, "other") is None
    assert mod.local_head(tmp_path, "") is None


def test_unknown_workflow_count_counts_as_having_workflows(tmp_path, monkeypatch) -> None:
    mod = load_skill_script("heyeddi-ci-fails", "watch_checks")
    for raw, expected in (("0", False), ("2", True), ("[exit 1]\nHTTP 404", True)):
        monkeypatch.setattr(mod, "run_command", lambda cmd, root, timeout=0, raw=raw: raw)
        assert mod.repo_has_workflows(tmp_path) is expected
