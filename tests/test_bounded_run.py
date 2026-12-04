"""bounded_run really ends, kills what it started, and returns the result."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

from _skill_loader import load_skill_script

SCRIPT = Path(__file__).resolve().parents[1] / "skills/heyeddi/scripts/bounded_run.py"


def _mod():
    return load_skill_script("heyeddi", "bounded_run")


def _py(code: str) -> list[str]:
    return [sys.executable, "-c", code]


def test_passed_has_no_log_tail() -> None:
    result = _mod().run(_py("print('ok')"), timeout_s=30, name="t")
    assert result["outcome"] == "passed" and result["exit_code"] == 0
    assert "log_tail" not in result and Path(result["log_path"]).read_text().strip() == "ok"


def test_failed_returns_the_exit_code_and_output() -> None:
    result = _mod().run(_py("import sys; print('boom: 3 failed'); sys.exit(4)"), timeout_s=30, name="t")
    assert result["outcome"] == "failed" and result["exit_code"] == 4
    assert "boom: 3 failed" in result["log_tail"] and "3 tries" in result["next"]


def test_stderr_is_in_the_log() -> None:
    result = _mod().run(_py("import sys; sys.stderr.write('bad thing\\n'); sys.exit(1)"), timeout_s=30, name="t")
    assert "bad thing" in result["log_tail"]


def test_timeout_kills_the_command_and_its_children(tmp_path: Path) -> None:
    pid_file = tmp_path / "child.pid"
    code = (
        "import subprocess,sys,time\n"
        f"p=subprocess.Popen([sys.executable,'-c','import time; time.sleep(120)'])\n"
        f"open({str(pid_file)!r},'w').write(str(p.pid)); print('started', flush=True)\n"
        "time.sleep(120)\n"
    )
    start = time.monotonic()
    result = _mod().run(_py(code), timeout_s=2, name="t")
    assert result["outcome"] == "timeout" and result["exit_code"] is None
    assert time.monotonic() - start < 20
    assert "started" in result["log_tail"]
    child = int(pid_file.read_text())
    time.sleep(0.5)
    try:
        os.kill(child, 0)
        alive = True
    except ProcessLookupError:
        alive = False
    assert not alive, "the child process outlived the deadline"


def test_missing_command_is_an_error() -> None:
    result = _mod().run(["definitely-not-a-command-xyz"], timeout_s=5, name="t")
    assert result["outcome"] == "error" and "detail" in result


def test_cli_exit_codes_and_json() -> None:
    for code, want in (("pass", 0), ("import sys; sys.exit(1)", 1)):
        cmd = [sys.executable, str(SCRIPT), "--timeout", "30", "--", sys.executable, "-c", code if code != "pass" else "pass"]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        assert proc.returncode == want, proc.stderr
        assert json.loads(proc.stdout)["outcome"] in {"passed", "failed"}
    slow = subprocess.run(
        [sys.executable, str(SCRIPT), "--timeout", "1", "--", sys.executable, "-c", "import time; time.sleep(60)"],
        capture_output=True, text=True,
    )
    assert slow.returncode == 2 and json.loads(slow.stdout)["outcome"] == "timeout"


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def test_a_child_that_ignores_sigterm_is_killed_after_the_leader_exits(tmp_path: Path) -> None:
    pid_file = tmp_path / "stubborn.pid"
    child = "import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); time.sleep(120)"
    leader = (
        "import subprocess,sys,time,signal\n"
        f"p=subprocess.Popen([sys.executable,'-c',{child!r}])\n"
        f"open({str(pid_file)!r},'w').write(str(p.pid))\n"
        "signal.signal(signal.SIGTERM, lambda *a: sys.exit(0))\n"
        "time.sleep(120)\n"
    )
    result = _mod().run(_py(leader), timeout_s=2, name="t")
    assert result["outcome"] == "timeout"
    pid = int(pid_file.read_text())
    time.sleep(0.5)
    assert not _alive(pid), "a child that ignores SIGTERM outlived the deadline"


def test_interrupting_bounded_run_kills_the_command(tmp_path: Path) -> None:
    import signal as sig

    pid_file = tmp_path / "job.pid"
    job = f"import os,time; open({str(pid_file)!r},'w').write(str(os.getpid())); time.sleep(120)"
    proc = subprocess.Popen([sys.executable, str(SCRIPT), "--timeout", "100", "--", sys.executable, "-c", job])
    for _ in range(100):
        if pid_file.exists() and pid_file.read_text():
            break
        time.sleep(0.1)
    pid = int(pid_file.read_text())
    proc.send_signal(sig.SIGTERM)
    proc.wait(timeout=15)
    time.sleep(0.5)
    assert not _alive(pid), "the job outlived bounded_run"
