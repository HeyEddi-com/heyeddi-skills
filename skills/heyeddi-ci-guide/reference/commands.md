# HeyEddi Code Review commands and safety

**Date:** 2026-08-09

## PR comment commands

| Command | Purpose |
|---------|---------|
| `/heyeddi review` | Request a review pass |
| `/heyeddi again` / `check` / `recheck` | Another pass |
| `/heyeddi deep` / `deepci` / `deep-fails` | Deeper / CI-oriented paths |
| `/heyeddi overview` | Bounded overview |
| `/heyeddi ci` / `/heyeddi fails` | Analyze failed GitHub Checks for this head (billable when App path applies) |
| `/heyeddi ask …` / `/heyeddi debate …` | Interactive Q&A |

Also: `@heyeddi-ci` / `@heyeddi` mention when it looks like a real question (not an ack ping).

Inline: reply on a finding whose parent has `<!-- heyeddi-ci-review -->` or a HeyEddi bot author.

## Markers

- Review: `<!-- heyeddi-ci-review -->` (often with `sha:…`)
- Debate reply: `<!-- heyeddi-ci-debate:… -->`

## Auth

- Below the production branch (dev, test, staging, a stacked parent): get `@pre-merge-gate --signoff` to exit 0, then merge without asking. A production merge takes the user's yes in the current turn (**authorize merge**, or a yes to a question that names the PR and what it ships)
- Never write `auto_merge` into `eddi-ci.yaml`
- Commit + push are automatic during PR respond/fix workflow - do not ask first
- Billable: `ai_review.on_ci_failure`, Spot `pipeline` jobs - opt-in only

## Feedback

| Need | Channel |
|------|---------|
| Disagree / clarify a finding | Debate / `/heyeddi ask` on the thread |
| Product / skill feedback | `support@heyeddi.com` |

No FP intake API exists yet. Do not invent one.

## Reactions / Apply

Product may offer Apply suggestions and reaction shortcuts. Apply is **not** merge. Follow App docs at https://ci.heyeddi.com/docs when present.

## Runners

Spot is shipped. Prefer GHA + workspace `gha_spot_mode` with the `HEYEDDI_RUNS_ON` hook; keep `pipeline: {}` when workflows own CI. Sealed `pipeline:` jobs run on Spot for entitled workspaces and post `HeyEddi Runner: {job_id}` Checks. Claim execution only with Check/Spot evidence - `@heyeddi-ci-runners`.

## Related agent skills

- `@heyeddi-ci-config` - living contract → YAML
- `@heyeddi-pr-respond` - all PR review feedback (human + HeyEddi Code Review)
- `@heyeddi-ci-fails` - local Check diagnosis
- `@heyeddi-ci-runners` - GHA overflow/always + sealed pipeline
