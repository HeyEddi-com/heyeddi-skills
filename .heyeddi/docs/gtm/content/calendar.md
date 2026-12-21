# Content calendar

## Factory
- Day and time: [NEED_DATA: founder picks a weekly 90 minute block]
- Posts per week: 3 (LinkedIn 2, X 2 counts as ports; blog 1 every two weeks)
- Agenda: outline 20 / draft 25 / QA 30 / schedule 10 / buffer and top tag 5

## Buffer
- Approval rate (current): unknown, first batch. Assumption: 50% (playbook default for a new engine).
- Drafts per week = posts per week ÷ approval rate, plus surplus: 3 ÷ 0.5 = 6, plus 2 surplus = 8.
- Buffer floor (approved posts ahead): 3
- Below the floor we pause: new ideas; finish QA on drafts in hand.

## Calendar

Status chain: idea → outlined → drafted → qa_passed → scheduled → published → measured. Only `qa_passed` may be scheduled.

| Date | Pillar | Format | Channel | Status | Draft file | Source links | Owner | Approver | Published link |
|---|---|---|---|---|---|---|---|---|---|
| 2026-12-01 | Agents that prove their work | opinion | x | drafted | drafts/2026-11-29-reproduce-first-x.md | https://github.com/HeyEddi-com/heyeddi-skills/pull/56 | founder (assumed) | founder | |
| 2026-12-02 | Bills nobody priced | story | linkedin | drafted | drafts/2026-11-29-firestore-cost-gate-linkedin.md | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 | founder (assumed) | founder | |
| 2026-12-03 | n/a | changelog lines | changelog | drafted | drafts/2026-11-29-batch.md | https://github.com/HeyEddi-com/heyeddi-skills/releases | maintainer | founder | |
| 2026-12-04 | Many agents, one repo | teardown | linkedin | drafted | drafts/2026-11-29-session-markers-linkedin.md | https://github.com/HeyEddi-com/heyeddi-skills/pull/70 | founder (assumed) | founder | |
| 2026-12-05 | Many agents, one repo | proof | x | drafted | drafts/2026-11-29-cheap-reads-x.md | https://github.com/HeyEddi-com/heyeddi-skills/pull/81 | founder (assumed) | founder | |
| 2026-12-09 | Bills nobody priced | how-to | blog | drafted | drafts/2026-11-29-firestore-cost-gate-blog.md | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 | founder (assumed) | founder | |

Assumption: the founder posts every social draft. Validate: founder confirms the profile in voice.md Who posts.

Pillar mix (count per pillar, last 30 days): Bills nobody priced 2, Many agents one repo 2, Agents that prove their work 1.

## Handoff
- Who replies: the person named on the post, never an agent
- How fast: within one business day for a buyer-shaped reply
- Logged where: [NEED_DATA: sheet or CRM for replies]
- When sales takes over: questions about HeyEddi Code Review pricing, setup calls, or the humans offer (heyeddi.com/humans)

## Measurement

| Post | Date | Pillar | Format | Channel | Leading (saves, sends, ICP comments) | Lagging (conversations, signups, installs) | Decision (keep, tweak, kill) |
|---|---|---|---|---|---|---|---|
| firestore-cost-gate-linkedin | 2026-12-02 | Bills nobody priced | story | linkedin | | | |
| session-markers-linkedin | 2026-12-04 | Many agents, one repo | teardown | linkedin | | | |

Anti-metrics we do not optimize: likes outside the ICP, follower count, impressions.
Kill criteria (written before results): a format with four weeks of zero ICP comments gets cut.
This cycle's one change (dated, review date): 2026-11-29, first cycle: ship one pillar per post, review 2026-12-13.
Overrides (date, draft, reason): none.
