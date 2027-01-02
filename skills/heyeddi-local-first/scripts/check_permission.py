#!/usr/bin/env python3
"""Decide whether an agent may run a command: allow, ask, or deny.

One gate for commit, push, PR, merge, release, and reads or writes against
dev / staging / prod. The policy comes from `.heyeddi/stack.json`
(see permission_policy.py). Infra writes reuse classify_command.

Exit codes with --check: 0 allow, 2 ask (show `question`, then rerun with
--approved), 1 deny (never run it, not even through a script).

A production change or a destructive one carries an `approval_id`. The yes
counts only for that exact command: --approved <approval_id>.
"""
from __future__ import annotations

import argparse
import json
import re
import shlex
import subprocess
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from classify_command import (  # noqa: E402
    ACTION_DENY,
    _basename,
    _substitutions,
    _tokenize,
    _unwrap,
    classify,
    split_segments,
    sql_writes,
    strip_inert_text,
)
from consequences import (  # noqa: E402
    approval_id,
    deletes,
    explain_sql,
    explain_write,
    is_wipe,
    question,
    scrub_sql,
    sql_deletes,
)
from permission_policy import (  # noqa: E402
    ASK,
    AUTO,
    DENY,
    _RANK,
    _env_of,
    ask_at_least,
    production_branches,
    detect_env,
    is_local_target,
    level_for,
    load_stack,
    protected_branches,
    resolve_policy,
    shell_words,
)

_REMOTE_CLIS = {"gcloud", "kubectl", "bq", "gsutil", "aws", "helm", "firebase", "firebase-tools", "gam", "pulumi"}
_REMOTE_LOCAL_SUBS = {
    "config", "auth", "components", "help", "version", "info", "topic", "cheat-sheet",
    "completion", "login", "logout", "emulators:start", "emulators:exec", "init",
}
_DB_CLIS = {"psql", "mysql", "mariadb", "mongosh", "mongo", "redis-cli", "cqlsh"}
_DUMP_CLIS = {"pg_dump", "pg_dumpall", "mysqldump", "mariadb-dump", "mongodump", "mongoexport"}
_PAYLOAD_FLAGS = {"-c", "--command", "-e", "--execute", "--eval"}
_PUBLISH = {
    ("npm", "publish"), ("pnpm", "publish"), ("yarn", "publish"), ("bun", "publish"),
    ("cargo", "publish"), ("twine", "upload"), ("gem", "push"), ("poetry", "publish"),
    ("uv", "publish"), ("flutter", "pub"), ("dart", "pub"),
}
# `v2`, `1.2.3`, `v1.0.0-rc.1`. A branch such as `42-add-login` or `v2-api` is not a tag.
_VERSION_TAG = re.compile(r"\+?(?:v\d+|v?\d+(?:\.\d+)+(?:[-+][0-9A-Za-z.+-]+)?)")
_SQL_FILE_CLIS = {"psql", "cqlsh", "mongosh", "mongo"}
_SQL_OPAQUE = re.compile(r"\\(i|ir|include|include_relative|copy|!)")
_GH_PR_READ = {"view", "list", "checks", "diff", "status", "checkout"}
_GH_RELEASE_READ = {"view", "list", "download"}


@dataclass
class Verdict:
    decision: str
    action: str = "local"
    env: str | None = None
    reason: str = "local command"
    hard_limit: bool = False
    consequences: list[str] = field(default_factory=list)
    undo: str = ""
    destructive: bool = False

    @property
    def exact(self) -> bool:
        """The yes must name this exact command: production writes, deletions, repository changes."""
        return self.destructive or self.action == "repo" or (self.action == "write" and self.env == "prod")

    def as_dict(self) -> dict[str, object]:
        return {
            "decision": self.decision,
            "action": self.action,
            "env": self.env,
            "reason": self.reason,
            "hard_limit": self.hard_limit,
            "destructive": self.destructive,
            "consequences": self.consequences,
            "undo": self.undo,
        }


def _current_branch(cwd: Path | None) -> str:
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--abbrev-ref", "HEAD"],
            cwd=str(cwd) if cwd else None,
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    return out.stdout.strip() if out.returncode == 0 else ""


_MERGE_VALUE_FLAGS = {"-R", "--repo", "-b", "--body", "-F", "--body-file", "-t", "--subject",
                      "-A", "--author-email", "--match-head-commit"}


def _pr_base(selector: str, repo: str, cwd: Path | None) -> str:
    """Target branch of a PR, or "" when gh cannot say."""
    cmd = ["gh", "pr", "view", *([selector] if selector else []), "--json", "baseRefName", "-q", ".baseRefName"]
    if repo:
        cmd += ["--repo", repo]
    try:
        out = subprocess.run(cmd, cwd=str(cwd) if cwd else None, capture_output=True, text=True, timeout=10, check=False)
    except (OSError, subprocess.SubprocessError):
        return ""
    return out.stdout.strip() if out.returncode == 0 else ""


def _merge(tokens: list[str], policy: dict, stack: dict, cwd: Path | None, moved: bool) -> Verdict:
    """`gh pr merge`: free below production once the pre-merge gate passes; production asks."""
    selector = repo = ""
    args = iter(tokens[3:])
    for word in args:
        name, sep, value = word.partition("=")
        if name in _MERGE_VALUE_FLAGS:
            value = value if sep else next(args, "")
            if name in {"-R", "--repo"}:
                repo = value
        elif not word.startswith("-") and not selector:
            selector = word
    level = level_for(policy, "merge")
    if "--admin" in tokens:
        return _asks(ask_at_least(level), "merge", None, "gh pr merge --admin skips required checks",
                     "Merges although required checks or reviews have not passed.", _REVERT)
    # After a `cd` the PR lives somewhere this gate cannot see.
    base = "" if moved else _pr_base(selector, repo, cwd)
    production = production_branches(stack) | ({"main", "master"} if repo or "://" in selector else set())
    if not base or base in production:
        reason = f"merge into production branch {base}" if base else "merge into an unknown branch (treated as production)"
        return _asks(ask_at_least(level), "merge", "prod", reason, _SHIPS, _REVERT)
    return Verdict(level, "merge", None, f"merge into {base}: run pre_merge_gate --signoff first, exit 0 required")


_SHIPS = "PROD: changes the production branch. If this repository deploys on merge, real users get it."
_REVERT = "Revert the commit with a new pull request. A migration that already ran needs its own way back."
_OLD_COMMIT = "Push the old commit back. Write its id down first: `git rev-parse origin/<branch>`."
# Actions with no prod / staging target: what happens, and the way back.
_ACTION_NOTES = {
    "commit": ("Adds a commit to the current branch.", "`git reset` before it is pushed."),
    "push": ("Publishes your commits on the remote.", "Push a revert."),
    "push_protected": ("Changes a shared branch that other people and deploys use.", "Push a revert."),
    "pr": ("Changes a pull request or a CI run that other people see.", "Edit or close it."),
    "merge": ("Adds the change to a shared branch.", _REVERT),
    "release": ("Publishes a version that people can install. Most registries never let you reuse that version number.",
                "Publish a fixed version. A published one usually cannot be taken back."),
    "read_costly": ("Reads a lot of data. It can cost money or slow the live system.", "Nothing to undo. The cost stays."),
}


def _gated(policy: dict, action: str, reason: str, env: str | None = None) -> Verdict:
    note, undo = _ACTION_NOTES.get(action, ("", ""))
    return Verdict(level_for(policy, action, env), action, env, reason, consequences=[note] if note else [], undo=undo)


def _asks(level: str, action: str, env: str | None, reason: str, note: str, undo: str, destructive: bool = False) -> Verdict:
    return Verdict(level, action, env, reason, consequences=[note], undo=undo, destructive=destructive)


def _write(policy: dict, segment: str, reason: str, found: str | None) -> Verdict:
    """An infrastructure write or deploy. `found` is None when nothing names the target."""
    env = found or "prod"
    destructive = deletes(segment)
    if env == "prod" and is_wipe(segment):
        return _hard("write", f"{reason} (removes a whole database, project or environment in prod)", env)
    level = level_for(policy, "write", env)
    if env == "prod" and destructive:
        level = ask_at_least(level)
    notes, undo = explain_write(segment, env, found is not None, reason)
    return Verdict(level, "write", env, f"{reason} ({env})", consequences=notes, undo=undo, destructive=destructive and env == "prod")


def _hard(action: str, reason: str, env: str | None = None) -> Verdict:
    return Verdict(DENY, action, env, reason, hard_limit=True)


def _enter(base: Path | None, target: str) -> Path | None:
    """The directory `cd target` or `-C target` lands in, or None when it cannot be known."""
    if target == "-" or any(c in target for c in "$`*?"):
        return None
    path = (base or Path.cwd()) / Path(target).expanduser()
    return path if path.is_dir() else None


def _tag_exists(name: str, cwd: Path | None) -> bool:
    try:
        out = subprocess.run(
            ["git", "show-ref", "--verify", "--quiet", f"refs/tags/{name}"],
            cwd=str(cwd) if cwd else None, capture_output=True, timeout=5, check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return False
    return out.returncode == 0


def _git(
    tokens: list[str], policy: dict, stack: dict, cwd: Path | None, moved: bool = False, lost: bool = False
) -> Verdict | None:
    args = [t for t in tokens[1:]]
    while args and (args[0] in {"-C", "-c"} or args[0].startswith(("--git-dir", "--work-tree"))) and len(args) > 1:
        if args[0].startswith("--"):  # another repository: its current branch is unknown here
            moved = lost = True
            args = args[1:] if "=" in args[0] else args[2:]
            continue
        if args[0] == "-C":
            entered = None if lost else _enter(cwd, args[1])
            moved, lost, cwd = True, entered is None, entered or cwd
        args = args[2:]
    if not args:
        return None
    sub, rest = args[0], args[1:]
    if sub == "commit":
        return _gated(policy, "commit", "git commit")
    if sub != "push":
        return None
    force = any(t in {"-f", "--force", "--force-with-lease", "--mirror"} or t.startswith("--force") for t in rest)
    deleting = "--delete" in rest or "-d" in rest
    positional = [t for t in rest if not t.startswith("-")]
    refspecs = positional[1:]
    if "--tags" in rest or any(
        "refs/tags/" in r or _VERSION_TAG.fullmatch(r) or (not lost and _tag_exists(r.lstrip("+"), cwd))
        for r in refspecs
    ):
        return _gated(policy, "release", "git push of a tag")
    if "--all" in rest or "--branches" in rest:
        return _asks(ask_at_least(policy["push_protected"]), "push_protected", "prod",
                     "push of every branch includes production", _SHIPS, _OLD_COMMIT)
    protected = protected_branches(stack)
    targets: list[str] = []
    unknown = False
    for ref in refspecs or ["HEAD"]:
        if ref.startswith("+"):
            force = True
            ref = ref[1:]
        dest = ref.split(":", 1)[-1]
        if ref.startswith(":"):
            deleting = True
        if dest in {"HEAD", "@"}:
            dest = "" if lost else _current_branch(cwd)
            # After `cd` or `-C`, a branch we cannot read may be production.
            unknown = unknown or (moved and dest in {"", "HEAD"})
        targets.append(dest.removeprefix("refs/heads/"))
    hits = [t for t in targets if t in protected]
    if hits and (force or deleting):
        note = (
            f"Deletes the shared branch {hits[0]}. Open pull requests and deploys that use it stop working."
            if deleting else
            f"Replaces the history of {hits[0]}. Other people's commits that are not in yours disappear from it."
        )
        return _asks(ask_at_least(policy["push_protected"]), "push_protected", "prod",
                     f"force push or delete on protected branch {hits[0]}", note, _OLD_COMMIT, destructive=True)
    if unknown:
        return _asks(ask_at_least(policy["push_protected"]), "push_protected", "prod",
                     "push from a directory whose branch cannot be read (treated as production)", _SHIPS, _OLD_COMMIT)
    if set(targets) & production_branches(stack):
        return _asks(ask_at_least(policy["push_protected"]), "push_protected", "prod",
                     "push to the production branch", _SHIPS, _OLD_COMMIT)
    if hits:
        return _gated(policy, "push_protected", f"push to protected branch {hits[0]}")
    return _gated(policy, "push", "git push to a feature branch")


_DEPLOY_NAME = re.compile(r"deploy|release|publish|promote|rollout|rollback|migrat", re.I)
_WORKFLOW_ENV = re.compile(r"(?m)^\s*environment:\s*['\"]?([\w-]+)['\"]?\s*$")


def _workflow(words: list[str], policy: dict, stack: dict, cwd: Path | None, moved: bool) -> Verdict | None:
    """A GitHub workflow that deploys is a write to where it deploys. None for any other workflow."""
    values: list[str] = []
    name = ""
    args = iter(words)
    for word in args:
        flag, sep, value = word.partition("=")
        if flag in {"-f", "-F", "--field", "--raw-field", "-r", "--ref", "-R", "--repo", "-X", "--method"}:
            value = value if sep else next(args, "")
            if flag in {"-f", "-F", "--field", "--raw-field"}:
                values.append(value.partition("=")[2])
        elif not word.startswith("-") and not name:
            name = word
    dispatch = re.search(r"/workflows/([^/]+)/dispatches", name)
    name = dispatch.group(1) if dispatch else name
    path = (cwd or Path.cwd()) / ".github" / "workflows" / Path(name or "-").name
    try:
        declared = [] if moved or not path.is_file() else _WORKFLOW_ENV.findall(path.read_text(encoding="utf-8", errors="replace"))
    except OSError:
        declared = []
    envs = {env for env in (_env_of(v, stack) for v in [name, *values, *declared]) if env}
    if not (declared or "prod" in envs or _DEPLOY_NAME.search(name)):
        return None
    found = next((env for env in ("prod", "staging", "dev") if env in envs), None)
    return _write(policy, f"workflow {name} deploy", f"GitHub workflow {name} deploys", found)


def _gh(tokens: list[str], policy: dict, stack: dict, segment: str, cwd: Path | None, moved: bool) -> Verdict | None:
    if len(tokens) < 2:
        return None
    group = tokens[1]
    sub = tokens[2] if len(tokens) > 2 else ""
    if group == "pr":
        if sub == "merge":
            return _merge(tokens, policy, stack, cwd, moved)
        if sub in _GH_PR_READ or not sub:
            return None
        return _gated(policy, "pr", f"gh pr {sub}")
    if group == "release":
        if sub in _GH_RELEASE_READ or not sub:
            return None
        return _gated(policy, "release", f"gh release {sub}")
    if group == "repo" and sub == "delete":
        return _hard("repo", "gh repo delete")
    if group == "repo" and sub in {"archive", "rename"}:
        note = ("Makes the repository read-only for everyone. Its CI and deploys stop." if sub == "archive"
                else "Changes the repository address. Links redirect, but some CI, package and webhook settings break.")
        return _asks(ASK, "repo", None, f"gh repo {sub}", note,
                     "`gh repo unarchive`." if sub == "archive" else "Rename it back.")
    if group == "workflow" and sub == "run":
        deploys = _workflow(tokens[3:], policy, stack, cwd, moved)
        if deploys:
            return deploys
    if group in {"workflow", "run"} and sub in {"run", "rerun", "cancel"}:
        return _gated(policy, "pr", f"gh {group} {sub}")
    if group == "api":
        method = "GET"
        for i, tok in enumerate(tokens):
            if tok in {"-X", "--method"} and i + 1 < len(tokens):
                method = tokens[i + 1].upper()
            elif tok.startswith(("-X", "--method=")) and len(tok) > 2:
                method = tok.split("=", 1)[-1].removeprefix("-X").upper()
        if method == "GET" and any(t in {"-f", "-F", "--field", "--raw-field", "--input"} for t in tokens):
            method = "POST"
        if method == "GET":
            return None
        if "/merge" in segment:
            return _asks(ask_at_least(level_for(policy, "merge")), "merge", "prod",
                         f"gh api {method} merge: use gh pr merge", _SHIPS, _REVERT)
        if method == "DELETE" and any(re.fullmatch(r"/?repos/[^/\s]+/[^/\s]+/?", t) for t in tokens):
            return _hard("repo", "gh api DELETE of a repository")
        if "/dispatches" in segment:
            deploys = _workflow(tokens[2:], policy, stack, cwd, moved)
            if deploys:
                return deploys
        if "/releases" in segment or "/git/refs/tags" in segment:
            return _gated(policy, "release", f"gh api {method} release")
        ref = re.search(r"/git/refs/heads/([^\s'\"?]+)", segment)
        if ref and method in {"DELETE", "PATCH"} and ref.group(1) in protected_branches(stack):
            return _asks(ask_at_least(policy["push_protected"]), "push_protected", "prod",
                         f"gh api {method} on protected branch {ref.group(1)}",
                         f"Deletes or rewrites the shared branch {ref.group(1)}.", _OLD_COMMIT, destructive=True)
        if "/git/refs" in segment and method in {"DELETE", "PATCH"}:
            return _gated(policy, "push_protected", f"gh api {method} on a git ref")
        return _gated(policy, "pr", f"gh api {method}")
    return None


def _sql_files(tokens: list[str]) -> list[str]:
    """Files named by -f / --file."""
    found: list[str] = []
    for i, word in enumerate(tokens[1:], 1):
        if word in {"-f", "--file"}:
            found.append(tokens[i + 1] if i + 1 < len(tokens) else "")
        elif word.startswith("--file="):
            found.append(word.split("=", 1)[1])
        elif word.startswith("-f") and len(word) > 2:
            found.append(word[2:])
    return found


def _file_sql(name: str, cwd: Path | None, lost: bool) -> str | None:
    """Contents of a SQL file, or None when it cannot be read or pulls in more."""
    if lost:
        return None
    path = (cwd or Path.cwd()) / Path(name).expanduser()
    try:
        if not name or not path.is_file() or path.stat().st_size > 1_000_000:
            return None
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None
    return None if _SQL_OPAQUE.search(text) else text


def _payloads(tokens: list[str]) -> list[str]:
    """Statements passed inline with -c / -e / --eval."""
    found: list[str] = []
    for i, word in enumerate(tokens[1:], 1):
        name, sep, value = word.partition("=")
        if name in _PAYLOAD_FLAGS:
            found.append(value if sep else (tokens[i + 1] if i + 1 < len(tokens) else ""))
    return found


def _remote_hint(tokens: list[str]) -> bool:
    return any(
        t.startswith(("-h", "--host", "--uri")) or "://" in t or t.startswith("$") or "_URL" in t.upper()
        for t in tokens[1:]
    )


def _dump(tokens: list[str], segment: str, policy: dict, stack: dict) -> Verdict:
    """A database dump reads everything: free locally, one question against a live server."""
    binary = _basename(tokens[0])
    env = detect_env(segment, stack)
    if is_local_target(segment, stack) or (env is None and not _remote_hint(tokens)):
        return Verdict(AUTO, "local", None, f"{binary} on a local database")
    env = env or "prod"
    return _gated(policy, "read_costly", f"{binary} reads a whole {env} database", env)


def _costly(tokens: list[str]) -> str:
    """Why a read can cost real money or load a live system, or "" when it is cheap."""
    binary = _basename(tokens[0])
    words = [t for t in tokens[1:] if not t.startswith("-")]
    flags = [t for t in tokens[1:] if t.startswith("-")]
    recursive = any(f in {"-r", "-R", "--recursive"} or f.startswith("--recursive") for f in flags)
    if binary == "bq" and words[:1] == ["query"] and not any(f.startswith("--dry_run") for f in flags):
        if not any(f.startswith("--maximum_bytes_billed") for f in flags):
            return "bq query with no --maximum_bytes_billed cap bills every byte it scans"
    if binary == "gsutil" and words[:1] in (["cp"], ["rsync"]) and (recursive or words[0] == "rsync"):
        return f"gsutil {words[0]} copies a whole bucket path"
    if binary == "gcloud" and words[:2] in (["storage", "cp"], ["storage", "rsync"]) and (recursive or words[1] == "rsync"):
        return f"gcloud storage {words[1]} copies a whole bucket path"
    if binary == "aws" and words[:2] in (["s3", "sync"], ["s3", "cp"]) and (recursive or words[1] == "sync"):
        return f"aws s3 {words[1]} copies a whole bucket path"
    return ""


def _db(
    tokens: list[str], segment: str, policy: dict, stack: dict, cwd: Path | None = None, lost: bool = False
) -> Verdict:
    binary = _basename(tokens[0])
    found = detect_env(segment, stack)
    if is_local_target(segment, stack) or (found is None and not _remote_hint(tokens)):
        return Verdict(AUTO, "local", None, f"{binary} on a local database")
    env = found or "prod"
    payloads = _payloads(tokens)
    files = _sql_files(tokens) if binary in _SQL_FILE_CLIS else []
    opaque = False
    if binary == "redis-cli":
        words = {t.lower() for t in tokens[1:]}
        writes = bool(words & {"set", "del", "flushall", "flushdb", "hset", "lpush", "rpush", "expire", "rename"})
        payloads = [" ".join(tokens[1:]).replace("del ", "delete ")]
    elif payloads or files:
        writes = any(sql_writes(p) for p in payloads)
    else:
        writes = opaque = True  # an interactive session can do anything
    statements = list(payloads)
    for name in files:
        content = _file_sql(name, cwd, lost)
        opaque = opaque or content is None
        writes = writes or content is None or sql_writes(content)
        statements.append(content or "")
    if not writes:
        return _gated(policy, "read", f"{binary} read on {env}", env)
    sql = ";".join(scrub_sql(text) for text in statements)
    if env == "prod" and is_wipe(sql):
        return _hard("write", f"{binary} statement removes a whole database on prod", env)
    destructive = env == "prod" and sql_deletes(sql)
    level = level_for(policy, "write", env)
    notes, undo = explain_sql(sql, env, found is not None, opaque)
    return Verdict(ask_at_least(level) if destructive else level, "write", env, f"{binary} write on {env}",
                   consequences=notes, undo=undo, destructive=destructive)


def _package_script(raw: list[str], cwd: Path | None, lost: bool) -> str:
    """The command behind `npm run ship` or `pnpm ship`, or "" when it is not a package script."""
    if lost or len(raw) < 2 or _basename(raw[0]) not in {"npm", "pnpm", "yarn", "bun"}:
        return ""
    named = raw[1] in {"run", "run-script"}
    if named and len(raw) < 3 or not named and _basename(raw[0]) == "npm":
        return ""
    name, rest = (raw[2], raw[3:]) if named else (raw[1], raw[2:])
    try:
        scripts = json.loads(((cwd or Path.cwd()) / "package.json").read_text(encoding="utf-8")).get("scripts")
    except (OSError, ValueError, AttributeError):
        return ""
    body = scripts.get(name) if isinstance(scripts, dict) else None
    return " ".join([body, *map(shlex.quote, (w for w in rest if w != "--"))]) if isinstance(body, str) else ""


def _segment(
    segment: str, policy: dict, stack: dict, cwd: Path | None, moved: bool = False,
    where: Path | None = None, lost: bool = False, depth: int = 0,
) -> Verdict | None:
    raw = _tokenize(segment)
    script = _package_script(raw, where, lost) if depth < 3 else ""
    if script:
        inner = check(script, cwd=where, stack=stack, depth=depth + 1)
        if inner.action != "local":
            return inner
    if len(raw) >= 2 and (_basename(raw[0]), raw[1]) in _PUBLISH:
        return _gated(policy, "release", f"{_basename(raw[0])} {raw[1]}")
    tokens = _unwrap(raw)
    if not tokens:
        return None
    binary = _basename(tokens[0])
    if binary == "git":
        return _git(tokens, policy, stack, where, moved, lost)
    if binary == "gh":
        return _gh(tokens, policy, stack, segment, cwd, moved)
    if binary in _DB_CLIS:
        return _db(tokens, segment, policy, stack, where, lost)
    if binary in _DUMP_CLIS:
        return _dump(tokens, segment, policy, stack)
    if binary == "gcloud" and "sql" in tokens and "connect" in tokens:
        return _db(["psql", *tokens[1:], "--host"], segment, policy, stack)
    infra = classify(segment, cwd=cwd)
    if infra.action == ACTION_DENY:
        return _write(policy, segment, infra.reason, detect_env(segment, stack))
    if binary in _REMOTE_CLIS:
        sub = next((t for t in tokens[1:] if not t.startswith("-")), "")
        if sub in _REMOTE_LOCAL_SUBS or binary == "terraform":
            return None
        env = detect_env(segment, stack) or "prod"
        cost = _costly(tokens)
        if cost:
            return _gated(policy, "read_costly", f"{cost} ({env})", env)
        return _gated(policy, "read", f"{binary} read ({env})", env)
    return None


def check(command: str, cwd: Path | None = None, stack: dict | None = None, depth: int = 0) -> Verdict:
    stack = stack if stack is not None else load_stack(cwd)
    policy = resolve_policy(stack)
    worst = Verdict(AUTO)
    asked: list[Verdict] = []
    command = strip_inert_text(command)
    for piece in [command, *_substitutions(command)]:
        moved, lost, where = False, False, cwd
        for segment in split_segments(piece):
            first = segment.split()[:1]
            if first in (["cd"], ["pushd"], ["popd"]):
                words = shell_words(segment) or []
                # With `||` the `cd` may be skipped, so where later commands run is unknown.
                known = first != ["popd"] and len(words) == 2 and not lost and "||" not in piece
                entered = _enter(where, words[1]) if known else None
                moved, lost, where = True, entered is None, entered or where
            verdict = _segment(segment, policy, stack, cwd, moved, where, lost, depth)
            if verdict is None:
                continue
            if verdict.decision == DENY:
                return verdict
            if verdict.decision == ASK:
                asked.append(verdict)
            # Between two questions, the one with more at stake names the verdict.
            stake = (_RANK[verdict.decision], verdict.destructive, verdict.exact)
            if worst.action == "local" or stake > (_RANK[worst.decision], worst.destructive, worst.exact):
                worst = verdict
    if len(asked) > 1:
        notes = dict.fromkeys(note for verdict in asked for note in verdict.consequences)
        undos = dict.fromkeys(verdict.undo for verdict in asked if verdict.undo)
        worst = replace(worst, consequences=list(notes), undo=" ".join(undos))
    return worst


_NEXT = {
    AUTO: "Run it. No question needed.",
    ASK: "Ask the user once, then rerun with --approved and continue. Batch this question with any other open question.",
    "exact": "Show the user `question` word for word, on its own, with the host's question tool when it has one. "
             "On a clear yes in this turn, rerun with --approved <approval_id>, then run that exact command once. "
             "A changed command needs a new yes.",
    DENY: "Do not run it, not through bash -c, a script, or an API. Hand the step to the user and keep working on the rest.",
}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Agent permission gate (allow / ask / deny)")
    parser.add_argument("--command", required=True)
    parser.add_argument("--cwd", default="")
    parser.add_argument(
        "--approved", nargs="?", const="", default=None, metavar="APPROVAL_ID",
        help="The user said yes in the current turn. A production or destructive command needs its approval_id",
    )
    parser.add_argument("--check", action="store_true", help="Exit 0 allow, 2 ask, 1 deny")
    args = parser.parse_args(argv)
    cwd = Path(args.cwd).resolve() if args.cwd else Path.cwd()
    verdict = check(args.command, cwd=cwd)
    token = approval_id(args.command, cwd)
    exact = verdict.decision == ASK and verdict.exact
    if verdict.decision == ASK and args.approved is not None:
        if not exact or args.approved == token:
            verdict.decision = AUTO
            verdict.reason += " (approved by the user)"
        else:
            verdict.reason += "; --approved needs the approval_id of this exact command"
    payload = verdict.as_dict()
    payload["policy"] = resolve_policy(load_stack(cwd))["preset"]
    payload["next"] = _NEXT["exact" if verdict.decision == ASK and exact else verdict.decision]
    if verdict.decision == ASK:
        payload["question"] = question(args.command, verdict.consequences, verdict.undo, verdict.destructive)
        if exact:
            payload["approval_id"] = token
    json.dump(payload, sys.stdout, indent=2)
    sys.stdout.write("\n")
    if not args.check:
        return 0
    return {AUTO: 0, ASK: 2, DENY: 1}[verdict.decision]


if __name__ == "__main__":
    raise SystemExit(main())
