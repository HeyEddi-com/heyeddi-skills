# Lead research templates

Paths are relative to `.heyeddi/docs/gtm/`. A checker reads the block below: `lead_columns` is the header row of `leads/leads.csv`, in order, and each file in `required_files` must exist and contain every listed heading (any level).

```json
{
  "lead_columns": [
    "full_name",
    "title",
    "company",
    "company_domain",
    "location",
    "ring",
    "linkedin_url",
    "email",
    "email_status",
    "signals",
    "signal_status",
    "funding_stage",
    "source",
    "last_enriched_at",
    "customer_flag",
    "do_not_contact",
    "icp_score",
    "why_score",
    "contact_complete",
    "status",
    "contacted_at",
    "outcome",
    "notes"
  ],
  "required_files": [
    {"file": "leads/icp-card.md", "required_headings": ["Must-haves", "Signals", "Disqualifiers", "Titles", "Dream examples", "Trap examples", "Sources"]},
    {"file": "leads/schema.md", "required_headings": ["Email policy", "Fields", "Source map", "Keys", "Forbidden sources", "Retention"]},
    {"file": "leads/gold-set.md", "required_headings": ["Version", "Labels", "Economics", "Changelog"]},
    {"file": "leads/brief.md", "required_headings": ["Goal", "Owner", "Memory", "Tools", "Loop", "Never", "Stops", "Output", "Evaluation"]},
    {"file": "leads/leads.csv", "required_headings": []},
    {"file": "leads/run-log.md", "required_headings": ["Runs"]},
    {"file": "leads/scoring.md", "required_headings": ["Method", "Rule gate", "Points", "Threshold", "Rationale", "Calibration"]},
    {"file": "leads/review-queue.md", "required_headings": ["Reviewer note", "Queue"]},
    {"file": "leads/eval.md", "required_headings": ["Rubric", "Samples", "Changes"]},
    {"file": "leads/runbook.md", "required_headings": ["Owner", "Daily", "Weekly", "Metrics", "Pause rules", "Retention"]}
  ]
}
```

## Lead schema (`leads/leads.csv`)

One row per person. `UNKNOWN` is a valid value for any field marked "UNKNOWN allowed". Booleans are `true` or `false`. Dates are `YYYY-MM-DD`; datetimes are ISO 8601.

| Column | Required | Meaning |
|---|---|---|
| full_name | yes | The person. |
| title | yes, UNKNOWN allowed | Role, from the source of record in the source map. Changes need a URL. |
| company | yes | Account name as written by the company. `Independent` for someone who works alone (see `profile_url`). |
| company_domain | yes, account key | Dedupe key. Row is rejected if missing. |
| location | yes, UNKNOWN allowed | Geography for must-haves and the legal floor. |
| ring | yes | Which search ring found the row (for example `1-network`, `2-city`). `0-provided` for a list the user gave. |
| linkedin_url | optional | Added by a person during review only. Never read by the agent. |
| email | later | Only from an allowed source. Never built from a naming pattern. |
| email_status | if email exists | `valid`, `invalid`, `catch-all`, `unknown`. From a verification service, never the model. |
| signals | yes, empty allowed | Each signal as `description \| url \| YYYY-MM-DD`, separated by `;`. |
| signal_status | per signal | `verified`, `unverified`, `stale`, in the same order as `signals`. |
| funding_stage | optional | UNKNOWN unless a source URL is attached. |
| source | yes | Where the row was discovered. `provided:<list> YYYY-MM-DD` for a list the user gave. |
| last_enriched_at | yes | When a cell was last filled or confirmed from a source. A rerun that finds nothing leaves it. |
| customer_flag | yes | From the CRM only. `UNKNOWN` until the CRM is checked. |
| do_not_contact | yes | Checked before every run. Survives row deletion (keep it in `suppress.csv`). `UNKNOWN` until checked. |
| icp_score | after scoring | 0 to 100. Empty until a scorer exists. 0 means rule-gate fail. |
| why_score | with icp_score | One-line citation of ICP lines behind the score. |
| contact_complete | yes | Can the team reach this person today. Never affects icp_score. |
| status | yes | `new`, `reviewed`, `rejected`, `do-not-contact`, `sent-to-seller`. |
| contacted_at | once outreach starts | Date of first contact by a human. |
| outcome | once outreach starts | `no reply`, `reply`, `meeting`, `not a fit`. |
| notes | no | Human comments only. No agent-found facts. |
| profile_url | optional extra column | A public profile (code host or the person's own site) for someone whose `company` is `Independent`. It is the person key when `linkedin_url` is empty, and the account key when there is no company domain. Never a source of email on GitHub. |
| provided_fields | optional extra column | Fields whose values came from a list the user gave, `;`-separated. Enrichment never overwrites them. Written by `import_list.py`. |

**Email policy** (two lines at the top of `leads/schema.md`):

1. We never invent emails or phone numbers.
2. A lead may enter the review queue with email UNKNOWN if fit and evidence fields are complete.

**Source map line format:**

```text
field -> primary source -> fallback source -> if both fail -> UNKNOWN (or reject row)
```

**Keys:** account `company_domain`; person `linkedin_url` if a person added one, else normalized `full_name` + `company_domain`; `email` as a helper. On a key match: do not append, never overwrite a human-edited field.

Row checks: `python3 scripts/check_leads.py --project <repo> --check`. Its `unknown` counts per field are the enrichment to-do list.

## Suppress list (`leads/suppress.csv`)

```csv
value,reason,added_at
customer-domain.com,customer,YYYY-MM-DD
person@company.com,asked not to be contacted,YYYY-MM-DD
```

One domain or email per line. A domain also blocks its subdomains. Loaded on every run and every import. Rows here are never deleted by retention.

## Inbox (`leads/inbox/<list>.csv`)

Staged rows from a list the user gave: the lead columns plus `provided_fields`, written by `import_list.py --format csv`. `full_name` and `company_domain` may still be `UNKNOWN` here (check with `check_leads.py --staging`). Rows move to `leads.csv` once they pass without `--staging`.

## ICP card (`leads/icp-card.md`)

```markdown
# ICP card v1 (YYYY-MM-DD)
Built from: icp.md vX, offer.md vX
Owner:

## Product one-liner
## Must-haves
- <line> | why it is a must | how to check from outside
## Signals
- <line> | freshness window | source
## Disqualifiers
- <line> | example
## Titles
Include: ...
Exclude: ...
## Dream examples
1. 2. 3.
## Trap examples
1. 2. 3. (and why each looks right but is wrong)
## Sources
Allowed per line; lines only a human may check by hand.
## Known gaps
- <gap> | date to fill
## Proposed ICP changes
- <change for icp.md> | evidence
```

## Gold set (`leads/gold-set.md`)

```markdown
# Gold set

## Version
v1, YYYY-MM-DD, labeled by <human>, ICP card vX

## Labels
| # | Lead (role, company size, what you saw) | Source URL | Label | Why (cites a must-have, signal or disqualifier) |
|---|---|---|---|---|
| 1 | | | strong / weak / reject | |

## Economics
Minutes spent: | Strong count: | Minutes per strong lead:
Where the minutes went (hunting / filling / debating):

## Disagreements
Second labeler rows that differed, and the card change each caused.

## Changelog
- v2: <one line>
```

Floor: 10 rows, at least 3 `reject`, at least 1 trap-shaped account.

## Agent brief (`leads/brief.md`)

```markdown
# Lead research brief vX.Y

## Owner
Owner: | Backup:
## Goal
Write accepted ICP leads to leads/leads.csv. Accepted = required fields present
(UNKNOWN where allowed), no disqualifier, keys unique, URL and date for every
claimed signal. Do not send anything.
## Memory
icp-card.md vX, schema.md vX, disqualifiers, customer and suppress domains file.
## Tools
Allowed: ... Forbidden: email send, social posting, CRM writes, sites whose
terms forbid automated collection, anything behind a login.
## Loop
1. Suppress check (match: halt and flag)
2. Disqualifiers and must-haves (fail: log reject)
3. Required fields from source map (else UNKNOWN)
4. Signals with URL and date (older than window: no timing credit)
5. Keys (duplicate: log and skip)
6. Write row and log
## Never
Invent emails, phones, titles, funding or signals. Guess an email from a
pattern. Fill icp_score before a scorer exists.
## Stops
First supervised run: <N accepted> or <minutes>.
Later runs: <N accepted> or <minutes>.
Always: <spend cap>; 5 rows in a row failing checks; any customer or suppress domain.
## Output
Rows plus a run-log entry.
## Evaluation
Before any run larger than 10, a human scores 10 rows with the rubric.
```

## Stop rules

| Dimension | Rule | Default from the book |
|---|---|---|
| Count | Stop at N accepted rows (not written rows) | 10 on a first supervised run, 25 later |
| Time | Stop after N minutes | 30 first run, 40 later |
| Budget | Halt at a spend cap (an alert does not count) | Set per team; the book's example is USD 15 |
| Errors | Stop after N rows in a row fail schema or write checks | 5 |
| Policy | Halt on any customer or suppress domain | Always |

Write-time checks: keys present and unique; required fields filled; every signal has a URL and date; the page supports the claim and the date; `source` filled; disqualifier check logged.

## Run log entry (`leads/run-log.md`)

```markdown
## Runs
### YYYY-MM-DD HH:MM, owner
Brief vX.Y | stops: ...
Stop reason: count / time / budget / errors / policy
Written: | Rejected (reasons): | Duplicates: | Spend:
Import (provided lists): file | staged | rejected (reasons) | duplicates | unmapped columns
Enriched: cells filled | cells still UNKNOWN | conflicts with provided values (URL)
Incidents (fabrication, policy), even if 0:
After read-through: rows moved to reject:
Anomaly:
```

## Scoring rubric (`leads/scoring.md`)

Hybrid shape. Weights are the team's own; the shape is fixed.

| Step | Rule |
|---|---|
| Rule gate | Any disqualifier or missing must-have: score 0, not ranked |
| Firmographic points | Points for position in the size band and other must-have fit |
| Signal points | Only for `verified` signals inside the freshness window (default 90 days) |
| Title points | Include list scores higher than adjacent titles |
| Model adjustment | Optional, capped (book example: 10 points), must cite ICP lines |
| Cap and floor | Bound the total so no row gets an invented 98 |
| Not scored | Brand fame, filled-cell count, contactability |

Threshold section: the line, the bands (book example: act at 70+, later 55 to 69, ignore below 55), a one-paragraph rationale from gold-set calibration, and a revisit date.

Calibration section: the gold set scored and sorted, with each label next to its score.

## Lead quality rubric (`leads/eval.md`)

| Dimension | 0 | 1 | 2 |
|---|---|---|---|
| Factual accuracy | Invented or wrong | Minor issues | Solid |
| ICP fit | Clear miss | Weak | Strong |
| Next step | Cannot act | Partial | Ready for the next step |
| Brand risk | Dangerous | Mildly off | Safe |

Sample 10: 5 top, 3 near threshold, 2 random. Ship bar: mean 6 or more out of 8, zero accuracy zeros, two clean samples in a row from different runs. Per sample record: date, brief/schema/gold-set versions, method, mean, accuracy zeros, top error class, the one change.

## Review queue (`leads/review-queue.md`)

```markdown
## Reviewer note
How to sort and filter. What the score means and does not mean. UNKNOWN email
is expected. Reject vs do-not-contact. Feedback: one channel, tags
#wrong-fit #bad-evidence #suppress.

## Queue
Threshold: | Later band: | Revisit date: | Reviewer today: | Timebox: 20 min
| rank | score | why_score | name | title | company | signal (URL, date) | missing fields | contact_complete | status | owner |
|---|---|---|---|---|---|---|---|---|---|---|
```

## File skeletons

The checker requires these headings. The sections above say what goes under each one.

`leads/schema.md`:

```markdown
# Schema (vN, YYYY-MM-DD)
## Email policy
## Fields
## Source map
## Keys
## Forbidden sources
## Retention
```

`leads/scoring.md`:

```markdown
# Scoring (vN, YYYY-MM-DD)
## Method
## Rule gate
## Points
## Threshold
## Rationale
## Calibration
```

`leads/eval.md`:

```markdown
# Eval (vN, YYYY-MM-DD)
## Rubric
## Samples
## Changes
```

`leads/runbook.md`:

```markdown
# Runbook (vN, YYYY-MM-DD)
## Owner
## Daily
## Weekly
## Metrics
## Pause rules
## Retention
```
