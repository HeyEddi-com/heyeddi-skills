#!/usr/bin/env python3
"""Wait for a PR's CI checks and report the first failure as soon as it happens.

Replaces `gh pr checks <N> --watch`, which waits for every check (a queued
external reviewer can hold it for half an hour, hiding a failed job) and exits 0
with "no checks reported" when run right after a push.

Exit codes (the last line printed always starts with the same word):
  0 PASSED    every check on the PR head passed
  1 FAILED    a check failed, was cancelled, or timed out (printed at once)
  2 ERROR     gh failed or the PR could not be resolved
  3 TIMEOUT   checks still running after --timeout-min
  4 NO_CHECKS no check appeared for the PR head within --no-checks-min
  5 REVIEWER  only HeyEddi Reviewer is still pending after --reviewer-timeout-min

Stdlib plus the `gh` CLI. Run it in the background; never pipe it through tail
or grep, the final line is the result.
"""
from __future__ import annotations

import argparse
import functools
import json
import re
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass, field
from typing import Callable, Iterable

EXIT_PASSED, EXIT_FAILED, EXIT_ERROR, EXIT_TIMEOUT, EXIT_NO_CHECKS, EXIT_REVIEWER = 0, 1, 2, 3, 4, 5

REVIEWER_RE = re.compile(r"^heyeddi reviewer\b", re.I)
FAILED_CONCLUSIONS = {"failure", "cancelled", "timed_out", "action_required", "startup_failure", "stale"}
PASSED_CONCLUSIONS = {"success", "neutral", "skipped"}
FAILED_STATUSES = {"failure", "error"}
RUN_ID_RE = re.compile(r"/actions/runs/(\d+)")
MAX_GH_ERRORS = 5
ACTIONS_APP = "github-actions"


@dataclass(frozen=True)
class Check:
    name: str
    state: str  # passed | failed | pending
    detail: str  # conclusion or raw status
    url: str = ""
    app: str = ""  # GitHub App slug for check runs, "" for commit statuses

    @property
    def is_reviewer(self) -> bool:
        return bool(REVIEWER_RE.match(self.name))

    @property
    def run_id(self) -> str | None:
        match = RUN_ID_RE.search(self.url or "")
        return match.group(1) if match else None


@dataclass(frozen=True)
class Verdict:
    code: int
    label: str
    message: str
    failed: tuple[Check, ...] = ()


@dataclass
class Options:
    include_reviewer: bool = False
    timeout_s: float = 30 * 60
    reviewer_timeout_s: float = 20 * 60
    no_checks_s: float = 5 * 60


def check_from_run(run: dict) -> Check:
    name = str(run.get("name") or "?")
    status = str(run.get("status") or "").lower()
    conclusion = str(run.get("conclusion") or "").lower()
    url = str(run.get("details_url") or run.get("html_url") or "")
    app = str((run.get("app") or {}).get("slug") or "")
    if status != "completed":
        return Check(name, "pending", status or "queued", url, app)
    if conclusion in FAILED_CONCLUSIONS:
        return Check(name, "failed", conclusion, url, app)
    if conclusion in PASSED_CONCLUSIONS:
        return Check(name, "passed", conclusion, url, app)
    return Check(name, "pending", conclusion or "completed", url, app)


def check_from_status(status: dict) -> Check:
    name = str(status.get("context") or "?")
    state = str(status.get("state") or "").lower()
    url = str(status.get("target_url") or "")
    if state in FAILED_STATUSES:
        return Check(name, "failed", state, url)
    if state == "success":
        return Check(name, "passed", state, url)
    return Check(name, "pending", state or "pending", url)


def latest_runs(runs: Iterable[dict]) -> list[dict]:
    """Keep the newest run per check name (a rerun replaces the old result)."""
    newest: dict[str, dict] = {}
    for run in runs:
        if not isinstance(run, dict):
            continue
        name = str(run.get("name") or "?")
        if name not in newest or int(run.get("id") or 0) > int(newest[name].get("id") or 0):
            newest[name] = run
    return list(newest.values())


def classify(runs: Iterable[dict], statuses: Iterable[dict]) -> list[Check]:
    checks = [check_from_run(run) for run in latest_runs(runs)]
    checks += [check_from_status(s) for s in statuses if isinstance(s, dict)]
    return sorted(checks, key=lambda c: c.name.lower())


def _names(checks: Iterable[Check]) -> str:
    return ", ".join(c.name for c in checks)


def decide(
    checks: list[Check],
    *,
    elapsed_s: float,
    since_head_s: float,
    opts: Options,
    has_workflows: Callable[[], bool] = lambda: True,
) -> Verdict | None:
    """The final verdict, or None to keep waiting. Pure: no I/O except has_workflows()."""
    reviewer = next((c for c in checks if c.is_reviewer), None)
    others = [c for c in checks if not c.is_reviewer]
    watched = others + ([reviewer] if opts.include_reviewer and reviewer else [])

    failed = tuple(c for c in watched if c.state == "failed")
    if failed:
        return Verdict(EXIT_FAILED, "FAILED", f"{_names(failed)} failed", failed)

    pending = [c for c in others if c.state == "pending"]
    if pending:
        if elapsed_s >= opts.timeout_s:
            minutes = round(elapsed_s / 60)
            return Verdict(EXIT_TIMEOUT, "TIMEOUT", f"still running after {minutes} min: {_names(pending)}")
        return None

    # External checks (e.g. "HeyEddi Actions runners") can finish before GitHub Actions creates
    # its jobs. With workflows in the repo, nothing passes until an Actions job exists.
    has_actions_job = any(c.app == ACTIONS_APP for c in others)
    if not others or (not has_actions_job and has_workflows()):
        if since_head_s < opts.no_checks_s:
            return None
        if has_workflows():
            minutes = round(opts.no_checks_s / 60)
            what = "no GitHub Actions job" if others else "no checks"
            return Verdict(
                EXIT_NO_CHECKS,
                "NO_CHECKS",
                f"{what} appeared for the PR head within {minutes} min. Is the commit pushed, and do the "
                "workflows run for this branch? See `gh run list --commit <sha>`",
            )
        passed = "no checks reported and the repo has no GitHub Actions workflows"
    else:
        passed = f"{len(others)} checks passed"

    if not opts.include_reviewer:
        note = f" (HeyEddi Reviewer {reviewer.detail}, not waited for)" if reviewer and reviewer.state != "passed" else ""
        return Verdict(EXIT_PASSED, "PASSED", passed + note)
    if reviewer and reviewer.state == "passed":
        if reviewer.detail == "skipped":
            return Verdict(
                EXIT_FAILED,
                "FAILED",
                "HeyEddi Reviewer skipped the latest commit: comment `/heyeddi review` on the PR, then wait again",
                (reviewer,),
            )
        return Verdict(EXIT_PASSED, "PASSED", f"{passed} and HeyEddi Reviewer passed")
    if elapsed_s >= opts.reviewer_timeout_s:
        state = reviewer.detail if reviewer else "not reported"
        return Verdict(
            EXIT_REVIEWER,
            "REVIEWER_TIMEOUT",
            f"{passed}; HeyEddi Reviewer is the only pending check ({state}) after {round(elapsed_s / 60)} min",
        )
    return None


def failure_lines(verdict: Verdict, repo: str) -> list[str]:
    lines = []
    for check in verdict.failed:
        lines.append(f"  {check.name}: {check.detail}  {check.url}".rstrip())
        if check.run_id:
            lines.append(f"    gh run view {check.run_id} -R {repo} --log-failed")
    return lines


def progress_line(checks: list[Check], include_reviewer: bool) -> str:
    counts = {"passed": 0, "failed": 0, "pending": 0}
    for check in checks:
        if include_reviewer or not check.is_reviewer:
            counts[check.state] += 1
    if not any(counts.values()):
        return "waiting for checks to register"
    pending = [c.name for c in checks if c.state == "pending" and (include_reviewer or not c.is_reviewer)]
    tail = f" ({', '.join(pending[:6])}{', ...' if len(pending) > 6 else ''})" if pending else ""
    return f"{counts['passed']} passed, {counts['pending']} pending{tail}"


# ---------------------------------------------------------------- gh access


class GhError(RuntimeError):
    pass


def gh(args: list[str], timeout: int = 60) -> str:
    exe = shutil.which("gh")
    if not exe:
        raise GhError("gh CLI not found on PATH")
    try:
        result = subprocess.run([exe, *args], capture_output=True, text=True, timeout=timeout, shell=False)
    except subprocess.TimeoutExpired as exc:
        raise GhError(f"gh {' '.join(args[:3])} timed out") from exc
    if result.returncode != 0:
        raise GhError((result.stderr or result.stdout or f"gh exit {result.returncode}").strip()[:300])
    return result.stdout


def gh_json_lines(args: list[str]) -> list[dict]:
    return [json.loads(line) for line in gh(args).splitlines() if line.strip()]


def resolve_repo(repo: str | None) -> str:
    if repo:
        return repo
    return gh(["repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"]).strip()


def resolve_pr(pr: int | None, repo: str) -> dict:
    args = ["pr", "view"] + ([str(pr)] if pr else []) + ["-R", repo, "--json", "number,headRefOid,headRefName,url"]
    return json.loads(gh(args))


def local_head(branch: str) -> str | None:
    """Local HEAD when the current branch is the PR branch (catches a push the API has not seen yet)."""
    git = shutil.which("git")
    if not git:
        return None
    try:
        current = subprocess.run([git, "branch", "--show-current"], capture_output=True, text=True, timeout=10)
        if current.returncode != 0 or current.stdout.strip() != branch:
            return None
        head = subprocess.run([git, "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return head.stdout.strip() if head.returncode == 0 else None


def fetch_checks(repo: str, sha: str) -> list[Check]:
    runs = gh_json_lines(
        ["api", "--paginate", f"repos/{repo}/commits/{sha}/check-runs?per_page=100", "--jq", ".check_runs[]"]
    )
    statuses = gh_json_lines(["api", f"repos/{repo}/commits/{sha}/status", "--jq", ".statuses[]"])
    return classify(runs, statuses)


def repo_has_workflows(repo: str) -> bool:
    try:
        out = gh(["api", f"repos/{repo}/actions/workflows", "--jq", '[.workflows[] | select(.state == "active")] | length'])
        return int(out.strip() or "0") > 0
    except (GhError, ValueError):
        return True  # unknown: never turn zero checks into a pass


# ---------------------------------------------------------------- loop


@dataclass
class Sources:
    """Everything the loop reads from the outside, swappable in tests."""

    head: Callable[[], str]
    checks: Callable[[str], list[Check]]
    has_workflows: Callable[[], bool]
    clock: Callable[[], float] = time.monotonic
    sleep: Callable[[float], None] = time.sleep
    out: Callable[[str], None] = field(default=lambda line: print(line, flush=True))


def watch(src: Sources, opts: Options, repo: str, interval_s: float = 25) -> int:
    start = src.clock()
    sha = ""
    head_since = start
    last_line = ""
    errors = 0
    while True:
        now = src.clock()
        try:
            new_sha = src.head()
            checks = src.checks(new_sha) if new_sha else []
            errors = 0
        except (GhError, json.JSONDecodeError) as exc:
            errors += 1
            src.out(f"gh error ({errors}/{MAX_GH_ERRORS}): {exc}")
            if errors >= MAX_GH_ERRORS:
                src.out(f"ERROR: gh failed {errors} times in a row: {exc}")
                return EXIT_ERROR
            src.sleep(interval_s)
            continue
        if new_sha != sha:
            if sha:
                src.out(f"PR head moved to {new_sha[:12]}; following it")
            sha, head_since = new_sha, now
        verdict = decide(
            checks,
            elapsed_s=now - start,
            since_head_s=now - head_since,
            opts=opts,
            has_workflows=src.has_workflows,
        )
        line = progress_line(checks, opts.include_reviewer)
        if line != last_line and verdict is None:
            src.out(f"[{_clock(now - start)}] {sha[:12] or '(head)'}: {line}")
            last_line = line
        if verdict is not None:
            for extra in failure_lines(verdict, repo):
                src.out(extra)
            src.out(f"{verdict.label}: {verdict.message} [{sha[:12]}]")
            return verdict.code
        src.sleep(interval_s)


def _clock(seconds: float) -> str:
    minutes, secs = divmod(int(seconds), 60)
    return f"{minutes:02d}:{secs:02d}"


def build_head(pr: int | None, repo: str, out: Callable[[str], None]) -> Callable[[], str]:
    """PR head SHA, held back while the local branch is ahead of what GitHub reports."""
    warned: set[str] = set()

    def head() -> str:
        info = resolve_pr(pr, repo)
        remote = str(info.get("headRefOid") or "")
        local = local_head(str(info.get("headRefName") or ""))
        if local and local != remote:
            if local not in warned:
                out(f"local HEAD {local[:12]} is not the PR head {remote[:12]} yet; waiting for the push to land")
                warned.add(local)
            return ""
        return remote

    return head


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Wait for PR checks; exit on the first failure")
    parser.add_argument("--pr", type=int, default=None, help="PR number (default: the current branch's PR)")
    parser.add_argument("--repo", default=None, help="owner/name (default: the current repo)")
    parser.add_argument("--timeout-min", type=float, default=30)
    parser.add_argument("--reviewer-timeout-min", type=float, default=20)
    parser.add_argument("--no-checks-min", type=float, default=5, help="give up when no check appears this long")
    parser.add_argument("--include-reviewer", action="store_true", help="also wait for HeyEddi Reviewer")
    parser.add_argument("--interval-sec", type=float, default=25)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    out: Callable[[str], None] = lambda line: print(line, flush=True)  # noqa: E731
    try:
        repo = resolve_repo(args.repo)
        info = resolve_pr(args.pr, repo)
    except (GhError, json.JSONDecodeError) as exc:
        out(f"ERROR: could not resolve the PR: {exc}")
        return EXIT_ERROR
    pr = int(info["number"])
    out(f"watching {info.get('url') or f'{repo}#{pr}'} (first failure exits 1)")
    opts = Options(
        include_reviewer=args.include_reviewer,
        timeout_s=args.timeout_min * 60,
        reviewer_timeout_s=args.reviewer_timeout_min * 60,
        no_checks_s=args.no_checks_min * 60,
    )
    src = Sources(
        head=build_head(pr, repo, out),
        checks=lambda sha: fetch_checks(repo, sha),
        has_workflows=functools.cache(lambda: repo_has_workflows(repo)),
        out=out,
    )
    return watch(src, opts, repo, interval_s=args.interval_sec)


if __name__ == "__main__":
    sys.exit(main())
