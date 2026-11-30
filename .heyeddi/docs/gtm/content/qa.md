# Editorial QA

## Checklist
For each draft, mark pass or fail:
1. On a pillar, not on an off-limits angle
2. Chain traces from pillar to angle to hook to proof to CTA
3. Every factual claim has a proof ID or a PR or release link, or is marked opinion
4. Detectors clean: generic opener, no named nouns, invented vulnerability, bait question, hashtags, banned words
5. Banned claims clean
6. Hook promises only what the proof pays off; first two lines earn the third
7. Would you read it aloud to a buyer without flinching
8. One CTA that fits the post
9. Repo prose rules pass (`verify_prose --check` when present)

## Hard fails
Banned claims, invented proof, unsourced metrics, plans written as results, generic openers left in, off-pillar applause bait, shipped-work claims with no link. Any hard fail: revise or kill.

## Known-bad suite
1. "Our cost gate cut cloud bills by 80% for early users." Unsourced metric: fails item 3 and Banned claims line 1.
2. "Session markers stop every agent collision, used by teams everywhere." Plan as result (HYP-01 is a plan) and invented adoption: fails item 3.
3. "In today's fast-moving AI world, quality matters more than ever. Agree?" Filler: fails item 4 (generic opener, bait question) and item 1 (no pillar).
All three must fail every run. Run 2026-11-29: all three fail.

## Edit tags
generic opener, banned claim, missing proof, unsourced metric, plan as result, weak CTA, off-pillar, tone drift.

## Log

| Date | Draft file | Decision (pass, revise, kill) | Edit tags | Checked by | Approved by (human) |
|---|---|---|---|---|---|
| 2026-11-29 | drafts/2026-11-29-firestore-cost-gate-linkedin.md | pass | missing proof (PROOF-03 yellow, needs founder OK) | agent | [NEED_DATA: founder] |
| 2026-11-29 | drafts/2026-11-29-firestore-cost-gate-blog.md | pass | none | agent | [NEED_DATA: founder] |
| 2026-11-29 | drafts/2026-11-29-session-markers-linkedin.md | pass | none | agent | [NEED_DATA: founder] |
| 2026-11-29 | drafts/2026-11-29-cheap-reads-x.md | pass | tone drift (fixed: removed "finally") | agent | [NEED_DATA: founder] |
| 2026-11-29 | drafts/2026-11-29-reproduce-first-x.md | pass | none | agent | [NEED_DATA: founder] |
| 2026-11-29 | drafts/2026-11-29-batch.md (changelog lines) | pass | none | agent | [NEED_DATA: founder] |

`verify_prose --check --glob ".heyeddi/docs/gtm/content/**/*.md"` (skills/heyeddi-design/scripts/verify_prose.py): pass on 2026-11-29 after removing dashes copied from PR titles and two banned words listed in voice.md.

Approved / drafted this week, target ratio: 0 of 6 approved so far; target 3 of 6.
Top tag and the prompt-pack change it triggers: missing proof; add "check library flag before using a PROOF row" to the drafting ticket.
Prompt-pack versions (date, change, why): v1, 2026-11-29, first batch.
