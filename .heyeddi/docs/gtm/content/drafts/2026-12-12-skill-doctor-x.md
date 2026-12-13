---
source:
  - https://github.com/HeyEddi-com/heyeddi-skills/pull/107 (add after the pull request opens)
pillar: Skills that do not fight each other
channel: x
status: draft, blocked until the PR URL exists
format: how-to
proof: []
cta: link
voice_version: v1
---

## Hook options

1. Your agent can load the same skill twice and you pay for it in context.
2. Two plugins, one skill name, and the agent picks one at random.
3. Run one command to see which of your installed skills do the same job.

## Draft

Your agent can load the same skill twice and you pay for it in context.

Others have reported it. We wrote a check that reads every skill folder on your machine, from any author, and prints which ones overlap and which one wins.

`python3 skill_packages.py overlaps --md`

Read-only. Installs nothing, deletes nothing.

https://github.com/HeyEddi-com/heyeddi-skills/pull/107

## Claim map

| Claim | Source |
|-------|--------|
| People report duplicate skills in context | https://github.com/anthropics/skills/issues/189, https://claudeissues.com/issue/34122-plugin-skills-loaded-twice-from-cache-and-marketplaces-directories |
| The check reads project, user and plugin skill folders, is read-only | ./skills/heyeddi/scripts/skill_packages.py (docstring) |
| It names a winner and the rule that decided it | ./skills/heyeddi/scripts/_overlap.py |
