---
name: heyeddi-ci-guide
description: Reference for HeyEddi Code Review commands, authorize-merge auth, feedback via debate + support@, and Spot runners (GHA overflow + sealed pipeline). Use when asking how to work with HeyEddi Code Review.
version: 1.2.11
product-version: 3.41.0
author: HeyEddi-com
---

# HeyEddi Code Review Guide

**Script paths:** `<skills>` in a command is the folder that holds this skill's folder (the parent of the folder with this `SKILL.md`). It differs between a project install and a home-folder install, so use the real path of the copy you loaded.

**Settings (on activation):** run `python3 <skills>/heyeddi-ci-guide/scripts/_skill_settings.py --project-root .` and use the values it prints (`git.environments.production`). Each comes with its source: project `stack.json`, personal `preferences.json`, git, or the default. Exit 1 means a value is invalid: fix it with `@heyeddi-setup` `write_setup.py` first.

Short reference for agents and humans working with **HeyEddi Code Review**. Depth lives in `reference/commands.md`.

## Skills in this pack

| Skill | Job |
|-------|-----|
| `@heyeddi-ci-config` | Author `eddi-ci.yaml` from the live policy contract |
| `@heyeddi-pr-respond` | Address all PR review feedback (human + HeyEddi Code Review) |
| `@heyeddi-ci-fails` | Diagnose and fix failing Checks (default on PR work; `/heyeddi fails` for App path) |
| `@heyeddi-ci-runners` | Spot: GHA overflow/always + sealed `pipeline:` (evidence before claims) |
| `@heyeddi-ci-guide` | This skill |

Human PR review stays on `@heyeddi-pr-review` / `@heyeddi-pr-respond`.

## Default PR workflow

On any PR work (open PR, PR branch, review request):

1. **Always** run `@heyeddi-ci-fails` first: fetch failing Checks, diagnose, fix actionable failures, commit + push
2. **Always** run `@heyeddi-pr-respond`: fix all review items, commit + push, post every reply in-thread, watch checks until green or the 15-minute deadline (`@heyeddi` `reference/bounded-waits.md`), run the gate, merge below production
3. **Never** ask "do you want me to fix?" or "should I comment on threads?": that is always the default
4. **Never** skip CI because the user did not mention it
5. Merge into dev / test / staging yourself once `@pre-merge-gate --signoff` exits 0. A production merge takes the user's yes in the current turn (**authorize merge**, or a yes to a question that names the PR and what it ships); never run it earlier.

## Commands (PR comments)

See `reference/commands.md`. Common:

- `/heyeddi review` / `again` / `check` / `deep`: review passes
- `/heyeddi ci` / `/heyeddi fails`: failed Checks analysis (billable path)
- `/heyeddi ask …` / `/heyeddi debate …`: Q&A on findings
- Reply on an inline HeyEddi finding: debate when parent looks like HeyEddi

## Auth matrix

| Action | Allowed when |
|--------|----------------|
| Commit + push (PR workflow) | Automatic during `@heyeddi-ci-fails` / `@heyeddi-pr-respond` when `check_permission` allows (default `balanced`: yes). Do not ask |
| Merge (`gh pr merge`) | Below production: `check_permission` allows it once `@pre-merge-gate --signoff` exits 0. Production: needs the user's yes in the current turn (**authorize merge**, or a yes to a question that names the PR and what it ships), whatever `agent.permissions.merge` says |
| `auto_merge` in YAML | Never (schema rejects / forbidden) |
| Billable knobs (`on_ci_failure`, sealed runners) | Explicit opt-in |

## Feedback (real paths only)

There is **no** structured FP/telemetry API yet.

1. Disagree on a finding: `/heyeddi ask` / debate on that thread
2. Product or skill feedback: `support@heyeddi.com` (skills may draft a mail body)

## Runners status

Spot is **shipped**:

- Prefer **GHA + workspace Runners mode** (`overflow` / `always`) with `runs-on: ${{ vars.HEYEDDI_RUNS_ON || 'ubuntu-latest' }}`
- Sealed `pipeline:` jobs post `HeyEddi Runner: {job_id}` Checks for entitled workspaces
- Claim a job ran only with Check/Spot evidence: see `@heyeddi-ci-runners`

## Install

```bash
npx skills add HeyEddi-com/heyeddi-skills -a cursor -y --skill '*'
# or CI skills by name / Marketplace plugin heyeddi-ci-skills
# or Team Marketplace plugin heyeddi-ci-skills
```

## Tools

None (`tools: []`). This skill is documentation only.

## Notes

- Living knobs: always `@heyeddi-ci-config` → `load_policy_contract`
- Per-PR scratch lives in the system temp folder: never write `pr-<N>-*` files under `.heyeddi/docs/`
