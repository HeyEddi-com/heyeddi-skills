# Pricing
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Who pays
Evidence: nobody pays for the pack; it is MIT and "free, public" (source: ./LICENSE, ./README.md#L5).
Assumption: revenue, if any, comes from HeyEddi Code Review and HeyEddi Hub, which the pack links to. Validate: track pack users who open ci.heyeddi.com or heyeddi.com/humans.

## Unit
Evidence: no billing code, Stripe ids, or plans exist in this repo (source: repo scan of ./scripts, ./skills, ./package.json).
Assumption: the commercial unit sits in HeyEddi Code Review ("you pay for reviews and runner time"). Validate: founder confirms.
Evidence: site says HeyEddi Code Review "Team health is free; you pay for reviews and runner time" (source: https://heyeddi.com/).

## Packaging
Included: all skills, scripts, evals, marketplace plugins. Excluded: hosted CI, review, runners, and human services (separate products).

## Land price
Evidence: free (source: ./LICENSE). Assumption: price for any paid tier not set. Validate: founder decides whether one exists.

## Expand path
Assumption: pack install, then HeyEddi Code Review on the same repo, then Hub or Humans for hire. Validate: count pack users who start CI within 30 days.

## Free policy
Free forever for the open pack. Assumption: the subsidy is founder maintenance time, with no runtime cost to HeyEddi because skills run on the user's own agent. Validate: founder hours per week on issues from outside users.

## Cost to deliver
Evidence: skills run in the user's Cursor or Claude Code session; the repo's own cost estimate shows $0.00 monthly change (source: ./.heyeddi/docs/cost-estimate-2026-11-29.md).
Evidence: CI and release workflows run on GitHub Actions (source: ./.github/workflows/ci.yml, ./.github/workflows/release.yml). Unit cost: unknown.

## Cost of inaction
COI for the user = hours spent redoing agent PRs x loaded hourly cost x weeks. Buyer's numbers only. No paid proposal (CI, Hub, Humans) without it.

## Discount rules
Not applicable to the free pack. For paid HeyEddi products: depth cap unknown (founder sets). Approver: founder.

## Experiment
Thirty days: add a one-line HeyEddi Code Review pointer at the end of the PR review skill output, measure CI signups from pack repos. Kill if under five pack repos see it in 30 days (too little volume to read). Founder approves before any change to skill output.

## Review date
2027-02-27.

## Open questions
- Is the pack ever paid, or always the free front door? (owner: founder)
- Which paid product should a pack user meet first, CI or Hub? (owner: founder)
