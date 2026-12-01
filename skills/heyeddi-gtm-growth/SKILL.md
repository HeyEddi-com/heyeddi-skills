---
name: heyeddi-gtm-growth
description: "Growth judgment and product-led growth on a real product repo, from the Modern GTM Operator Track book 6: outcome and north star, positioning and category, wedge and beachhead, activation and time to value, retention loops, channel strategy, scaling constraints, and AI bets with appetite and kill rules. Reads the product's signup and onboarding code to count the steps to first value and finds which analytics events exist. Writes to .heyeddi/docs/gtm/growth/. Use for activation, onboarding drop-off, churn, PLG, north star metric, retention, 'people sign up and never come back', 'users drop off', or picking growth bets."
version: 1.0.0
product-version: 3.14.1
author: HeyEddi-com
---

# HeyEddi GTM growth

Growth problems usually hide in the first ten minutes of the product: a required field, a wait, an empty screen. This skill reads the code to find them, then picks a few bets with a time box and a kill rule.

Paths starting with `scripts/` or `reference/` are relative to this skill's folder.

## Rules

- Read `.heyeddi/docs/gtm/icp.md`, `positioning.md`, and `channels.md` first when present. Positioning stays in the core `positioning.md`; do not fork it here.
- **Never** invent a conversion rate, retention number, or user count. Count steps from code; take rates only from the product's analytics or the owner. Otherwise write `unknown`.
- Every path step cites `path:line`. A step you could not trace is marked so.
- Read-only on product code: **never** change it in this skill. Fixes are proposals in `growth/activation.md` (Friction kill) and become separate build requests.
- Every bet has an appetite (a time box), no-gos, and a kill rule.

## Pipeline

1. **Outcome and north star.** `growth/north-star.md`. `reference/playbook.md` section 1.
2. **Wedge.** `growth/wedge.md`: beachhead, wedge test, say-no list.
3. **Activation audit.**
   `python3 scripts/growth_scan.py --dir <repo>` lists routes, signup and onboarding files, analytics providers, and event names. Then trace the path by hand with `reference/activation-audit.md`: name first value, walk the path, count steps, inputs, and waits, and list the events that should exist. Write `growth/activation.md`. For click counts in the running app, hand off to a UX flow tool when one is installed.
4. **Loops.** `growth/loops.md`: core loop, leaks, retention curve (from data, or `unknown`).
5. **Bets.** `growth/bets.md`: channels, scale checklist, bets and rejects. Run `/last30days` on the category, with `--competitors`, to see what users and competitors discuss now (`reference/research-signals.md`). List the saved run's signals with `python3 scripts/import_signals.py --match <topic> --since <date>`.
6. **Check.** `python3 scripts/check_artifacts.py --project <repo> --check`.

Templates: `reference/templates.md`.

## Done when

The checker exits 0, the activation path is traced with `path:line` evidence and a step count, missing events are listed, and at most three bets are live, each with a kill rule.
