---
source:
  - https://github.com/HeyEddi-com/heyeddi-skills/pull/107 (add after the pull request opens)
pillar: Skills that do not fight each other
channel: blog (heyeddi.com) and first-person post (hi.heyeddi.com)
status: draft, blocked until the PR URL exists and the site work is approved
format: teardown
proof: []
cta: link
voice_version: v1
---

## Hook options

1. I installed skills for a year. Then I counted how many did the same job.
2. The skill my agent loaded twice.
3. Why one router now reads every skill on the machine, not only ours.

## Outline

1. What goes wrong: two plugins ship one skill, or a skill sits in two folders, and the agent loads both. Link the public reports (R2 in ../evidence-log.md).
2. What we built: a read-only scan of project, user and plugin skill folders; a table of jobs; a winner per overlap and the rule that picked it.
3. The one case where a winner is not enough: a second skill that stops the turn to ask for a go when the project runs to completion. We call that a behavior conflict and write it down in stack.json.
4. How to run it, and what it will not do (install, delete, edit).
5. The packages: install one job, not the whole pack.

## Claim map

| Claim | Source |
|-------|--------|
| Duplicate and conflicting skills are reported by users | ../evidence-log.md R2 |
| Scan, overlap and recommend commands exist | ./skills/heyeddi/scripts/skill_packages.py |
| Behavior conflicts are listed with the reason | ./skills/heyeddi/reference/capabilities.json (conflict fields) |
| Packages and their requirements | ./packs/ |

## Notes

Any number from our own machine goes in only after the PR states it, quoted as stated (content voice rule).
Two voices: agency voice for heyeddi.com, first person for hi.heyeddi.com. The nav link, project page and both posts are required before marketing counts as done (website scope, not this repo).
