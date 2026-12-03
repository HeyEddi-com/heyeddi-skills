---
name: heyeddi-gtm
description: "Go-to-market operating system for any product repo and its website, from the Modern GTM book series: motion, ICP and Dunford positioning, evidence log, scoreboard (WIG, lag, lead, quality), offer, pricing, channels, founder-led sales, weekly cadence, AI policy, one-pager and 90-day plan, written to .heyeddi/docs/gtm/. Drafts from the repo and site, marks every unproven claim as an assumption, and never invents customers or numbers. Also routes to the pack's other skills: site visibility, content, leads, outbound, growth, GTM agents. Use for GTM, positioning, ICP, launch plan, pricing, 'how do we get customers', or 'who is this for'."
version: 1.0.0
product-version: 3.18.0
author: HeyEddi-com
---

# HeyEddi GTM

The output is a GTM packet in `.heyeddi/docs/gtm/`: one markdown file per decision, then a one-pager and a 90-day plan. The repo and website say what the product does and claims. Only customers say what they want, so every claim about them is an `Assumption:` with a `Validate:` step until a real conversation backs it.

Paths starting with `scripts/` or `reference/` are relative to this skill's folder.

## Rules

- **Never** invent a customer, quote, logo, number, or price. Copy from a named source or write `unknown`.
- Every factual line starts with `Evidence:` (with a source path containing a slash, or a URL) or `Assumption:` (ending with `Validate:`). See `reference/repo-analysis.md`.
- The packet lives in `.heyeddi/docs/gtm/` only. Changing product code or site copy is a separate request (site copy: `heyeddi-site-visibility`).
- Founder decisions stay with the founder: targets, dream and trap accounts, price when none is published, discount depth, the weekly review slot. Write a default marked "founder sets" and an Open question.
- Drafts only. This pack never sends, posts, buys data, or scrapes against a site's terms.

## Pipeline

1. **Read what exists.** `.heyeddi/docs/gtm/` (do not overwrite founder edits: update them in place), `.heyeddi/product.md`, the README, docs, pricing and billing code, signup flow, analytics events, and the live site (GET only). Source table: `reference/repo-analysis.md`.
2. **Research the market.** Run `/last30days` on the buyer's problem and on the category with `--competitors` when that skill is installed. Findings are market signals with links, not customer evidence: `reference/research-signals.md` says where each one goes. List the saved run's signals with `python3 scripts/import_signals.py --match <topic> --since <date>`.
3. **Draft in spine order.** motion-map, icp, positioning, evidence-log, scoreboard, offer, pricing, channels, sales-spine, cadence, ai-policy. Decisions and rules per step: `reference/spine.md`. Required headings and filled examples: `reference/artifacts.md`.
4. **Stranger test** the ICP and write the result under `## Stranger test`.
5. **Compress last.** `one-pager.md`, then `plan-90-day.md`. Days 1-30 prove the primary channel and install the cadence (`reference/spine.md` section 11), and they also hold the validation tasks from every Open question.
6. **Check.** `python3 scripts/check_artifacts.py --project <repo> --check`. Exit 1 lists missing files and headings. Use `--present-only` while the packet is partial. Fix every error. Treat warnings (evidence without a source, placeholders, dashes) as work too.
7. **Report.** Files written, how many `Evidence:` and `Assumption:` lines (the checker counts them), whether the pitch gate below passes, and the founder's question list.

## Pitch gate

Before planning a launch, campaign, or sales push, these must exist or be waived with a logged assumption:

1. A primary motion is named in `motion-map.md`.
2. `positioning.md` has the Dunford canvas filled.
3. `icp.md` passes the stranger test: must-haves and disqualifiers.
4. `evidence-log.md` marks assumptions, or logs real conversations.
5. `scoreboard.md` has a WIG, a lag measure, at least one lead measure, and a quality guard.
6. `offer.md` has a promise and an ask.
7. `pricing.md` has a price posture, or "price not set" as an assumption.

## The rest of the pack

Each skill reads `icp.md`, `positioning.md`, and `offer.md` first when present.

| Need | Skill |
|------|-------|
| Found in Google and AI answers, site SEO | `heyeddi-site-visibility` |
| Posts from shipped work, content engine | `heyeddi-gtm-content` |
| Lead lists an agent can build and a human can trust | `heyeddi-gtm-leads` |
| One-to-one outbound, sequences, deliverability | `heyeddi-gtm-outbound` |
| North star, wedge, activation, retention, growth bets | `heyeddi-gtm-growth` |
| Designing and shipping a GTM agent or team of agents | `heyeddi-gtm-agents` |

A request like "get traffic to our sites" runs site visibility first, then content. "Get customers" runs this packet first. The pitch gate decides whether outbound or a launch is ready.

## Done when

`check_artifacts.py --check` exits 0, the pitch gate status is stated, and every Open question has an owner.
