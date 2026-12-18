---
source:
  - https://github.com/HeyEddi-com/heyeddi-skills/pull/60
  - https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.8.20
pillar: Bills nobody priced
channel: linkedin
status: draft
format: story
proof: [PROOF-01, PROOF-02, PROOF-03]
cta: comment prompt
voice_version: v1
---

## Hook options

1. A barely used project hit over 30 million Firestore reads a day.
2. The bill passed 1,000 USD before anyone priced the change that caused it.
3. Terraform never shows you what a Firestore query costs.

## Draft

A barely used project hit over 30 million Firestore reads a day.

The bill passed 1,000 USD. No single change looked expensive. A listener with no limit. A read on a timer. A read inside a loop.

Nothing priced those changes before they merged. Usage-based cost never shows up in Terraform, so plan review could not catch it.

So the agent now prices the branch before merge.

estimate_change_cost.py reads the diff and looks for cost drivers: Firestore reads per day, min instances, model calls, cron, CI runners, polling. Each finding gets a low to high monthly range and a cheaper option.

Above 1,000,000 Firestore reads a day it fails the check, whatever the dollar total says. Over the project budget, the agent stops and asks you.

It makes no cloud or pricing API calls. The estimates are only as good as the usage numbers you give it, and a billing alert is still your runtime backstop.

It is in HeyEddi Skills v3.8.20, free.

What is the cheapest query your team ever shipped that turned out not to be cheap?

## Claim map

| Claim | Source |
|---|---|
| Over 30 million reads a day on a barely used project | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |
| Bill passed 1,000 USD | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |
| Listener with no limit, read on a timer, read inside a loop | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 (detector list; assumption that these were the causes, see Uncertainties) |
| Nothing priced the change; usage cost not in Terraform | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |
| Diff scan, driver list, monthly range, cheaper option | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |
| Fails above 1,000,000 reads a day by default | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |
| Over budget the agent asks | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |
| No cloud or pricing API calls; estimates depend on usage assumptions; alert is the backstop | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |
| Released in v3.8.20 | https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.8.20 |
| Free | README.md line 5 ("free, public") |

## Uncertainties

- PR 60 says "a few decisions about Firestore reads" caused the bill; it does not say they were exactly a limitless listener, a timer and a loop. Those are the detector's categories. NEED_PROOF: founder confirms the causes, or line 3 becomes "The detector now looks for three patterns: ...".
- PROOF-03 is yellow: founder approves telling this bill story in public.

## QA

Checklist 1 to 8 pass. Item 9 pass (see qa.md). Edit tag: missing proof (line 3 causes). Decision: pass, pending the NEED_PROOF above.
