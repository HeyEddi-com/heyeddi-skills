---
name: ux-flow-auditor
description: "Traces user task flows with Playwright: click depth, step success, friction: and writes reports to .heyeddi/docs/ux-flows/. Use when measuring ease of use, clicks to complete a task, or onboarding friction. Not for static visual critique (use heyeddi-design critique) or layout screenshots (use visual-auditor)."
version: 1.1.8
product-version: 3.36.1
author: HeyEddi-com
---

# UX Flow Auditor

**Script paths:** `<skills>` in a command is the folder that holds this skill's folder (the parent of the folder with this `SKILL.md`). It differs between a project install and a home-folder install, so use the real path of the copy you loaded.

**Settings (on activation):** run `python3 <skills>/ux-flow-auditor/scripts/_skill_settings.py --project-root .` and use the values it prints (`frontend`, `web_port`). Each comes with its source: project `stack.json`, personal `preferences.json`, git, or the default. Exit 1 means a value is invalid: fix it with `@heyeddi-setup` `write_setup.py` first.

Task-oriented UX: how many clicks to achieve a goal, where users get stuck. Web flows also follow `@heyeddi` `reference/browser-platform.md` (`legacy-scan` on the files in the flow, Chrome DevTools on localhost for motion and long tasks). Playwright remains the click trace.

**All artifacts go under `.heyeddi/docs/` and `.heyeddi/audits/`**: never repo root.

## Cross-pillar sync (mandatory)

Read **`reference/cross-pillar-handoff.md`**. Bookend every flow trace:

```
@heyeddi  load_workflow_context --route /path
trace_flow …
update ux-flows report + friction notes
@heyeddi  append_pillar_opinion --pillar ux …
→ @heyeddi-product updates AC if needed; @heyeddi-design notes layout friction
```

## When to use

- "How many clicks to update settings?"
- Post-ship ease-of-use check
- Compare desktop vs mobile flow (separate flow JSON or viewport)
- Product acceptance: task completes within click budget

## Subagents (default)

See `reference/subagents.md`. Run `trace_flow.py` via **Task `shell`** (needs dev server + Playwright).

## Pipeline

```
define steps in ux-flows/<task>.flow.json (from a task in product.md and selectors in the real app)
trace_flow --task-id   → ux-flows/<task>.md + ux-flows.md index row + audit screenshot
agent fixes friction, re-traces, notes it in the report
```

## Instructions

1. Ensure `.heyeddi/product.md` defines user tasks (optional context).
2. Nothing is scaffolded: no example flow, no empty index. The first trace writes `ux-flows.md` and the report.
3. Write or edit ` .heyeddi/docs/ux-flows/<task-id>.flow.json` with steps (`expect`, `fill`, `click`).
4. Start dev server; set `DEV_SERVER_URL` if not `http://localhost:5173`.
5. `python scripts/trace_flow.py --task-id <id> --project-root <root> --check`
6. Fix every failed step and friction point in the app code, then re-run `trace_flow --check` until it passes. Add what you fixed under a **Friction notes** heading in the report, from what the trace showed. Stop after 3 tries on the same failure and report it under **Needs you** (`@heyeddi` `reference/bounded-waits.md`).

## Flow JSON schema

```json
{
  "task_id": "update-profile",
  "goal": "User saves profile",
  "start_route": "/settings",
  "max_clicks": 4,
  "viewport_width": 1440,
  "steps": [
    { "action": "expect", "selector": ".settings .p-inputtext", "label": "Form visible" },
    { "action": "fill", "selector": ".settings input >> nth=0", "value": "Alex", "label": "Name" },
    { "action": "click", "selector": "button:has-text('Save')", "label": "Save" }
  ]
}
```

## `.heyeddi/` outputs

| Path | Purpose |
|------|---------|
| `.heyeddi/docs/ux-flows.md` | Index of tasks, budgets, last run |
| `.heyeddi/docs/ux-flows/<task>.flow.json` | Machine-readable steps |
| `.heyeddi/docs/ux-flows/<task>.md` | Human report + friction notes |
| `.heyeddi/audits/ux-flow/` | Step screenshots |

## Chain

- After `@heyeddi-handoff` / `@heyeddi-design`: verify tasks are completable
- `@visual-auditor`: layout proof; this skill: interaction proof
- `@engineering-excellence`: separate concern (code structure)
