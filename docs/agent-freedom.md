# Agent freedom and its limits

**Date:** 2027-01-02 · **Released in:** hub v3.8.27, CI pack v1.4.10; production approvals in hub v3.40.0

What an agent does on its own, what waits for you, and what enforces it. The rules agents read are `skills/heyeddi/templates/always-on/AGENTS.section.md` and `skills/heyeddi/reference/autonomy.md`; this page records why they changed.

## What went wrong

| Seen | Cause | Fix |
|------|-------|-----|
| Asked before commit and push | Old `agent.commit` / `agent.push: ask` keys overrode `balanced`, and the project scaffold still wrote them | Keys are ignored; scaffold writes `agent.preset` |
| "I haven't checked" | No rule said an allowed check is the agent's job | Run it and report the result |
| Left merges for the user | `merge` was `ask` for every branch | Below production: pass the gate, then merge |
| Called around a missing tool | No rule | Add the dependency, install it, run the project's script |
| Read and entered sibling folders | "Read-only" still allowed looking | Stay in the starting repo unless the user names another |
| Several sessions wrote in one worktree | `claim` let any session join, and contributors could commit and push | Only the owner writes; `claim` refuses others |
| Waited for a "go" mid-plan | Written rule only | Rule plus a Stop hook |
| Doable work stayed in the backlog | No rule | Do it, one branch and PR each |

When someone brings an agent's behavior to this repo, the fix belongs here: rules, scripts, hooks, tests. Do not go and do that agent's task.

## Merging

| Target | `balanced` |
|--------|------------|
| dev, test, staging, a stacked parent branch | `@pre-merge-gate --signoff` exits 0, then merge. No question |
| Production branch | Asks you once, under every preset: say **authorize merge**, or yes to a question that names the PR and what it ships |
| Unknown target, `--admin`, `gh api` merge, merge after `cd` | Treated as production |

The production branch is `git.environments.production` in `.heyeddi/stack.json`; without it, `main` and `master`. In a repo where `main` is production and pull requests target `main`, every merge still waits for you. A worktree without its own `stack.json` reads the main checkout's.

`check_permission.py` does not run the gate itself. It states the requirement, and the agent runs the gate.

To make an agent ask before commits, use `agent.preset: cautious` or `agent.permissions`.

## Production changes

Before hub v3.40.0, `balanced` refused every production write, and a yes in chat could not change that. Working from a phone, that ended the task. Now the gate explains and asks.

| Change | What happens |
|--------|--------------|
| Deploy or write to production, staging under `balanced` | Shows the command, the consequences and the undo, then asks |
| Delete on production, force push to or delete a protected branch | The same, marked "This deletes data or history." |
| `gh repo delete`, a whole production database, project or environment | Refused. Run it yourself |

A yes covers one exact command: the gate prints an `approval_id` made from the command and the folder, and `--approved` needs it. This stops an old yes from covering a changed command. It does not stop an agent that lies about your answer, so keep the host's own permission prompts on.

To refuse production changes in one project, set `{"agent.permissions": {"write": {"prod": "deny"}}}` with `write_setup.py --json`.

The gate does not see `gh run rerun` of an old deploy, a `make` target, or the deploy a merge starts. The merge question covers the last one.

Cursor runs this gate as a hook. After an update, install it again: `python3 skills/heyeddi-local-first/scripts/install_user_hook.py`.

## Hooks

Written rules can be ignored. Claude Code hooks enforce the ones that matter most and read project context back. Install once per machine from a checkout of this repo, then restart open sessions:

```bash
python3 skills/heyeddi/scripts/worktree_guard.py --install
```

This copies five scripts into `~/.claude/hooks/` and registers them in `~/.claude/settings.json`. Run it again after an update. The `SessionStart` hook arrived in hub v3.8.28.

| Hook | Event | Does |
|------|-------|------|
| `worktree_guard.py` | `PreToolUse` | Denies file edits and shell writes in a worktree another session owns, and edits to the marker. Asks you before any `--user-approved` call |
| `finish_guard.py` | `Stop` | Blocks, once, a turn that ends while a worktree this session owns has uncommitted changes, unpushed commits, or no passing `pre-merge-gate --signoff` at HEAD. It reads git state and the gate's stamp, never the wording. A second stop goes through, so real questions reach you |
| `context_index.py` | `SessionStart` | Adds the index of the project's decisions and gotchas ([context recall](../skills/heyeddi/reference/context-recall.md)). Reads only |
| `heyeddi_session_start.py` | `SessionStart` | Runs `verify_setup --check` and adds the chat mode, setup state, where worktrees go (`git.worktree_root`), and the config files it read. Reads only |

Limits:

- A path that a script builds while it runs is invisible to `worktree_guard.py`.
- A checkout with no session marker is not protected.
- The hooks are Claude Code only. Cursor and other hosts get the written rules.
- `finish_guard.py` checks only worktrees whose session marker names this session as owner.

To remove them, delete their three entries from `~/.claude/settings.json`.

## Handing a worktree over

A worktree whose owner session has ended stays read-only. Approve the handoff when the agent asks:

```bash
python3 .agents/skills/heyeddi/scripts/session_worktree.py handoff --path <worktree> --to <session> --user-approved
```
