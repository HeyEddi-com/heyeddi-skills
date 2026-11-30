# AI policy
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Judgment brief
GTM job: attract. Metric: share of found builders who are ICP-fit. Inputs: icp.md, saved last30days runs. Gate: founder reviews every name before any message. Failure modes: wrong stack, invented facts, messaging people who never posted about the problem. Not doing: automated sending or posting.

## Decision matrix
| Idea | Impact | Readiness | Gate | Risk (5 = reversible) | Decision |
|------|--------|-----------|------|------------------------|----------|
| Classify public repos against icp.md must-haves | 4 | 4 | 5 | 5 | Pilot |
| Draft posts from merged PRs (heyeddi-gtm-content) | 3 | 4 | 4 | 5 | Hold until day 31 |
| Auto-reply on Reddit or X | 2 | 1 | 1 | 1 | Refuse |

## Autonomy dial
| Task | Level |
|------|-------|
| Repo classification | assist |
| Post and reply drafts | draft |
| Posting, replying, DMs | off |

## Refuse list
- No prospect-facing generation without a named reviewer.
- No invented users, stories, star counts, or proof.
- No scraping that violates terms of service; no reading behind a login for lead finding.
- No chatbot replies in communities.
- No measuring success by drafts created.
- No AI workload without a cost cap that stops it.
- No reopening a Not-this-quarter channel because generation got cheap.

## Human gates
Reviewer: founder. Sample rate: every classified repo for the first two weeks, then 20 a week. Stop authority: founder, one message. Restart: after a clean sample.

## Cost cap
Evidence: GTM agents would run in the founder's own Cursor or Claude Code session; the repo has no hosted LLM workload (source: ./.heyeddi/docs/cost-estimate-2026-11-29.md). Cap: unknown (founder sets) with a hard stop, not only an alert.

## Open questions
- What does the founder's agent subscription cost per month, and how much may GTM use? (owner: founder)
