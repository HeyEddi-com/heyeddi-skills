# Growth templates

The check reads this block. Paths are relative to `.heyeddi/docs/gtm/`. Each file must contain every heading listed as a `##` line.

```json
{
  "required_files": [
    {"file": "growth/north-star.md", "required_headings": ["Outcome", "North star", "Inputs", "Demoted vanity", "Measurable today", "Memo"]},
    {"file": "growth/wedge.md", "required_headings": ["Beachhead", "Wedge test", "Say-no list", "Expansion", "Exceptions"]},
    {"file": "growth/activation.md", "required_headings": ["Activation event", "Path", "Counts", "Frictions", "Friction kill", "Events", "TTV"]},
    {"file": "growth/loops.md", "required_headings": ["Core loop", "Compensating loops", "Leak hypotheses", "Retention curve"]},
    {"file": "growth/bets.md", "required_headings": ["Bets", "Rejects", "Channels", "Scale checklist", "Stop the bleed", "Missing effects"]}
  ]
}
```

Unknown cells get `[NEED_DATA: question]`. Never fill a cell with a guess. Code findings cite `path:line`.

## growth/north-star.md

```markdown
# North star

Version: v1, YYYY-MM-DD. Motion: product-led / sales-led / hybrid.

## Outcome
(retained revenue, activated teams, reduced churn: a change in customer behavior or cash)

## North star
- Metric:
- Precise definition (who counts, what counts, time window):
- Anti-gaming note (how it could be inflated, and the tighter wording):

## Inputs

| Input (weekly-movable) | Definition | Owner | Current value |
|---|---|---|---|
| | | | |

Cost per useful unit (AI products):

## Demoted vanity
| Metric | Why it is not on the tree |
|---|---|

## Measurable today
| Number | Event or table that computes it (`path:line`) | Missing |
|---|---|---|

## Memo
Links to the nine parts: this file, ../positioning.md, wedge.md, activation.md, loops.md, bets.md (Channels, Scale checklist, Bets, Missing effects).
```

## growth/wedge.md

```markdown
# Wedge brief

## Beachhead
- User:
- Acute pain (in their words):
- Channel we can win:
- Best in world for:
- Why this slice:
- Positioning gaps for heyeddi-gtm:

## Wedge test
| Test | Pass or fail | Evidence |
|---|---|---|
| Specific user with acute pain | | |
| Reachable through a channel we can win | | |
| Proof we can be best in world narrowly | | |
| Natural expansion adjacency | | |

## Say-no list
1.
2.
3.
Refusal this quarter: "We will not ___ in this slice because ___."

## Expansion
| Adjacency | Shared buyer, workflow or data | Earned when (numbers) |
|---|---|---|

## Exceptions
| Date | Request | Owner | Why accepted | What we refuse next time |
|---|---|---|---|---|
```

## growth/activation.md

```markdown
# Activation

Audited YYYY-MM-DD at commit <sha>.

## Activation event
(one behavior sentence; the code that delivers it: `path:line`)

## Path

| # | Step | Evidence | Required inputs | Decisions | Wall | Wait | Empty state | Email |
|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | |

## Counts
- Steps:
- Required inputs (not needed for first value):
- Decisions:
- Walls:
- Waits (out of app):
- Blank slates:

## Frictions
| Friction | Step | Kill idea | Users affected (guess or data) |
|---|---|---|---|

## Friction kill
- This cycle:
- Expected TTV change (guess):
- Remeasure on:

## Events
| Event | Status (tracked, renamed, missing) | Name in code | Evidence |
|---|---|---|---|
| signup_started | | | |
| signup_completed | | | |
| first_key_action | | | |
| activated | | | |
| core_action | | | |

## TTV
- Start, first key action, activation timestamps available: yes / no
- Measured TTV (cohort, median):
- If unknown: which events are missing
```

## growth/loops.md

```markdown
# Loops

## Core loop
Core action (one verb phrase):

    core action → value experienced → reason to return → (spillover, only if observed)

Return cues in code (digests, reminders, notifications): `path:line`
Value frequency (daily, weekly, monthly):

## Compensating loops
| Loop | Human effort | Hours per week | Owner |
|---|---|---|---|

Growth loops observed (with evidence, or none):

## Leak hypotheses
| Leak (specific enough to be wrong) | Severity | Frequency | Kills core action directly | Rank | Owner |
|---|---|---|---|---|---|

Top leak this cycle, and the follow-up date:
Paused work (reason, owner, revisit date):

## Retention curve
| Start week | Cohort size | Week 2 core action % | Week 5 % | Week 9 % |
|---|---|---|---|---|

Shape: falling to zero / flattening at __%. Source of the data, or NEED_DATA.
```

## growth/bets.md

```markdown
# Bets

## Bets

Total = 2 × Impact + Cost + Risk (each 1 to 5). Not ready means wait.

| Rank | Bet | Moves input | Impact | Cost | Risk | Total | Ready? | Build, buy, wait | Appetite | Kill rule | Owner | Review |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | | 2 weeks | (written before start) | | |

Appetite is the time box. When it runs out, the bet ships, gets cut, or gets one rescoped round with a new kill rule. It never quietly extends.

## Rejects
| Bet | Why rejected | Revisit |
|---|---|---|
| | "Not on our tree because ___" | |

## Channels
Core plan: ../channels.md

| Phase | Channel | Reach | Testability | Activation ready | Brand risk | Kill line | Review date |
|---|---|---|---|---|---|---|---|
| Primary | | | | | | | |
| Not yet | | | | | | Promote when ___ | |

Interplay (how channel A helps B):

## Scale checklist
| Constraint | Readiness 1-5 | Evidence | Top mitigation | Owner | Date |
|---|---|---|---|---|---|
| Cost under load | | | | | |
| Readiness gate | | | | | |
| Supply | | | | | |
| Key-person heroics | | | | | |
| Support load | | | | | |
| Data quality | | | | | |
| Brand | | | | | |
| Compliance | | | | | |
| Onboarding | | | | | |

We refuse volume bets until ___ scores at least ___.

## Stop the bleed
For a 5x week: who halts what; who triages support for 48 hours; what customers hear; which experiment rolls back; which cost alert fires, at what number.

## Missing effects
| Effect | Score 0-2 | Evidence | Ethical twin | Kill criteria | Owner | Review |
|---|---|---|---|---|---|---|

We refuse: (at least three, for example fake users in metrics, terms-of-service-breaking scrapers or spam, regulator evasion)
```
