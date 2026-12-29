# Content templates

The check reads this block. Paths are relative to `.heyeddi/docs/gtm/`. Each file must contain every heading listed as a `##` line. Drafts in `content/drafts/` must carry the front matter keys.

```json
{
  "required_files": [
    {"file": "content/voice.md", "required_headings": ["Who it's for", "Who it's against", "Category", "Proof posture", "Banned claims", "Words we use", "Words we never use", "Exemplars", "Who posts"]},
    {"file": "content/library.md", "required_headings": ["Rows", "Big 5 gaps"]},
    {"file": "content/pillars.md", "required_headings": ["Pillars", "Formats", "Off-limits angles", "Rotation"]},
    {"file": "content/calendar.md", "required_headings": ["Factory", "Buffer", "Calendar", "Handoff", "Measurement"]},
    {"file": "content/qa.md", "required_headings": ["Checklist", "Hard fails", "Known-bad suite", "Edit tags", "Log"]}
  ],
  "draft_front_matter": ["source", "pillar", "channel", "status"]
}
```

Unknown cells get `[NEED_DATA: question]`. Never fill a cell with a guess.

## content/voice.md

```markdown
# Voice and positioning for content

Version: v1, YYYY-MM-DD. Frozen until YYYY-MM-DD.
Core positioning: ../positioning.md (read first)

## Who it's for
## Who it's against
## Category
(the words a buyer types into search)
## Proof posture
(named metrics with source and permission / mechanisms / anonymized patterns / marked opinion)
## Banned claims
- (at least three, each able to fail a draft in ten seconds)
## Words we use
## Words we never use
## Exemplars
- Good: ...
- Almost: ...
## Who posts
(author, channel, pillars each author covers)
```

## content/library.md

```markdown
# Pain and proof library

## Rows

| ID | Type | Statement (job story for pains) | Source (link) | Flag (green, yellow, red) | Pillar |
|---|---|---|---|---|---|
| PAIN-01 | Pain | When ..., I want to ..., so I can ... | | | |
| PROOF-01 | Proof | | | | |
| HYP-01 | Hypothesis | (planned; "testing" only) | | red | |

## Big 5 gaps
(cost, problems, comparisons, reviews, best-of: which have no rows)
```

## content/pillars.md

```markdown
# Pillar map

Version: v1, YYYY-MM-DD

## Pillars

| Pillar (audience job) | Rhetorical formats | Default platform format | Example angle | Library rows | Steward |
|---|---|---|---|---|---|
| | | | | | |

Stress tests per pillar (positioning, three rows, three angles): pass or fail, and the fix.

## Formats
- Rhetorical: story, teardown, how-to, opinion, proof.
- Platform: LinkedIn text, text plus image, document carousel, native video, article; X post or thread; short blog post; changelog line.

## Off-limits angles
| Pillar | Do not drift into |
|---|---|
| | |

## Rotation
(weekly order, for example: how-to early week, proof midweek, opinion only with a real thesis)
```

## content/calendar.md

```markdown
# Content calendar

## Factory
- Day and time:
- Posts per week:
- Agenda: outline 20 / draft 25 / QA 30 / schedule 10 / buffer and top tag 5

## Buffer
- Approval rate (current):
- Drafts per week = posts per week ÷ approval rate, plus surplus:
- Buffer floor (approved posts ahead):
- Below the floor we pause:

## Calendar

Status chain: idea → outlined → drafted → qa_passed → scheduled → published → measured. Only `qa_passed` may be scheduled.

| Date | Pillar | Format | Channel | Status | Draft file | Source links | Owner | Approver | Published link |
|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | | |

Pillar mix (count per pillar, last 30 days):

## Handoff
- Who replies: the person named on the post, never an agent
- How fast:
- Logged where:
- When sales takes over:

## Measurement

| Post | Date | Pillar | Format | Channel | Leading (saves, sends, ICP comments) | Lagging (conversations, signups, installs) | Decision (keep, tweak, kill) |
|---|---|---|---|---|---|---|---|

Anti-metrics we do not optimize:
Kill criteria (written before results):
This cycle's one change (dated, review date):
Overrides (date, draft, reason):
```

## content/qa.md

```markdown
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
9. Repo prose rules pass: `verify_prose.py --check --glob '.heyeddi/docs/gtm/content/**/*.md'` from the `heyeddi-design` skill when it is installed; otherwise check by hand for dashes and hype words

## Hard fails
Banned claims, invented proof, unsourced metrics, plans written as results, generic openers left in, off-pillar applause bait, shipped-work claims with no link. Any hard fail: revise or kill.

## Known-bad suite
1. (unsourced metric draft)
2. (plan written as result draft)
3. (filler draft)
All three must fail every run.

## Edit tags
generic opener, banned claim, missing proof, unsourced metric, plan as result, weak CTA, off-pillar, tone drift.

## Log

| Date | Draft file | Decision (pass, revise, kill) | Edit tags | Checked by | Approved by (human) |
|---|---|---|---|---|---|

Approved / drafted this week, target ratio:
Top tag and the prompt-pack change it triggers:
Prompt-pack versions (date, change, why):
```
