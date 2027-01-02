# Anti-patterns: HeyEddi Code Review fails

## Shared CI safety

- NEVER merge into production before the user's yes in the current turn (**authorize merge**, or a yes to a question that names the PR and what it ships). Below production, merge once `@pre-merge-gate --signoff` exits 0
- NEVER enable `auto_merge`
- NEVER invent test commands without evidence
- NEVER claim Spot/GHA jobs executed without Check or Spot evidence

## Fails-specific

- NEVER skip CI check when working on a PR - run this skill first by default
- NEVER ask the user whether to fix CI failures - fix actionable ones automatically
- NEVER invent root causes without citing Checks / logs
- NEVER skip telling the user about `/heyeddi fails` when App analysis helps
- NEVER commit `pr-*-ci-fails*` scratch
- NEVER end with checks pending or red: watch, read the log, fix or rerun
- NEVER ship AI prose slop; follow `context/PROSE_ANTI_SLOP.md`
