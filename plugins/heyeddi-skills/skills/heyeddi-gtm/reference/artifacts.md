# GTM artifacts

Every artifact is one markdown file in the target repo at `.heyeddi/docs/gtm/<file>`. Each file starts with a `# <Title>` line, then a status line, then the required `## <heading>` sections in the order listed. A checker greps for `## <heading>` exactly, so keep the heading text as written here. Extra sections are allowed after the required ones.

```json
{
  "files": [
    {"file": "motion-map.md", "chapter": 1, "required_headings": ["Product", "Four jobs", "Primary motion", "Secondary motion", "Not this quarter", "Reality check", "Elevator answer", "Open questions"]},
    {"file": "icp.md", "chapter": 2, "required_headings": ["Product one-liner", "Must-haves", "Signals", "Disqualifiers", "Titles", "Examples", "Personas", "Stranger test", "Open questions"]},
    {"file": "positioning.md", "chapter": 2, "required_headings": ["Competitive alternatives", "Unique attributes", "Value", "Who cares most", "Market category", "Open questions"]},
    {"file": "evidence-log.md", "chapter": 3, "required_headings": ["Claims", "Conversations", "Patterns", "Anti-signals", "Gate status", "Open questions"]},
    {"file": "scoreboard.md", "chapter": 4, "required_headings": ["WIG", "Lag measure", "Lead measures", "Quality guards", "Demoted vanity", "Definitions", "Napkin math", "Open questions"]},
    {"file": "offer.md", "chapter": 5, "required_headings": ["Buyer", "Situation", "Promise", "Mechanism", "Proof", "Ask", "Risk reversal", "Not for", "Narrative spine", "Objections", "Big 5 backlog", "Open questions"]},
    {"file": "pricing.md", "chapter": 6, "required_headings": ["Who pays", "Unit", "Packaging", "Land price", "Expand path", "Free policy", "Cost to deliver", "Cost of inaction", "Discount rules", "Experiment", "Review date", "Open questions"]},
    {"file": "channels.md", "chapter": 7, "required_headings": ["Now", "Next", "Not this quarter", "Appetite", "No-gos", "Kill rule", "Response promise", "Capacity", "Open questions"]},
    {"file": "sales-spine.md", "chapter": 8, "required_headings": ["Discovery spine", "SPIN map", "Demo rules", "Objections", "Next-step standard", "Handoff packet", "Open questions"]},
    {"file": "cadence.md", "chapter": 9, "required_headings": ["Owners", "Daily triage", "Weekly runbook", "Friday scoreboard", "Monthly review", "Feedback tags", "Handoff promises", "Open questions"]},
    {"file": "ai-policy.md", "chapter": 10, "required_headings": ["Judgment brief", "Decision matrix", "Autonomy dial", "Refuse list", "Human gates", "Cost cap", "Open questions"]},
    {"file": "one-pager.md", "chapter": 11, "required_headings": ["Product", "Motion", "ICP", "Evidence gate", "Positioning", "Offer", "Pricing", "Metric tree", "Channels", "Sales craft", "Cadence", "AI stance", "Ninety-day success", "Open questions"]},
    {"file": "plan-90-day.md", "chapter": 11, "required_headings": ["Days 1-30", "Days 31-60", "Days 61-90", "Owners", "Packet score", "Risks", "Review dates", "Open questions"]}
  ]
}
```

## Product-led and free products

The headings assume a paid product with a sales step. For a free, open-source, or self-serve product, keep every heading and answer it for that motion:

| Heading | Answer it as |
|---------|--------------|
| pricing.md Who pays, Land price | Who adopts, and who would pay later and for what. Land price: free, or the first paid tier |
| pricing.md Discount rules, Cost of inaction | Discount rules: `N/A: no paid tier` or the rule for the first paid tier. Cost of inaction: what the user loses without it (time, money, risk) |
| scoreboard.md Definitions | Funnel stages for the motion: visit, install, first run, weekly active, upgrade. Not meetings and closed-won |
| sales-spine.md | The conversation with an adopter or a company buyer: discovery questions for a support thread, a GitHub issue, or a demo. `N/A: <reason>` under a heading is allowed |

A heading may say `N/A: <reason>`. It may not be missing.

## Shared rules for every file

- Line 2 is a status line: `Status: draft v0.9 | Updated: YYYY-MM-DD | Owner: <name or "founder">`.
- Every line that states a fact about the product, market, customers, or numbers starts with `Evidence:` or `Assumption:` (see `repo-analysis.md`). Decisions, plans, definitions, and instructions do not need a prefix. In tables, put the prefix at the start of the cell; the checker counts cells too.
- `one-pager.md` and `plan-90-day.md` compress the other files and may drop prefixes, but every line must trace to a source file, and the Evidence gate line says plainly how much is still assumption.
- `Evidence:` lines name a source: a repo path, a URL, or an evidence-log row id.
- `Assumption:` lines end with `Validate:` and the cheapest way to test it with real customers.
- `## Open questions` lists what only the founder or customers can answer, each with an owner. Never fill these with guesses.
- Never write a customer quote, count, rate, or price that is not in a source. Use `unknown`.

The examples below use Tallyard, the book's labeled hypothetical (scheduling and reminders that reduce no-shows for B2B sales teams). Sources in the examples are illustrative.

## motion-map.md (Chapter 1)

Required: Product, Four jobs, Primary motion, Secondary motion, Not this quarter, Reality check, Elevator answer, Open questions.

```markdown
# Motion map
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Product
Evidence: Scheduling and reminders that reduce no-shows for B2B sales teams (source: ./README.md).

## Four jobs
| Job | One sentence | Owner |
|-----|--------------|-------|
| Attract / find | Assumption: founder builds lists of 30-300 person sales teams. Validate: count list rows that pass ICP must-haves. | founder |
| Engage / convince | Assumption: outbound opens on first-meeting no-shows. Validate: positive reply rate by segment. | founder |
| Convert / capture | Evidence: site CTA is "Start a two-week pod pilot" (source: https://example.com/). | founder |
| Deliver / expand | Assumption: promise kept = pod show rate improves within two weeks and the pod still uses it in week three. Validate: pilot metric. | founder |

## Primary motion
Assumption: Outbound (founder-led). Validate: ask the last five customers how they first found us.

## Secondary motion
Evidence: Inbound content exists (source: https://example.com/blog, 6 posts). Time box: 60 days.

## Not this quarter
1. Product-led free tier. Reason: sales-assisted motion. Revisit: day 90.
2. Agency partners. Reason: disqualified segment. Revisit: next fiscal year.
3. Paid ads. Reason: message not proven. Revisit: after outbound clears its reply bar.

## Reality check
Assumption: last five wins came from outbound. Validate: tally first-touch source for each win.

## Elevator answer
Founder-led outbound to sales teams of 30-300 who lose first meetings to no-shows, converting through a two-week pod pilot.

## Open questions
- Where did each existing customer first hear of us? (owner: founder)
```

## icp.md (Chapter 2)

Required: Product one-liner, Must-haves, Signals, Disqualifiers, Titles, Examples, Personas, Stranger test, Open questions.

```markdown
# ICP card
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Product one-liner
Evidence: Scheduling and reminders that reduce no-shows for B2B sales teams (source: ./README.md).

## Must-haves
- Assumption: United States or Canada. Validate: check location of current customers.
- Assumption: 30-300 employees. Validate: compare against closed-won list.
- Evidence: uses HubSpot or Salesforce (source: src/integrations/ has only these two).

## Signals
- Assumption: hiring AEs or SDRs (careers page lists the role). Validate: fit rate of signal-sourced meetings.
- Assumption: public posts about no-shows. Validate: reply rate on those accounts.

## Disqualifiers
- Evidence: calendar reseller agencies (source: https://example.com/terms bans resale).
- Assumption: sales teams smaller than three. Validate: churn reasons.

## Titles
Include: Account Executive, SDR, Sales Manager, RevOps, Head of Sales.
Exclude: partner managers at agencies reselling calendars.

## Examples
Dream (3): Assumption: founder to name. Trap (3): Assumption: founder to name.

## Personas
| Role | Titles | Situation | Open with |
|------|--------|-----------|-----------|
| Champion | AE, Sales Manager | Assumption: booked first meetings turn into no-shows | No-shows before first calls |
| Economic buyer | Head of Sales | Assumption: owns team attainment | Attainment, tool sprawl |
| Blocker | IT, Security | Assumption: later deals need review | What integrates today |
| User | AE, SDR | Assumption: rejects another login | Works inside the CRM |

## Stranger test
Result: 4 of 5 must-haves are observable from outside. "Values reliability" removed. Fails: dream and trap examples missing.

## Open questions
- Which three customers are perfect wins and which three wasted time? (owner: founder)
```

## positioning.md (Chapter 2, Dunford canvas)

Required: Competitive alternatives, Unique attributes, Value, Who cares most, Market category, Open questions.

```markdown
# Positioning (Dunford canvas)
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Competitive alternatives
- Assumption: do nothing; the AE sends a calendar link and hopes. Validate: ask "what did you do after the last no-show?"
- Assumption: native calendar plus manual reminders.
- Evidence: generic schedulers (source: docs/comparison.md names two).

## Unique attributes
- Evidence: reminder workflows keyed to meeting type (source: src/reminders/rules.ts).
- Evidence: CRM handoff to HubSpot and Salesforce (source: src/integrations/).

## Value
Assumption: fewer no-shows, so more live first conversations without more dials. Validate: pilot show-rate change.

## Who cares most
Assumption: sales teams of 30-300 with real first-meeting volume. Validate: which segment converts pilots.

## Market category
Assumption: sales meeting reliability (not "AI calendar"). Validate: which phrase gets replies in outbound.

## Open questions
- Which alternative do lost deals choose most often? (owner: founder)
```

## evidence-log.md (Chapter 3)

Required: Claims, Conversations, Patterns, Anti-signals, Gate status, Open questions.

```markdown
# Evidence log
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Claims
| Id | Claim | Source | Status | What would flip it |
|----|-------|--------|--------|--------------------|
| C1 | AEs will switch tools for a better show rate | homepage hero | Assumption | 3 ICP AEs say show rate is not their problem |
| C2 | Sales managers buy; IT comes later | none | Assumption | First pilot stalls in security review |

## Conversations
| Id | Who (title, size band, how found) | Friend? | Problem in their words | Tried / paid | Ask and outcome | Hypothesis |
|----|-----------------------------------|---------|------------------------|--------------|-----------------|------------|
| (none logged yet) | | | | | | |

## Patterns
Assumption: none yet. Patterns need three or more independent conversations.

## Anti-signals
(none logged yet)

## Gate status
Conversations with ICP-fit non-friends: 0 of 8. With a real ask: 0 of 3. Positioning, packaging, and price bands stay Assumption.

## Open questions
- Who are five ICP-fit people we can talk to this week? (owner: founder)
```

## scoreboard.md (Chapter 4, 4DX)

Required: WIG, Lag measure, Lead measures, Quality guards, Demoted vanity, Definitions, Napkin math, Open questions.

```markdown
# Scoreboard
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## WIG
Assumption: create N ICP-fit opportunities by 2027-02-28. N: unknown (founder sets). Validate: baseline from CRM.

## Lag measure
Opportunities created (definition below). Baseline: unknown. Target: unknown. Deadline: 2027-02-28.

## Lead measures
1. ICP-fit meetings held per week.
2. Positive replies per week, ICP segment.

## Quality guards
- Share of meetings that are ICP-fit (guards lead 1).
- Show rate (guards lead 1).
- Pilot pods still using it in week three (deliver guard).

## Demoted vanity
Raw sends, sessions, follower count, AI drafts created.

## Definitions
- Lead: a named person at an account that passes all must-haves.
- ICP-fit: passes every must-have and hits no disqualifier.
- Meeting held: the prospect attended.
- Opportunity: ICP-fit, problem acknowledged, next step with a date.
- Closed-won: signed or paid pilot.

## Napkin math
ICP accounts (unknown) x contact rate (unknown) x positive reply (unknown) x meeting (unknown) x show (unknown) x opportunity (unknown). Win rate: unknown until about 20 closed decisions.

## Open questions
- What is the current monthly count at each stage? (owner: founder)
```

## offer.md (Chapter 5, with Sheridan "They Ask You Answer")

Required: Buyer, Situation, Promise, Mechanism, Proof, Ask, Risk reversal, Not for, Narrative spine, Objections, Big 5 backlog, Open questions.

```markdown
# Offer
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Buyer
Assumption: sales managers and AEs at 30-300 person B2B teams (see icp.md).

## Situation
Assumption: booked first meetings turn into no-shows. Validate: discovery incident beat.

## Promise
Assumption: more first meetings held, without more dials.

## Mechanism
Evidence: scheduling and reminder workflows built for sales meetings (source: ./README.md#features).

## Proof
Method proof only: two-week pod pilot measured on first-meeting show rate. No customer proof yet.

## Ask
Evidence: 20-minute fit call (source: https://example.com/ CTA). Hard ask: two-week pod pilot.

## Risk reversal
Pilot scoped to one pod; kill criteria shared before kickoff.

## Not for
Evidence: agencies wanting white-label (source: https://example.com/terms). Assumption: teams with no sales motion.

## Narrative spine
Sales teams do not have a calendar problem. They have a held-conversation problem. ... (120-150 words: situation, stakes, failing alternatives, approach, proof, ask, not for.)

## Objections
1. "We already use a scheduler." Generic tools do not treat sales no-shows as a revenue metric.
2. "Our AEs won't adopt." Pilot one pod; success is meetings held, not logins.

## Big 5 backlog
| Big 5 topic | Content task | Source |
|-------------|--------------|--------|
| Pricing and costs | What a pod pilot costs | pricing.md |
| Problems | Why we reject calendar resellers | icp.md |
| Comparisons | Calendar link and hope vs meeting reliability | positioning.md |
| Reviews and proof | How we measure show rate | offer.md Proof |
| Best-of / who it's for | Best fit: sales teams of 30-300 | icp.md |

## Open questions
- Which objection comes up first on real calls? (owner: founder)
```

## pricing.md (Chapter 6, with Khalsa COI)

Required: Who pays, Unit, Packaging, Land price, Expand path, Free policy, Cost to deliver, Cost of inaction, Discount rules, Experiment, Review date, Open questions.

```markdown
# Pricing
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Who pays
Assumption: Head of Sales (economic buyer). Users: AEs.

## Unit
Evidence: per seat per month (source: src/billing/plans.ts).

## Packaging
Included: reminders, CRM sync. Excluded: white-label, reseller terms.

## Land price
Evidence: pilot listed at $X (source: https://example.com/pricing). If no page: Assumption: pricing not set. Validate: two-package test.

## Expand path
Pod pilot, then per-seat annual for that pod, then more pods.

## Free policy
Time-boxed two-week pilot with an owner and an end date. No free forever.

## Cost to deliver
Evidence: SMS provider and LLM calls per reminder (source: src/notify/, infra/). Unit cost: unknown. Validate: last month's bill divided by reminders sent.

## Cost of inaction
COI = (hours lost to no-shows x loaded hourly cost x periods) + pipeline lost. Buyer's numbers only. No proposal without it.

## Discount rules
Depth cap: unknown (founder sets). Approver: founder. Trade for: annual term, case study, second pod.

## Experiment
Two-package test for 30 days. Kill: ICP managers accept the problem but refuse every paid pilot, naming budget only.

## Review date
2027-02-28.

## Open questions
- What did the last three buyers pay for a workaround? (owner: founder)
```

## channels.md (Chapter 7, appetite and no-gos from Shape Up)

Required: Now, Next, Not this quarter, Appetite, No-gos, Kill rule, Response promise, Capacity, Open questions.

```markdown
# Channels
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Now
- Primary: founder outbound email to ICP list.
- Supporting: none until the primary clears its reply bar.

## Next
- One article a week from a real situation, ending in a fit-call CTA (days 31-60).

## Not this quarter
| Item | Why not now | Revisit |
|------|-------------|---------|
| Podcast sponsorship | No proven message; hard to attribute | Day 90 |
| Agency partner program | Disqualified segment | Next fiscal year |
| Broad LinkedIn ads | Amplifies an unclear ICP | After reply bar clears |
| Launch-site listing | Audience mismatch | Only if motion becomes product-led |
| Conference booth | Follow-up capacity | After two quarters of cadence |

## Appetite
Outbound: 30 days, 6 hours a week.

## No-gos
No paid this cycle. No second persona. No automated sending.

## Kill rule
Redesign list gates if fewer than 70% of meetings are ICP-fit after at least 25 meetings. Owner: founder.

## Response promise
Positive reply: same-day acknowledgment, meeting proposed within one business day. Inbound demo: four business hours.

## Capacity
Outbound 6 h, follow-up 3 h, scoreboard 1 h per week. Total fits founder capacity: Assumption.

## Open questions
- How many hours a week can the founder give to GTM? (owner: founder)
```

## sales-spine.md (Chapter 8, SPIN)

Required: Discovery spine, SPIN map, Demo rules, Objections, Next-step standard, Handoff packet, Open questions.

```markdown
# Sales spine
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Discovery spine
1. Context: how do first meetings get booked today?
2. Incident: walk me through the last first meeting that no-showed.
3. Impact: what did that do to your week and the forecast?
4. Attempts: what have you tried, and what do you pay for it?
5. Ownership: who else feels this, who signs, who can block?
6. Success: what would make a pilot obviously worth it?
7. Next step: dated ask matched to trust.

## SPIN map
| Beat | SPIN (Rackham) | Time |
|------|----------------|------|
| Context | Situation | short |
| Incident | Problem | long |
| Impact | Implication | long |
| Success | Need-payoff | buyer says it |

## Demo rules
Only after impact and ownership. Restate their situation, show one high-stakes path, agree the pilot metric, then integrations. End with a fork: pilot path or not a fit.

## Objections
- "Send me information." Which decision does it support, and who else reads it?
- "Too expensive." Return to impact and COI, then the discount policy.

## Next-step standard
Counts: owner + date + shared purpose on a calendar. Does not count: "I'll ping you," "check our blog." Track next-step rate per call.

## Handoff packet
ICP fit and disqualifier check; problem story and quotes; people mapped; objections raised; demo shown; commercial posture; committed next step; landmines.

## Open questions
- Which calls so far ended with a dated next step? (owner: founder)
```

## cadence.md (Chapter 9)

Required: Owners, Daily triage, Weekly runbook, Friday scoreboard, Monthly review, Feedback tags, Handoff promises, Open questions.

```markdown
# Cadence
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Owners
Systems owner: founder. Seller: founder. Backup: Assumption: none yet. Validate: name an outside monthly reviewer.

## Daily triage
Tue/Thu, 15 min: queues against the response promise; fit triage with reject reasons; log anomalies; move one stuck handoff.

## Weekly runbook
Friday, 45 min. Cue: calendar block. Routine: scoreboard, bottleneck, experiments vs kill rules, one improvement, handoff review, decisions. Reward: a clean queue for next week.

## Friday scoreboard
1. ICP-fit meetings held (lead)
2. Positive replies, ICP segment (lead)
3. Share of meetings ICP-fit (quality)
4. Opportunities created (lag watch)
5. Pilots still in use in week three (quality, deliver)
Footnote: sends (demoted). Question: which number are we tempted to redefine?

## Monthly review
First Friday, 60 min: ICP drift, spine vs win/loss, capacity, refresh Now / Next / Not.

## Feedback tags
`#wrong-fit`, `#bad-messaging`, `#ops-broken`.

## Handoff promises
| Handoff | Trigger | Owner | Response time | Feedback path |
|---------|---------|-------|---------------|---------------|
| Inbound demo | form submit | founder | 4 business hours | tag + reason |
| Opportunity | ICP note + next step + date | founder | same day | back a stage if missing |

## Open questions
- Which day and time can the weekly block hold for four weeks? (owner: founder)
```

## ai-policy.md (Chapter 10)

Required: Judgment brief, Decision matrix, Autonomy dial, Refuse list, Human gates, Cost cap, Open questions.

The autonomy dial is this skill's name for the chapter's gate rules, set per task: `off` (no AI), `draft` (AI drafts, human edits and sends), `assist` (AI classifies or checks against a written rubric, human samples), `auto` (runs unattended with sampling, cost cap, and a pause switch). Prospect-facing output never goes above `draft` this quarter.

```markdown
# AI policy
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Judgment brief
GTM job: attract. Metric: share of list that is ICP-fit. Inputs: icp.md. Gate: founder samples 20 rows a week. Failure modes: wrong fit, invented facts. Not doing: automated sending.

## Decision matrix
| Idea | Impact | Readiness | Gate | Risk (5 = reversible) | Decision |
|------|--------|-----------|------|------------------------|----------|
| ICP classification assist | 4 | 5 | 5 | 5 | Pilot |
| Autopilot sending | 2 | 1 | 1 | 1 | Refuse |

## Autonomy dial
| Task | Level |
|------|-------|
| List classification | assist |
| Outbound drafts | draft |
| Sending | off |

## Refuse list
- No prospect-facing generation without a named reviewer.
- No invented customer stories or proof.
- No customer or prospect data in a tool without an agreement that covers it.
- No scraping that violates terms of service.
- No chatbot SDR this quarter.
- No measuring success by drafts created.
- No AI workload without a cost cap that stops it.
- No reopening a Not-this-quarter channel because generation got cheap.

## Human gates
Reviewer: founder. Sample rate: 20 rows a week. Stop authority: seller or founder, one message. Restart: after a clean sample.

## Cost cap
Evidence: LLM provider calls in src/ai/ (source: repo scan). Cap: unknown (founder sets) with a hard stop, not only an alert.

## Open questions
- What did AI usage cost last month? (owner: founder)
```

## one-pager.md (Chapter 11)

Required: Product, Motion, ICP, Evidence gate, Positioning, Offer, Pricing, Metric tree, Channels, Sales craft, Cadence, AI stance, Ninety-day success, Open questions. One to three lines per section. Write it last, from the other files.

```markdown
# Modern GTM one-pager
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Product
Scheduling and reminders that reduce no-shows for B2B sales teams.
## Motion
Primary: founder outbound. Secondary: inbound content (60-day box).
## ICP
Must-haves: US/CA, 30-300 employees, HubSpot or Salesforce. Top disqualifier: calendar resellers.
## Evidence gate
0 of 8 conversations, 0 of 3 asks. Everything below is Assumption until the gate passes.
## Positioning
Against "calendar link and hope" and generic schedulers: sales meeting reliability.
## Offer
More first meetings held, without more dials. Ask: two-week pod pilot.
## Pricing
Land: pilot (price not set). Expand: per-seat annual. Cost to deliver: unknown.
## Metric tree
Lag: opportunities created. Lead: ICP-fit meetings held. Guard: fit rate. Demoted: sends, sessions.
## Channels
Now: outbound email. Next: weekly article. Not: podcast, agencies, paid. Kill: under 70% fit after 25 meetings.
## Sales craft
Seven-beat discovery; next step = owner + date + purpose.
## Cadence
Friday 45 min, Tue/Thu triage 15 min. Owner: founder.
## AI stance
AI classifies and drafts; a person approves anything sent.
## Ninety-day success
Unknown target (founder sets). Redesign line: unknown.
## Open questions
- Ninety-day target and redesign line. (owner: founder)
```

## plan-90-day.md (Chapter 11)

Required: Days 1-30, Days 31-60, Days 61-90, Owners, Packet score, Risks, Review dates, Open questions.

```markdown
# 90-day plan
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Days 1-30
Focus: prove the primary channel and message; run 8 stranger conversations; install cadence. Exit check: quality bars defined; scoreboard live.

## Days 31-60
Focus: add one supporting bet; fix the worst handoff. Exit check: kill or redesign decision on the weakest experiment.

## Days 61-90
Focus: double down or cut; update ICP and spine from evidence; draft next quarter's Now / Next / Not. Exit check: packet v2; vanity still demoted.

## Owners
| Line | Owner | Backup |
|------|-------|--------|
| Outbound list and message | founder | outside reviewer |
| Friday scoreboard | founder | outside reviewer |

## Packet score
| Item | Score 1-5 |
|------|-----------|
| Motion clarity | 3 |
| ICP a stranger could use | 2 |
| Metric tree with demotions | 4 |
| Offer specificity | 3 |
| Channel kills written | 4 |
| Cadence on a calendar | 1 |
| AI refuse list | 4 |
| One-pager readable in 3 min | 4 |
Average 3.1 with a 1: not ready to ship. Fix cadence first.

## Risks
| Risk | Mitigation |
|------|------------|
| Founder reopens Not channels | Written revisit dates only |
| Vanity returns in a side deck | One scoreboard source |

## Review dates
Day 30: 2026-12-29 (v1.1). Day 60: 2027-01-28. Day 90: 2027-02-27.

## Open questions
- Who outside the company reviews the packet monthly? (owner: founder)
```
