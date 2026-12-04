---
name: heyeddi-gtm-outbound
description: "Plans and drafts one-to-one outbound without getting banned, from the Modern GTM Operator Track book 5: outbound math and offer, triggers and list quality, research without a vendor, message architectures, sequences with stop rules, sender reputation and deliverability (SPF, DKIM, DMARC, ramp, bounce rules), phone and WhatsApp, social DMs, events, and reply ops. Turns last30days signals (a person's post, a company's job posting) into triggered messages with the source link. Writes to .heyeddi/docs/gtm/outbound/ and checks every draft. Never sends: a person sends. Use for cold email, LinkedIn or X messages, outreach sequences, deliverability, or 'message people about X'."
version: 1.0.0
product-version: 3.19.1
author: HeyEddi-com
---

# HeyEddi GTM outbound

Good outbound is one person, one reason, one ask. The reason is a real trigger with a link. The agent researches and drafts; a person reads, approves, and sends.

Paths starting with `scripts/` or `reference/` are relative to this skill's folder.

## Rules

- **Never** send, schedule, connect, like, reply, or DM, by email, social, SMS, or WhatsApp, and never through the user's signed-in sessions. Hand approved drafts to the person who sends.
- **Never** invent a result, customer, number, mutual contact, or personal detail. A first line that cites a post needs the post's `signal_url` on the row.
- **Never** write to everyone in a thread, guess an email, or skip the opt-out and sender lines.
- Read `.heyeddi/docs/gtm/icp.md` and `offer.md` first. If either is missing, run `heyeddi-gtm` first, or stop and say so. Start the list from `leads/leads.csv` when it exists.
- Legal notes in the playbook are a dated summary, not legal advice. Record each recipient's region; the law follows the recipient.
- No vendor names in the files: tool categories only, as the book does.

## Pipeline

Follow `reference/playbook.md` in order. File templates: `reference/templates.md`.

1. `outbound/economics.md`: cohort math, costs, the offer.
2. `outbound/triggers.md` and `outbound/list-slice.csv`: trigger types, rings, suppression.
3. `outbound/research-table.md` and `outbound/insight-cards.md`: what each row may use as evidence.
4. `outbound/tool-map.md` and `outbound/architectures.md`: message architectures A, B, C, the opt-out line, the sender line, the denylist.
5. **Draft** one JSON line per row into `outbound/drafts/<batch>.jsonl`: `{"row": {...}, "channel", "architecture", "status": "draft", "body", "evidence_used", "personalization_claimed"}`. Use `"status": "skip"` when the row lacks role or company.
6. **Auto-check every draft:** `python3 scripts/check_messages.py --project <repo> --check`. Hard fails (missing signal link, banned words, no opt-out, over length, links in a first WhatsApp message) block the batch. Fix them, then write `outbound/qa-report.md` for the human sample.
7. `outbound/sequence.md`, `outbound/deliverability.md`, `outbound/reply-ops.md`.
8. Check the files: `python3 scripts/check_artifacts.py --project <repo> --check`.

## Signals from last30days

A person's public post about the problem, or a company's job posting for the role, is a trigger. Store `trigger`, `trigger_source`, `trigger_date`, and `signal_url` on the row, then use Architecture B (Signal -> Offer). List the saved run's signals with `python3 scripts/import_signals.py --match <topic> --since <date>`. What a signal is worth and the signed-in limits: `reference/research-signals.md`.

## Handing drafts over

When drafts pass the check and a person approved the batch in `qa-report.md`, give them the drafts as files. If an email connector is available and the person asks, you may create *drafts* in their mailbox. Never send them.

## Done when

Both checkers exit 0, `qa-report.md` records the decision, and the report says how many drafts are ready, how many were skipped, and what a person must do before sending (domain authentication, ramp).
