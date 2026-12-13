# Pillar map

Version: v1, 2026-11-29

## Pillars

| Pillar (audience job) | Rhetorical formats | Default platform format | Example angle | Library rows | Steward |
|---|---|---|---|---|---|
| Bills nobody priced | story, teardown, how-to | LinkedIn text, short blog post | The agent wrote a query; the invoice found it a month later | PAIN-01, PAIN-05, OBJ-03, PROOF-01, PROOF-02, PROOF-03 | founder |
| Many agents, one repo | how-to, teardown, proof | X post, LinkedIn text | Two sessions, one repo, and the one that cleaned up the other's branch | PAIN-02, PAIN-06, PROOF-04, PROOF-05, PROOF-06, HYP-01 | founder |
| Agents that prove their work | opinion, how-to, proof | X post, LinkedIn text | A fix without a failing test first is a guess | PAIN-03, PAIN-04, OBJ-01, OBJ-02, PROOF-07, PROOF-08 | founder |

Stress tests per pillar:
- Bills nobody priced: positioning pass (Firebase is an ICP must-have), rows 6, angles 3 (origin story, how the estimate works, CI minutes). Pass.
- Many agents, one repo: positioning pass (solo founders running many sessions), rows 6, angles 3 (session markers, cheap reads, GIT_DIR leak). Pass.
- Agents that prove their work: positioning pass, rows 6, angles 3 (test first, finish it, verification gap headline). Pass.

Research signals used to pick pillars (saved last30days runs, imported with `scripts/import_signals.py --since 2026-10-30`):
- Evidence: CI becoming a bottleneck as agents push more PRs (source: https://www.reddit.com/r/vibecoding/comments/1y1y8ax/, 2026-11-21).
- Evidence: per-minute rounding on CI runners (source: https://x.com/yonasbe/status/2125714889922740584, 2026-11-25).
- Evidence: study headline that verification has not kept pace with AI-written code (source: https://www.techradar.com/pro/nearly-all-software-teams-admit-to-shipping-ai-generated-code-as-study-finds-verification-has-not-kept-pace-with-that-shift, 2026-11-23).
- Evidence: HN thread on current agent setups, some dropping skills (source: https://news.ycombinator.com/item?id=50366117, 2026-11-04).
- Assumption: no saved run covers cloud database cost or multi-session agent work directly. Validate: run `/last30days firestore bill` and `/last30days parallel claude code sessions`.

## Formats
- Rhetorical: story, teardown, how-to, opinion, proof.
- Platform: LinkedIn text, text plus image, document carousel, native video, article; X post or thread; short blog post; changelog line.

## Off-limits angles
| Pillar | Do not drift into |
|---|---|
| Bills nobody priced | Cloud provider bashing; savings claims with no measurement |
| Many agents, one repo | "Agents are dangerous" fear posts; security exploit detail |
| Agents that prove their work | "AI writes bad code" dunking; model wars (GPT vs Claude) |

Pillar gap: PR 79 (heyeddi-video) and PR 82 (communication modes) fit no pillar. Changelog lines only for now.

## Rotation
Monday how-to, Wednesday proof or story, Friday opinion only with a real thesis. One pillar per day, all three each week.

## Proposed pillar 4 (starts 2026-12-13, when voice v1 unfreezes)

| Pillar (audience job) | Rhetorical formats | Default platform format | Example angle | Library rows | Steward |
|---|---|---|---|---|---|
| Skills that do not fight each other | how-to, teardown, proof | X post, short blog post | Your agent loaded the same skill twice and paid for it in context | none yet: add PAIN rows from the R2 threads in ../evidence-log.md | founder |

Assumption: this pillar reaches people outside the Vue and Firebase stack. Validate: compare profile clicks per post against pillars 1 to 3.
