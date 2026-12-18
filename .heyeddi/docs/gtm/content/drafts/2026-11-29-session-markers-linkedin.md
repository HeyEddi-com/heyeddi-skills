---
source:
  - https://github.com/HeyEddi-com/heyeddi-skills/pull/70
  - https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.8.24
pillar: Many agents, one repo
channel: linkedin
status: draft
format: teardown
proof: [PROOF-04, PROOF-05]
cta: reply if you want the script
voice_version: v1
---

## Hook options

1. After a long session gets summarized, your agent forgets which worktrees are its own.
2. A test run wrote "user.name test" into our real git config.
3. Branch names say what the work is. They never say whose it is.

## Draft

After a long session gets summarized, your agent forgets which worktrees are its own.

We run several agent sessions at once, each in its own worktree off one repo. Worktree and branch names say what the work is, not which session owns it.

So an agent would report on, commit to, or clean up work that was not its own.

The fix is a small marker file. session_worktree.py has four commands: claim, check, handoff, list.

The session that creates a worktree claims it and owns it. A later session can claim it as a contributor and commit and push. Everyone else is read only. Ownership moves only by the owner or with the user's approval.

The marker lives inside the worktree's git directory, so git never tracks it and nothing goes in .gitignore.

A worktree with no marker is read only and lands under "Needs you" in the summary. The agent does not stop to ask.

One more thing we found on the way: a CI test run from a pre-push hook inherited GIT_DIR and wrote user.name test into the real repository config. The script now strips GIT_DIR and GIT_WORK_TREE before calling git.

It is in HeyEddi Skills v3.8.24. Reply if you want the script on its own.

## Claim map

| Claim | Source |
|---|---|
| Summarized sessions lose track of their worktrees | https://github.com/HeyEddi-com/heyeddi-skills/pull/70 |
| Several sessions, one worktree each, names say what not whose | https://github.com/HeyEddi-com/heyeddi-skills/pull/70 |
| Agents reported on, committed to, cleaned up others' work | https://github.com/HeyEddi-com/heyeddi-skills/pull/70 |
| Four commands, owner, contributor, read only, handoff rule | https://github.com/HeyEddi-com/heyeddi-skills/pull/70 |
| Marker in git dir, untracked, no .gitignore | https://github.com/HeyEddi-com/heyeddi-skills/pull/70 |
| No marker means read only, listed under Needs you | https://github.com/HeyEddi-com/heyeddi-skills/pull/70 |
| GIT_DIR leak wrote user.name test; script strips the vars | https://github.com/HeyEddi-com/heyeddi-skills/pull/70 |
| Released in v3.8.24 | https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.8.24 |
| "We run several sessions at once" | https://github.com/HeyEddi-com/heyeddi-skills/pull/70 (the PR's Why section) |

## Uncertainties

- "Reply if you want the script on its own" offers something the pack does not ship separately. Founder decides whether to send a gist or point at the repo path skills/heyeddi/scripts/session_worktree.py.

## QA

Checklist 1 to 8 pass. Hook 1 and the X drafts do not share a first line. Decision: pass.
