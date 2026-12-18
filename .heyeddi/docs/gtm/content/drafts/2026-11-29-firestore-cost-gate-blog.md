---
source:
  - https://github.com/HeyEddi-com/heyeddi-skills/pull/60
  - https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.8.20
pillar: Bills nobody priced
channel: blog
status: draft
format: how-to
proof: [PROOF-01, PROOF-02]
cta: link to a deeper teardown
voice_version: v1
---

## Hook options

1. How to price a pull request before it reaches your cloud bill
2. Put a monthly cost on every agent branch
3. A Firestore read limit your CI can enforce

## Draft

# How to price a pull request before it reaches your cloud bill

Usage-based cost hides in application code. A query without a limit, a read on a timer, a write trigger that writes back to the same database: none of these appear in a Terraform plan. In HeyEddi Skills v3.8.20 the engineering-excellence skill gained a cost gate that reads the branch diff and puts a monthly range on it.

### What it looks for

estimate_change_cost.py scans the diff for cost drivers:

- Terraform resources and min instances
- model calls
- cron jobs and polling
- CI runners
- Firestore reads per day

The Firestore detector flags listeners and queries with no limit(), reads on a timer, reads inside loops, and write triggers that write back to Firestore.

Each finding comes with a low to high monthly range and a cheaper option.

### Step 1: set a budget

init_engineering_docs creates .heyeddi/docs/engineering/budget.json. Set your monthly budget and the usage numbers the estimate uses: sessions per day, docs per collection, loop size. The defaults are guesses. Replace them with your own.

### Step 2: run it on the branch

Run estimate_change_cost with --check. It exits 1 when the estimate is over budget, or when Firestore reads go over firestore_reads_per_day_limit (1,000,000 a day by default), whatever the dollar total says.

### Step 3: decide

Over budget, the agent asks you. If you approve, --approved "<reason>" records the decision as an ADR, so the next person knows why the cost was accepted.

### Step 4: check against real numbers

The script makes no cloud or pricing API calls. To check infrastructure against real numbers, pass --terraform-plan-json or --infracost-json.

### What it does not do

It cannot see traffic that the diff does not show. It warns when usage-based cost has no google_billing_budget alert in Terraform, and that alert notifies; it does not stop spend. Rates are rough list prices dated 2026-11.

The pre-merge gate now has a cost-estimate row, and skipping it fails sign-off.

### Sources

- PR: https://github.com/HeyEddi-com/heyeddi-skills/pull/60
- Release: https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.8.20

## Claim map

| Claim | Source |
|---|---|
| Cost gate added in v3.8.20 to engineering-excellence | https://github.com/HeyEddi-com/heyeddi-skills/pull/60, https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.8.20 |
| Driver list and Firestore patterns | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |
| Monthly range and cheaper option per finding | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |
| budget.json via init_engineering_docs; usage defaults are guesses | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |
| Exit 1 over budget; 1,000,000 reads default limit | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |
| --approved writes an ADR | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |
| No API calls; plan JSON and Infracost inputs | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |
| Billing alert warning; alert does not stop spend; rates dated 2026-11 | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |
| Pre-merge gate cost-estimate row | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 |

## Uncertainties

- Exact command path for estimate_change_cost (script folder) not shown in the PR body. Read the diff before publishing to add the full command.
- No screenshot of output yet. NEED_PROOF: one real run's output pasted as a code block.

## QA

Checklist 1 to 8 pass. About 420 words of body. Decision: pass.
