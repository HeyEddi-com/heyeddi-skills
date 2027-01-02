"""What a gated command does to people and data, and how to take it back.

The gate shows this text to the user before it asks. Each rule is a pattern on
the command, what happens, and the way back. The first rule that matches wins.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from classify_command import _SQL_LITERAL, _tokenize

# Loses data: the user sees a stronger warning. The command form reads `_verbs(...)`, the SQL form reads statements.
_DELETES = re.compile(r"\b(destroy|delete(_\w+)?|drop|truncate|rm|rb|terminate(_\w+)?|uninstall|purge|remove)\b", re.I)
_SQL_DELETES = re.compile(
    r"\b(delete|deleteOne|deleteMany|drop|dropIndex(es)?|truncate|remove|flushall|flushdb|findOneAndDelete)\b", re.I
)
# Takes out a whole database, project or environment. No yes in chat lifts these.
_WIPE = re.compile(
    r"\bdrop\s+(database|schema)\b|\bdropDatabase\s*\(|\bflushall\b"
    r"|\bgcloud\b.*\bprojects\b.*\bdelete\b"
    r"|\bgcloud\b.*\b(sql|spanner|firestore|alloydb)\b.*\b(instances|databases|clusters)\b.*\bdelete\b"
    r"|\baws\b.*\bdelete-(db-instance|db-cluster|global-cluster)\b"
    r"|\bfirestore:delete\b.*--all-collections",
    re.I | re.S,
)
_TEAR_DOWN = re.compile(r"\b(terraform|tofu|pulumi)\b.*\s-{0,2}destroy\b", re.I | re.S)
_ONE_TARGET = re.compile(r"\s--?target\b", re.I)
_EVERY_ROW = re.compile(r"^\s*(update|delete)\b(?![\s\S]*\bwhere\b)", re.I)
_BACKUP = "Only from a backup. Check that a recent one exists before you say yes."

_RULES: tuple[tuple[str, str, str], ...] = (
    (r"\b(terraform|tofu|pulumi)\b.*\bdestroy\b",
     "Deletes the live resources it targets, and everything that depends on them.",
     "Apply the code again to create them. Data they held needs a backup."),
    (r"\b(terraform|tofu|pulumi)\b.*\b(apply|up)\b",
     "Changes live infrastructure to match the code. A resource marked replace is deleted and created again.",
     "Apply the previous version of the code. Data in a deleted or replaced resource needs a backup."),
    (r"\b(terraform|tofu|pulumi)\b",
     "Changes the saved infrastructure state, so the next apply may create or delete real resources.",
     "Restore the previous state version from the backend."),
    (r"\b(rollback|rollout undo)\b",
     "Puts an older version in front of real users. A newer database schema may not fit it.",
     "Deploy the newer version again."),
    (r"\b(secrets?|config:set|config:unset|env)\b.*\b(put|set|unset|add|rm|delete|import|bulk|update|create)\b|\bconfig:(un)?set\b",
     "Changes a live secret or setting. A wrong value can stop the app, and some platforms restart it at once.",
     "Set the previous value again. Save it first: most platforms do not show it later."),
    (r"\b(iam|add_iam_policy_binding|remove_iam_policy_binding|set_iam_policy|gam|gam7|gamadv)\b",
     "Changes who can access what. People or services may lose access, or gain too much.",
     "Apply the previous policy again. Save the current one first."),
    (r"\b(supabase db push|migrations? apply)\b",
     "Changes the live database schema. The running app may fail on the new one.",
     "Write a reverse migration. Dropped columns or tables need a backup."),
    (r"\b(s3|storage|gsutil|r2|kv)\b.*\b(rm|rb|mv|delete|rsync|sync)\b",
     "Deletes or moves live files. Links to them stop working.",
     "Only when the bucket keeps old versions. Check versioning first."),
    (r"\b(s3|storage|gsutil|r2|kv)\b.*\b(cp|put|mb)\b",
     "Writes live files and replaces any with the same name.",
     "Upload the previous file again. Save it first if the bucket keeps no versions."),
    (r"\b(delete|destroy|uninstall|terminate|remove|rm|purge)\b|\b\w+:(delete|destroy|disable)\b|\b(delete|terminate)_\w+",
     "Deletes a live resource. Whatever depends on it stops working.",
     "Create it again from code. Data it held needs a backup."),
    (r"\b(restart|scale|stop|start|suspend|resume|ps:restart|ps:scale)\b",
     "Restarts or resizes a live service. Requests in progress may fail.",
     "Set the previous size or state again."),
    (r"\bupdate_traffic\b|\bpromote\b",
     "Moves real users to another version as soon as it finishes.",
     "Send traffic back to the previous version."),
    (r"\b(triggers|jobs|workflows?|dispatches|builds)\b",
     "Starts a pipeline or job that changes the live system. It keeps running after this command ends.",
     "Cancel the run if it has not finished, then deploy the previous version."),
    (r"\b(kubectl|helm)\b",
     "Changes the live cluster. Pods may restart with the new settings.",
     "`kubectl rollout undo` or `helm rollback` to the previous revision."),
    (r"\b(deploy|publish|up|vercel|vc|netlify|ntl)\b",
     "Puts a new version in front of real users as soon as it finishes.",
     "Deploy the previous version, or send traffic back to it."),
    (r"\bbq\b", "Changes live BigQuery data.", "BigQuery time travel keeps the last 7 days by default."),
)
_COMPILED = tuple((re.compile(pattern, re.I | re.S), what, undo) for pattern, what, undo in _RULES)


def _verbs(segment: str) -> str:
    """The command without paths, and with hyphenated names joined, so `remove-bg` is not `remove`."""
    words = [word for part in _tokenize(segment) for word in part.split()]
    return " ".join(re.sub(r"(?<=\w)-(?=\w)", "_", word) for word in words if "/" not in word)


def deletes(segment: str) -> bool:
    return bool(_DELETES.search(_verbs(segment)))


def sql_deletes(sql: str) -> bool:
    return bool(_SQL_DELETES.search(sql))


def is_wipe(text: str) -> bool:
    """`text` is a shell command or a SQL statement. Shell quotes do not change the answer."""
    words = " ".join(" ".join(_tokenize(text)).split())
    return bool(_WIPE.search(words) or (_TEAR_DOWN.search(words) and not _ONE_TARGET.search(words)))


def scrub_sql(text: str) -> str:
    """SQL without string values and comments, so a word inside a value is not a statement."""
    return _SQL_LITERAL.sub(" ", text)


def explain_write(segment: str, env: str, named: bool, reason: str) -> tuple[list[str], str]:
    """(consequences, way back) of an infrastructure or deploy command."""
    what, undo = "Changes a live system.", "No automatic way back is known. Write one down before you say yes."
    verbs = _verbs(segment)
    for pattern, text, back in _COMPILED:
        if pattern.search(verbs):
            what, undo = text, back
            break
    lines = [f"{env.upper()}: {what}"]
    if "script" in reason:
        lines.append("The change is inside a script. Ask to see the lines that touch the live system.")
    if not named:
        lines.append("The command names no environment, so it may be production.")
    return lines, undo


def explain_sql(sql: str, env: str, named: bool, opaque: bool) -> tuple[list[str], str]:
    """(consequences, way back) of a database write. `sql` has its string values removed."""
    lines: list[str] = []
    if opaque:
        lines.append(f"{env.upper()}: opens a session or file the gate cannot read, which can change or delete anything.")
    elif sql_deletes(sql):
        lines.append(f"{env.upper()}: deletes rows, tables or keys from the live database.")
    else:
        lines.append(f"{env.upper()}: changes rows or structure in the live database.")
    if any(_EVERY_ROW.search(statement) for statement in sql.split(";")):
        lines.append("A statement has no WHERE, so it changes every row in the table.")
    if not named:
        lines.append("The command names no environment, so it may be production.")
    return lines, _BACKUP


def approval_id(command: str, cwd: Path | None) -> str:
    """Ties a yes to one exact command in one folder."""
    return hashlib.sha256(json.dumps([command.strip(), str(cwd or "")]).encode()).hexdigest()[:12]


def _redact(command: str) -> str:
    command = re.sub(r"(://[^:/\s@]*:)[^@\s]+@", r"\1***@", command)
    command = re.sub(r"(?i)(bearer\s+|--(?:password|token|api-key|secret)[ =])[^\s'\"]+", r"\1***", command)
    command = re.sub(r"(\b(?:mysql|mariadb|mysqldump)\b.*?\s-p)\S+", r"\1***", command)
    return re.sub(r"(?i)\b(\w*(?:password|passwd|token|secret|api_?key)\w*=)(\"[^\"]*\"|'[^']*'|\S+)", r"\1***", command)


def question(command: str, consequences: list[str], undo: str, destructive: bool) -> str:
    """The text to show the user, word for word."""
    lines = ["This deletes data or history." if destructive else "This needs your yes.", f"Command: {_redact(command)}"]
    lines += [f"- {line}" for line in consequences]
    if undo:
        lines.append(f"Undo: {undo}")
    return "\n".join([*lines, "Run it?"])
