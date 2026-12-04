"""pr_checks_wait.py: decision logic and the poll loop, with fake check-run JSON (no network)."""
from __future__ import annotations

import pytest

from _skill_loader import load_skill_script

w = load_skill_script("pre-merge-gate", "pr_checks_wait")

MIN = 60.0
OPTS = w.Options()


def run(name: str, status: str = "completed", conclusion: str | None = "success", run_id: int = 1, rid: int = 0) -> dict:
    url = f"https://github.com/o/r/actions/runs/{run_id}/job/9" if run_id else "https://ci.heyeddi.com"
    app = "github-actions" if run_id else "heyeddi-ci"
    return {"id": rid or run_id, "name": name, "status": status, "conclusion": conclusion, "details_url": url,
            "app": {"slug": app}}


def reviewer(status: str = "queued", conclusion: str | None = None) -> dict:
    return run("HeyEddi Reviewer", status, conclusion, run_id=0, rid=99)


def decide(runs: list[dict], statuses: list[dict] | None = None, elapsed: float = 0, since: float | None = None,
           opts=OPTS, workflows: bool = True):
    checks = w.classify(runs, statuses or [])
    return w.decide(checks, elapsed_s=elapsed, since_head_s=elapsed if since is None else since,
                    opts=opts, has_workflows=lambda: workflows)


def test_first_failure_wins_while_reviewer_and_others_queue() -> None:
    verdict = decide([run("tests", conclusion="failure", run_id=42), run("e2e", "in_progress", None), reviewer()])
    assert verdict.code == w.EXIT_FAILED and verdict.label == "FAILED"
    assert [c.name for c in verdict.failed] == ["tests"]
    lines = w.failure_lines(verdict, "o/r")
    assert "gh run view 42 -R o/r --log-failed" in lines[1]


@pytest.mark.parametrize("conclusion", ["cancelled", "timed_out", "startup_failure", "action_required"])
def test_other_bad_conclusions_fail(conclusion: str) -> None:
    assert decide([run("build", conclusion=conclusion)]).code == w.EXIT_FAILED


def test_failed_commit_status_fails() -> None:
    verdict = decide([run("tests")], [{"context": "ci/legacy", "state": "error", "target_url": "u"}])
    assert verdict.code == w.EXIT_FAILED and verdict.failed[0].name == "ci/legacy"


def test_pending_keeps_waiting_then_times_out() -> None:
    runs = [run("tests"), run("e2e", "in_progress", None)]
    assert decide(runs, elapsed=10 * MIN) is None
    verdict = decide(runs, elapsed=30 * MIN)
    assert verdict.code == w.EXIT_TIMEOUT and "e2e" in verdict.message


def test_reviewer_is_not_waited_for_by_default() -> None:
    verdict = decide([run("tests"), run("lint"), reviewer("queued")])
    assert verdict.code == w.EXIT_PASSED
    assert "2 checks passed" in verdict.message and "not waited for" in verdict.message


def test_failed_reviewer_does_not_fail_without_the_flag() -> None:
    assert decide([run("tests"), reviewer("completed", "failure")]).code == w.EXIT_PASSED


def test_include_reviewer_waits_then_names_it_on_timeout() -> None:
    opts = w.Options(include_reviewer=True)
    runs = [run("tests"), reviewer("queued")]
    assert decide(runs, elapsed=5 * MIN, opts=opts) is None
    verdict = decide(runs, elapsed=20 * MIN, opts=opts)
    assert verdict.code == w.EXIT_REVIEWER and verdict.label == "REVIEWER_TIMEOUT"
    assert "HeyEddi Reviewer is the only pending check" in verdict.message


def test_include_reviewer_missing_reviewer_times_out_too() -> None:
    opts = w.Options(include_reviewer=True)
    verdict = decide([run("tests")], elapsed=21 * MIN, opts=opts)
    assert verdict.code == w.EXIT_REVIEWER and "not reported" in verdict.message


def test_include_reviewer_pass_and_failure_and_skip() -> None:
    opts = w.Options(include_reviewer=True)
    assert decide([run("tests"), reviewer("completed", "success")], opts=opts).code == w.EXIT_PASSED
    assert decide([run("tests"), reviewer("completed", "failure")], opts=opts).code == w.EXIT_FAILED
    skipped = decide([run("tests"), reviewer("completed", "skipped")], opts=opts)
    assert skipped.code == w.EXIT_FAILED and "/heyeddi review" in skipped.message


def test_no_checks_waits_for_registration_then_reports_no_checks() -> None:
    assert decide([], since=1 * MIN) is None
    verdict = decide([], since=5 * MIN)
    assert verdict.code == w.EXIT_NO_CHECKS and verdict.label == "NO_CHECKS"


def test_only_reviewer_registered_still_counts_as_no_checks() -> None:
    assert decide([reviewer("queued")], since=1 * MIN) is None
    assert decide([reviewer("queued")], since=6 * MIN).code == w.EXIT_NO_CHECKS


def test_zero_checks_pass_only_when_repo_has_no_workflows() -> None:
    verdict = decide([], since=6 * MIN, workflows=False)
    assert verdict.code == w.EXIT_PASSED and "no GitHub Actions workflows" in verdict.message


def test_rerun_replaces_the_old_failed_run() -> None:
    runs = [run("tests", conclusion="failure", rid=1), run("tests", conclusion="success", rid=2)]
    assert decide(runs).code == w.EXIT_PASSED


def test_actions_runner_check_from_heyeddi_app_is_waited_for() -> None:
    runs = [run("tests"), run("HeyEddi Actions runners", "queued", None, run_id=0, rid=7)]
    assert decide(runs) is None


# ------------------------------------------------------------ loop with fakes


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.now += seconds


def loop(heads: list[str], snapshots: list[list[dict]], opts=OPTS, workflows: bool = True):
    clock = FakeClock()
    lines: list[str] = []
    calls = {"n": 0}

    def head() -> str:
        calls["n"] += 1
        return heads[min(calls["n"] - 1, len(heads) - 1)]

    def checks(sha: str):
        return w.classify(snapshots[min(calls["n"] - 1, len(snapshots) - 1)], [])

    src = w.Sources(head=head, checks=checks, has_workflows=lambda: workflows, clock=clock, sleep=clock.sleep,
                    out=lines.append)
    code = w.watch(src, opts, "o/r", interval_s=30)
    return code, lines, clock.now


def test_loop_reports_failure_on_the_poll_it_appears() -> None:
    snaps = [[], [run("tests", "in_progress", None)], [run("tests", conclusion="failure", run_id=5), reviewer()]]
    code, lines, elapsed = loop(["abc"], snaps)
    assert code == w.EXIT_FAILED and elapsed == 60
    assert lines[-1].startswith("FAILED: tests failed")
    assert any("gh run view 5" in line for line in lines)


def test_loop_right_after_push_never_passes_on_zero_checks() -> None:
    code, lines, elapsed = loop(["abc"], [[]])
    assert code == w.EXIT_NO_CHECKS and elapsed >= 5 * MIN
    assert lines[-1].startswith("NO_CHECKS:")


def test_loop_waits_while_local_head_is_ahead_then_follows_new_head() -> None:
    snaps = [[], [], [run("tests")]]
    code, lines, _ = loop(["", "", "new"], snaps)
    assert code == w.EXIT_PASSED and lines[-1].startswith("PASSED:")


def test_loop_gives_up_after_repeated_gh_errors() -> None:
    clock = FakeClock()
    lines: list[str] = []

    def boom() -> str:
        raise w.GhError("HTTP 502")

    src = w.Sources(head=boom, checks=lambda sha: [], has_workflows=lambda: True, clock=clock,
                    sleep=clock.sleep, out=lines.append)
    assert w.watch(src, OPTS, "o/r", interval_s=30) == w.EXIT_ERROR
    assert lines[-1].startswith("ERROR:")


def test_no_workflows_with_reviewer_flag_still_waits_for_the_reviewer() -> None:
    opts = w.Options(include_reviewer=True)
    assert decide([reviewer("queued")], elapsed=6 * MIN, opts=opts, workflows=False) is None
    verdict = decide([reviewer("completed", "success")], elapsed=6 * MIN, opts=opts, workflows=False)
    assert verdict.code == w.EXIT_PASSED and "no GitHub Actions workflows" in verdict.message


def test_progress_line_ignores_reviewer_unless_included() -> None:
    checks = w.classify([reviewer("queued")], [])
    assert w.progress_line(checks, False) == "waiting for checks to register"
    assert w.progress_line(checks, True) == "0 passed, 1 pending (HeyEddi Reviewer)"


def runners(rid: int = 7) -> dict:
    return run("HeyEddi Actions runners", run_id=0, rid=rid)


def test_external_check_alone_does_not_pass_before_actions_jobs_exist() -> None:
    """heyeddi-api-gateway#146: Actions runners passed at 03:08:17, tests and e2e started at 03:10:10."""
    early = [reviewer("queued"), runners()]
    assert decide(early, since=1 * MIN) is None
    late = decide(early, since=6 * MIN)
    assert late.code == w.EXIT_NO_CHECKS and "no GitHub Actions job" in late.message
    running = early + [run("tests", "in_progress", None, run_id=3), run("e2e-emulator", "queued", None, run_id=3)]
    assert decide(running, since=2 * MIN) is None
    done = [reviewer("queued"), runners(), run("tests", run_id=3), run("e2e-emulator", run_id=3)]
    verdict = decide(done, since=3 * MIN)
    assert verdict.code == w.EXIT_PASSED and "3 checks passed" in verdict.message


def test_external_check_alone_passes_when_repo_has_no_workflows() -> None:
    verdict = decide([runners()], workflows=False)
    assert verdict.code == w.EXIT_PASSED and "1 checks passed" in verdict.message


def test_loop_follows_the_146_timeline() -> None:
    snaps = [[reviewer(), runners()], [reviewer(), runners()],
             [reviewer(), runners(), run("tests", "in_progress", None, run_id=3)],
             [reviewer(), runners(), run("tests", run_id=3), run("e2e-emulator", run_id=3)]]
    code, lines, elapsed = loop(["abc"], snaps)
    assert code == w.EXIT_PASSED and elapsed == 90
    assert lines[-1].startswith("PASSED: 3 checks passed")
