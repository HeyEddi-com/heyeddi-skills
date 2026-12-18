# Outbound templates

Paths are relative to `.heyeddi/docs/gtm/`. A checker reads the block below. Each file in `required_files` must exist and contain every listed heading. `message_rules` holds only limits the book states. `list_columns` is the header row of `outbound/list-slice.csv`; `consent_log_columns` is the header row of `outbound/consent-log.csv` when phone or WhatsApp is used.

```json
{
  "required_files": [
    {"file": "outbound/economics.md", "required_headings": ["Cohort math", "Costs", "Offer", "Assumptions"]},
    {"file": "outbound/triggers.md", "required_headings": ["Trigger types", "Include and exclude", "Rings", "Suppression", "Reject log"]},
    {"file": "outbound/list-slice.csv", "required_headings": []},
    {"file": "outbound/research-table.md", "required_headings": ["Waterfall", "Column decisions", "Email status", "Allowed evidence"]},
    {"file": "outbound/insight-cards.md", "required_headings": ["Cards"]},
    {"file": "outbound/tool-map.md", "required_headings": ["Tool map"]},
    {"file": "outbound/architectures.md", "required_headings": ["Architecture A", "Architecture B", "Architecture C", "Chooser", "Opt-out line", "Sender line", "Denylist"]},
    {"file": "outbound/qa-report.md", "required_headings": ["Batch", "Hard fails", "Soft fails", "Decision"]},
    {"file": "outbound/sequence.md", "required_headings": ["Channel choice", "Touches", "Stop rule", "Suppression", "Branches", "Enrollment checklist"]},
    {"file": "outbound/deliverability.md", "required_headings": ["Sending domain", "Authentication", "Daily cap and ramp", "Bounce rule", "Legal basis by region"]},
    {"file": "outbound/reply-ops.md", "required_headings": ["Reply taxonomy", "Experiment", "Approval record"]}
  ],
  "list_columns": ["person", "role", "company", "domain", "ring", "region", "trigger", "trigger_source", "trigger_date", "fit_note", "source", "best_channel", "language", "legal_basis", "email", "email_status", "signal_url", "theme_id", "status"],
  "consent_log_columns": ["name", "number", "region", "agreed_to", "how", "when", "source"],
  "message_rules": {
    "max_words": 120,
    "max_words_channel": "email",
    "max_chars_short": 300,
    "max_chars_short_channels": ["linkedin", "x", "whatsapp", "dm"],
    "asks_per_message": 1,
    "opt_out_line_in_first_message": true,
    "sender_line_in_first_message": true,
    "signal_url_required_for": ["architecture_b", "saw your", "loved your"],
    "evidence_used_required_when_personalized": true,
    "whatsapp_first_message_links": 0,
    "follow_ups_max": 1,
    "follow_up_min_days": 7,
    "optional_close_touch_day": 14,
    "suppress_days_after_last_touch": 90,
    "suppress_after_no": "permanent",
    "event_follow_up_within_hours": 24,
    "role_recheck_days": 30,
    "qa_batch_size": 25,
    "qa_human_sample_pct_above_batch": 20,
    "qa_soft_pass_pct": 80,
    "qa_hard_fails_allowed": 0,
    "insight_cards_min": 10,
    "approver_reads_min": 10,
    "bounce_pause_pct_per_send_day": 2,
    "spam_rate_max_pct": 0.3,
    "spam_rate_target_pct": 0.1,
    "unsubscribe_honor_business_days_us_ca": 10,
    "bulk_unsubscribe_honor_days": 2
  }
}
```

## Message template (`outbound/architectures.md`)

Rules every draft obeys:

- Length: under about 120 words for email. Under 300 characters for LinkedIn, X, WhatsApp and any DM. Shorter is usually better.
- One ask. No fallback ask. No call stacked on a resource.
- Trigger line: a first line that cites a signal ("saw your post...") needs a stored `signal_url`. Without one, use Architecture A category framing.
- Field-or-cut: every relevance clause points at a stored field, or it is deleted.
- Opt-out line and sender line in every first message, in the reader's language.
- No invented results, customers, percentages, events, mutual friends or personal details.
- WhatsApp first message: no links.

```markdown
# Architectures (frozen YYYY-MM-DD)

## Architecture A
Problem -> Proof -> Ask. For thin evidence. Category framing only.
Owner: | Required fields: role, company | Ask: <one>
Hook: <problem the category recognizes>
Proof: <what the product does, or the artifact>
Examples: 5 human-written

## Architecture B
Signal -> Offer. Requires signal_url.
Owner: | Required fields: role, company, signal_url, signal_summary | Ask: <one>

## Architecture C
Artifact -> Ask. Proof is something usable now.
Owner: | Required fields: role, company | Ask: <one>

## Chooser
- signal_url present -> B allowed
- else theme_id present -> A with that theme's hook
- else -> A role-only, or C

## Opt-out line
- en: If this isn't relevant, just say so and I won't follow up.
- es: Si no te interesa, dímelo y no vuelvo a escribirte.

## Sender line
Name, company, city. Postal address where the region requires it.

## Denylist
circling back, synergy, quick bump, loved your thoughts on, ...
```

**Drafting output per row** (JSON, one object per draft):

```json
{"status": "draft", "architecture": "A", "body": "...", "evidence_used": ["role", "company"], "personalization_claimed": false}
```

Return `"status": "skip"` and no body when the row has no role or no company.

**Auto-checks on 100% of drafts:**

- "loved your" or "saw your" in the first line requires `signal_url`
- `personalization_claimed: true` requires non-empty `evidence_used`
- every field in `evidence_used` exists in the row
- ban list hit (podcast, kids, dog, church, "met at", "great talk", and the denylist) flags the draft
- exactly one ask, matching the architecture
- opt-out line present in the recipient's language
- word or character limit for the channel

## QA report (`outbound/qa-report.md`)

```markdown
## Batch
Batch N, YYYY-MM-DD, 25 drafts, architectures used:
Human read: all (25) / sample % + flagged

## Hard fails
fabrication | empty evidence_used with personal claim | creep | missing opt-out |
more than one ask | off-ICP. Count each. Any > 0: batch held, cause, fix.

## Soft fails
tone | length | weak hook | denylist. Pass rate (only after zero hard fails):

## Decision
held / advanced. Reviewer:
```

## Sequence file (`outbound/sequence.md`)

```markdown
## Channel choice
Email first when an address is published. Social message where the person
talks about work. WhatsApp / Telegram / SMS only when the business invites it.
One channel per person per week.

## Touches
| Day | Channel | Job of the touch | Drafted by | Sent by |
|---|---|---|---|---|
| 0 | best channel | trigger, relevance, one ask, opt-out | agent | human |
| 7+ | same channel, same thread | new proof or the artifact; same opt-out | agent | human |
| 14 (optional) | same channel | ask permission to close, then close | agent | human |

## Stop rule
Stop all remaining touches, on every channel and tool, on any reply, bounce,
unsubscribe or "no", spam complaint, booked meeting or manual removal.
Out-of-office pauses. No per-touch stop conditions.

## Suppression
After last touch: 90 days. After "no": permanent, every channel.
Steward: | Source of truth: | Sync schedule:

## Branches
Positive: named human replies same business day.
Objection: human edits a prepared answer; objection logged.
Referral: human writes to the referred person, naming the referrer.
Reply owner by segment and time zone:

## Enrollment checklist
- [ ] passed fit
- [ ] passed suppression in the last 24 hours
- [ ] has the fields its architecture requires
- [ ] from a QA'd batch with zero hard fails
- [ ] legal basis recorded for its region
```

## Deliverability checklist (`outbound/deliverability.md`)

```markdown
## Sending domain
Main mailbox / separate outreach domain or subdomain. Reason:
Never the domain that carries invoices and customer mail. One outreach domain,
not many lookalikes. Its website points to the real one.

## Authentication
- [ ] SPF set up
- [ ] DKIM set up
- [ ] DMARC published (p=none allowed)
- [ ] From domain aligned with SPF or DKIM
- [ ] Valid forward and reverse DNS; TLS (handled by an established mail provider)
- [ ] Test message shows SPF, DKIM, DMARC PASS (saved)
- [ ] Postmaster dashboard set up for the domain
- [ ] Spam rate below 0.3%, target below 0.1%
- [ ] Bulk only (about 5,000+/day to personal accounts at one provider):
      one-click unsubscribe, visible unsubscribe link, honored within 2 days

## Daily cap and ramp
Cap per mailbox for new people: (no more than can be answered by hand the same day)
Provider ceiling for reference (not a target):
Ramp: a handful per day, hold one week, raise only with zero bounces and complaints.
Warm-up: real conversations on the mailbox for a couple of weeks first.

## Bounce rule
Send only to verifier-valid or self-published addresses.
Bounces above 2% on one send day: stop, re-verify the batch. Applied by:
Hard bounce on a published address: mark row, do not retry.
Complaint rise or reply drop with no copy change: pause, check authentication and dashboard.

## Opt-out
- [ ] Opt-out line in every first message
- [ ] "no thanks" test reply suppressed the same day, every channel

## Legal basis by region
| Region | Law | Basis used | Record kept (screenshot, notice, test) |
|---|---|---|---|
| US | CAN-SPAM | | postal address, opt-out works 30 days, honored within 10 business days |
| Canada | CASL | | dated screenshot of the published address; unsubscribe within 10 business days |
| EU / UK | GDPR + ePrivacy / PECR | | balancing test; Article 14 notice by first message |
| Mexico | LFPDPPP (2025) | | published privacy notice linked in messages |
Not legal advice. Checked November 2026. The law follows the recipient.
```

## Reply ops (`outbound/reply-ops.md`)

```markdown
## Reply taxonomy
| Class | Action |
|---|---|
| Positive | named human replies the same day |
| Soft yes | dated follow-up |
| Objection | edited answer; log objection |
| Referral | human writes, names referrer |
| Negative | suppress every channel the same day |
| Out of office | pause |
| Noise | weekly review |

## Experiment
Hypothesis: | Population (signal rows only, random split): | Metric:
Hold constant: | Guardrail: unsubscribes, complaints | Stop N (written before send):
Result so far: | Call: too small / continue / stop

## Approval record
Approver: | Date: | Batch:
- [ ] zero hard fails in both QA batches
- [ ] one ask, opt-out and sender line in every first message
- [ ] no terms-of-service circumvention; nothing automated on social or WhatsApp
- [ ] suppression applied
- [ ] SPF, DKIM, DMARC pass
- [ ] cap far below provider limit; bounce rule written
- [ ] opt-out honored same day, every channel
- [ ] postmaster dashboard set up
- [ ] legal basis per region
- [ ] consent logged for every phone / WhatsApp / SMS contact; do-not-call lists checked
- [ ] stop rule and shared suppression active in every tool
- [ ] the artifact behind the ask exists today
- [ ] at least 10 drafts read by the approver, risky ones first
Signature:
```

## File skeletons

The checker requires these headings. The sections above say what goes under each one.

`outbound/economics.md`:

```markdown
# Economics (vN, YYYY-MM-DD)
## Cohort math
## Costs
## Offer
## Assumptions
```

`outbound/triggers.md`:

```markdown
# Triggers (vN, YYYY-MM-DD)
## Trigger types
## Include and exclude
## Rings
## Suppression
## Reject log
```

`outbound/research-table.md`:

```markdown
# Research table (vN, YYYY-MM-DD)
## Waterfall
## Column decisions
## Email status
## Allowed evidence
```

`outbound/insight-cards.md`:

```markdown
# Insight cards (vN, YYYY-MM-DD)
## Cards
```

`outbound/tool-map.md`:

```markdown
# Tool map (vN, YYYY-MM-DD)
## Tool map
```
