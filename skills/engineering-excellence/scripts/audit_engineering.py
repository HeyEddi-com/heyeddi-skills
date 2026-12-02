#!/usr/bin/env python3
"""Audit codebase for KISS, YAGNI, DRY, SOLID signals; write `.heyeddi/docs/` report."""
from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path

from _heyeddi_paths import engineering_docs_dir, product_md, skill_docs_dir
from _skill_cli import emit, fail, resolve_project_root

MAX_FILE_LINES = 400
ERROR_FILE_LINES = 800
ABSTRACTION_HINTS = re.compile(
    r"(Factory|Manager|Orchestrator|Abstract|Base[A-Z]\w+Service)",
    re.MULTILINE,
)
ROUTER_HEAVY = re.compile(
    r"(async def|def)\s+\w+.*:\n(?:.*\n){8,}?(?=async def|def|@|$)",
    re.MULTILINE,
)


def _line_count(path: Path) -> int:
    try:
        return len(path.read_text(encoding="utf-8", errors="replace").splitlines())
    except OSError:
        return 0


def _scan_src(root: Path) -> list[dict]:
    findings: list[dict] = []
    src = root / "src"
    if not src.is_dir():
        return findings

    vue_files = list(src.rglob("*.vue"))
    ts_files = list(src.rglob("*.ts"))
    py_backend = list((root / "backend" / "app").rglob("*.py")) if (root / "backend").is_dir() else []

    for path in vue_files + ts_files + py_backend:
        rel = str(path.relative_to(root))
        lines = _line_count(path)
        if lines > ERROR_FILE_LINES:
            findings.append(
                {
                    "principle": "KISS",
                    "severity": "error",
                    "file": rel,
                    "message": f"File has {lines} lines (>{ERROR_FILE_LINES}): split before merge",
                }
            )
        elif lines > MAX_FILE_LINES:
            findings.append(
                {
                    "principle": "KISS",
                    "severity": "warn",
                    "file": rel,
                    "message": f"File has {lines} lines (>{MAX_FILE_LINES}): consider splitting",
                }
            )
        text = path.read_text(encoding="utf-8", errors="replace")
        if ABSTRACTION_HINTS.search(text) and "test" not in rel.lower():
            findings.append(
                {
                    "principle": "YAGNI",
                    "severity": "info",
                    "file": rel,
                    "message": "Abstraction naming detected: confirm it serves multiple call sites",
                }
            )

    router = root / "src" / "router" / "index.ts"
    if router.is_file():
        rtext = router.read_text(encoding="utf-8", errors="replace")
        if len(rtext.splitlines()) > 80:
            findings.append(
                {
                    "principle": "SOLID",
                    "severity": "warn",
                    "file": str(router.relative_to(root)),
                    "message": "Router file is large: keep routes thin; move logic to views/composables",
                }
            )

    backend_routers = list((root / "backend" / "app" / "routers").glob("*.py")) if (root / "backend").is_dir() else []
    for path in backend_routers:
        text = path.read_text(encoding="utf-8", errors="replace")
        for match in ROUTER_HEAVY.finditer(text):
            body = match.group(0)
            if "return " in body and body.count("\n") > 12:
                findings.append(
                    {
                        "principle": "SOLID",
                        "severity": "warn",
                        "file": str(path.relative_to(root)),
                        "message": "Fat route handler: prefer service layer",
                    }
                )
                break

    views = list((src / "views").glob("*.vue")) if (src / "views").is_dir() else []
    tests = list((root / "tests").rglob("*.spec.ts")) + list((root / "tests").rglob("*.spec.js"))
    test_text = "\n".join(t.read_text(errors="replace") for t in tests if t.is_file())
    for view in views:
        name = view.stem
        if name not in test_text and "placeholder" not in view.read_text(errors="replace").lower():
            findings.append(
                {
                    "principle": "Testable",
                    "severity": "info",
                    "file": str(view.relative_to(root)),
                    "message": f"No unit test reference for {name}: add smoke spec",
                }
            )

    return findings


USES = re.compile(r"^\s*(?:-\s*)?uses:\s*['\"]?([^\s'\"#]+)")
PIPE_TO_SHELL = re.compile(r"\b(?:curl|wget)\b[^\n|]*\|\s*(?:sudo\s+)?(?:ba|z)?sh\b")
RUN = re.compile(r"^(\s*(?:-\s*)?)run:\s*(.*)$")


def _run_blocks(text: str) -> list[str]:
    """Return each `run:` step body, found by indentation (no YAML dependency)."""
    lines = text.splitlines()
    blocks: list[str] = []
    for index, line in enumerate(lines):
        match = RUN.match(line)
        if not match:
            continue
        if not match.group(2).startswith(("|", ">")):
            blocks.append(match.group(2))
            continue
        body: list[str] = []
        for following in lines[index + 1 :]:
            if following.strip() and len(following) - len(following.lstrip()) <= len(match.group(1)):
                break
            body.append(following)
        blocks.append("\n".join(body))
    return blocks


def _workflow_problems(text: str) -> list[str]:
    refs = [m.group(1) for m in map(USES.match, text.splitlines()) if m]
    problems = [
        f"Action not pinned by commit SHA: {ref}"
        for ref in refs
        if not ref.startswith(("./", "docker://")) and not re.search(r"@[0-9a-f]{40}$", ref)
    ]
    if not re.search(r"^\s*permissions:", text, re.MULTILINE):
        problems.append("No permissions block: the job token keeps its default scope")
    explicit_bash = re.search(r"^\s*shell:\s*bash\s*$", text, re.MULTILINE)
    for block in _run_blocks(text):
        if not explicit_bash and "pipefail" not in block and re.search(r"(?<![|>])\|(?!\|)", block):
            problems.append("Pipe without pipefail: a failure before the pipe is ignored")
            break
    return problems


def scan_ci(root: Path) -> list[dict]:
    """Warn on CI and shell habits that hide failures or widen reach."""
    workflows = sorted((root / ".github" / "workflows").glob("*.y*ml"))
    scripts = sorted((root / "scripts").rglob("*.sh"))
    findings: list[dict] = []
    for path in workflows + scripts:
        text = path.read_text(encoding="utf-8", errors="replace")
        problems = _workflow_problems(text) if path in workflows else []
        if any(PIPE_TO_SHELL.search(line) for line in text.splitlines() if not line.lstrip().startswith("#")):
            problems.append("Downloaded script piped into a shell: download, verify, then run")
        findings += [
            {"principle": "CI", "severity": "warn", "file": str(path.relative_to(root)), "message": message}
            for message in problems
        ]
    return findings


def _check_docs(root: Path) -> list[dict]:
    issues: list[dict] = []
    eng = engineering_docs_dir(root)
    required = ("architecture.md", "reuse-catalog.md", "decisions.md")
    for name in required:
        path = eng / name
        if not path.is_file():
            issues.append(
                {
                    "principle": "Documentation",
                    "severity": "error",
                    "file": f".heyeddi/docs/engineering/{name}",
                    "message": "Missing: run init_engineering_docs.py",
                }
            )
        elif path.stat().st_size < 100:
            issues.append(
                {
                    "principle": "Documentation",
                    "severity": "warn",
                    "file": str(path.relative_to(root)),
                    "message": "Stub: expand engineering notes",
                }
            )
    return issues


def _write_report(root: Path, findings: list[dict]) -> Path:
    skill_docs_dir(root).mkdir(parents=True, exist_ok=True)
    today = date.today().isoformat()
    report = skill_docs_dir(root) / f"engineering-audit-{today}.md"
    lines = [
        f"# Engineering audit: {today}",
        "",
        "Principles: **KISS**, **YAGNI**, **DRY**, **SOLID**, **Testable**.",
        "",
        f"**Findings:** {len(findings)}",
        "",
        "| Principle | Severity | File | Note |",
        "|-----------|----------|------|------|",
    ]
    for row in findings:
        lines.append(
            f"| {row['principle']} | {row['severity']} | `{row['file']}` | {row['message']} |"
        )
    lines.extend(
        [
            "",
            "## Next steps",
            "",
            "1. Update `.heyeddi/docs/engineering/architecture.md` if modules changed",
            "2. Add reuse entries before creating new wrappers",
            "3. `append_decision.py` for non-obvious trade-offs",
            "",
        ]
    )
    report.write_text("\n".join(lines), encoding="utf-8")
    return report


def audit_engineering(root: Path, only_files: list[str] | None = None) -> dict:
    """Audit the project. With `only_files`, only errors in those files make `ok` false.

    The report and `findings` still cover the whole project; `repo_error_count` counts every error.
    """
    findings = _scan_src(root) + scan_ci(root) + _check_docs(root)
    errors = [f for f in findings if f["severity"] == "error"]
    warns = [f for f in findings if f["severity"] == "warn"]
    report = _write_report(root, findings)
    result = {
        "ok": not errors,
        "finding_count": len(findings),
        "warn_count": len(warns),
        "error_count": len(errors),
        "report": str(report.relative_to(root)),
        "findings": findings,
    }
    if only_files is not None:
        keep = {Path(name).as_posix() for name in only_files}
        blocking = [f for f in errors if Path(f["file"]).as_posix() in keep]
        result.update(
            {
                "ok": not blocking,
                "scope": "only_files",
                "only_file_count": len(keep),
                "error_count": len(blocking),
                "repo_error_count": len(errors),
                "blocking_errors": blocking,
            }
        )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Engineering excellence audit")
    parser.add_argument("--project-root", default=None)
    parser.add_argument("--check", action="store_true", help="Exit 1 on error-severity findings")
    parser.add_argument("--strict", action="store_true", help="Exit 1 on any warn+ finding")
    parser.add_argument(
        "--files",
        nargs="*",
        default=None,
        metavar="PATH",
        help="Opt-in: only error findings in these project-relative files fail --check; "
        "errors elsewhere are reported as repo_error_count",
    )
    args = parser.parse_args()
    root = resolve_project_root(args.project_root)
    result = audit_engineering(root, args.files)
    emit(json.dumps(result, indent=2))

    if args.check and not result.get("ok"):
        blocking = result.get("blocking_errors") or [f for f in result["findings"] if f["severity"] == "error"]
        preview = "; ".join(f"{f['file']}: {f['message']}" for f in blocking[:3])
        fail(f"Engineering audit failed: {len(blocking)} error(s). {preview}")
    if args.strict and result.get("warn_count", 0) > 0:
        fail(f"Engineering audit: {result['warn_count']} warning(s): see {result['report']}")


if __name__ == "__main__":
    main()
