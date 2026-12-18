#!/usr/bin/env python3
"""Run one long command with a deadline and hand back the result.

A test suite, an audit, the gate, or a render can run for many minutes. Run this in the
background: it ends at the deadline, kills the whole process group, and prints one JSON
result, so the agent reads what happened instead of waiting on a silent process.

  passed   exit 0  the command exited 0
  failed   exit 1  the command exited non-zero: exit_code and the tail of its output
  timeout  exit 2  the deadline passed: the process group was killed, tail of its output
  error    exit 3  the command could not start

Usage: bounded_run.py [--timeout SECONDS] [--name LABEL] -- <command> [args...]
The full output is in `log_path`.
"""
from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Any

EXIT = {"passed": 0, "failed": 1, "timeout": 2, "error": 3}
DEFAULT_TIMEOUT_S = 1800
TAIL_LINES = 60
TAIL_CHARS = 4000
KILL_GRACE_S = 5

NEXT = {
    "passed": "Go on.",
    "failed": "Read log_tail, fix the cause, and run it again. Stop after 3 tries on the same failure and report it under Needs you.",
    "timeout": "The command passed the deadline and was killed. Read log_tail for where it stuck. Rerun once with a longer --timeout only if the log shows progress; otherwise report it under Needs you.",
    "error": "The command could not start. Check the command and that its tool is installed.",
}


def _tail(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
    return "\n".join(text.splitlines()[-TAIL_LINES:])[-TAIL_CHARS:]


def _group_alive(pgid: int) -> bool:
    try:
        os.killpg(pgid, 0)
    except ProcessLookupError:
        return False
    return True


def _stop(proc: subprocess.Popen) -> None:
    """End the whole process group, not only its leader.

    A shell or npm exits on SIGTERM and leaves children that may ignore it, so the wait is on the
    group: whatever is still alive after the grace period gets SIGKILL.
    """
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    deadline = time.monotonic() + KILL_GRACE_S
    while time.monotonic() < deadline:
        proc.poll()  # reap the leader so it does not count as alive
        if not _group_alive(proc.pid):
            return
        time.sleep(0.1)
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    proc.wait()


def _terminate(signum: int, frame: object) -> None:
    raise SystemExit(128 + signum)


def run(cmd: list[str], *, timeout_s: int, name: str, cwd: str | None = None) -> dict[str, Any]:
    log = Path(tempfile.mkdtemp(prefix="heyeddi-run-")) / f"{name}.log"
    start = time.monotonic()
    result: dict[str, Any] = {"name": name, "command": cmd, "log_path": str(log)}
    try:
        with log.open("wb") as out:
            proc = subprocess.Popen(
                cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=out, stderr=subprocess.STDOUT, start_new_session=True
            )
            try:
                code = proc.wait(timeout=timeout_s)
                outcome = "passed" if code == 0 else "failed"
            except subprocess.TimeoutExpired:
                _stop(proc)
                code, outcome = None, "timeout"
            except BaseException:
                # Interrupted (Ctrl+C, or SIGTERM turned into SystemExit): leave nothing running.
                _stop(proc)
                raise
    except (FileNotFoundError, PermissionError, OSError) as exc:
        result.update(outcome="error", exit_code=None, detail=str(exc))
    else:
        result.update(outcome=outcome, exit_code=code)
    result["duration_seconds"] = int(time.monotonic() - start)
    if result["outcome"] != "passed":
        result["log_tail"] = _tail(log)
    result["next"] = NEXT[result["outcome"]]
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a command with a deadline and return the result")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_S, help="Seconds (default 1800)")
    parser.add_argument("--name", default="job", help="Label for the log file")
    parser.add_argument("--cwd", default=None)
    parser.add_argument("command", nargs=argparse.REMAINDER, help="-- <command> [args...]")
    args = parser.parse_args()
    signal.signal(signal.SIGTERM, _terminate)
    cmd = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not cmd:
        parser.error("give a command after --")
    result = run(cmd, timeout_s=args.timeout, name=args.name, cwd=args.cwd)
    print(json.dumps(result, indent=2))
    raise SystemExit(EXIT[result["outcome"]])


if __name__ == "__main__":
    main()
