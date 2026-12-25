---
name: engineering-excellence
description: "ALWAYS-ON: audits plans and code for KISS, YAGNI, DRY, SOLID, testability, and run cost against a budget; maintains .heyeddi/docs/engineering/. Use on every chat that plans or changes code, before merge, refactor, ADRs, or architecture notes. Not for visual UX (ux-flow-auditor) or full CI (pre-merge-gate includes this audit)."
version: 1.11.4
product-version: 3.36.1
author: HeyEddi-com
---

# Engineering Excellence

**Script paths:** `<skills>` in a command is the folder that holds this skill's folder (the parent of the folder with this `SKILL.md`). It differs between a project install and a home-folder install, so use the real path of the copy you loaded.

**Settings (on activation):** run `python3 <skills>/engineering-excellence/scripts/_skill_settings.py --project-root .` and use the values it prints (`git.pr_base`). Each comes with its source: project `stack.json`, personal `preferences.json`, git, or the default. Exit 1 means a value is invalid: fix it with `@heyeddi-setup` `write_setup.py` first.

Simple solutions that scale: documented so the next agent does not over-build or repeat work.

**Always on** for every chat that plans or changes code. See `reference/engineering-always-on.md` and hub `docs/always-on-skills.md`.

**All artifacts go under `.heyeddi/docs/`**: never repo root.

**Habits:** read `reference/engineering-habits.md` before changing code or infrastructure.

## When to use

- **Every chat** that proposes an implementation plan or edits code
- After a feature ships: capture how it works
- Before adding abstractions: search the code for what exists
- Refactor / architecture review: KISS, YAGNI, SOLID
- User asks: "don't over-engineer", "document the system", "engineering notes"
- A change moves the bill (more CPU, memory, or instances, scale to zero off, new managed service, model calls, heavy reads or writes, schedules, polling, bigger CI runners): estimate its monthly cost
- A change adds retries, timeouts, expiries, queues, or background jobs: follow `reference/event-driven-work.md`
- User asks: "what will this cost", "stay on budget", "cheaper option"

## Subagents (default)

See `reference/subagents.md`. Delegate `audit_engineering.py`, `check_engineering_plan.py`, and doc init to **Task `shell`**. Main chat interprets findings and updates living docs.

## Pipeline

```
check_engineering_plan  → plan gate (docs + optional plan smells)
init_engineering_docs   → .heyeddi/docs/engineering/budget.json (no prose docs are templated)
implement / refactor
audit_engineering       → .heyeddi/docs/engineering-audit-<date>.md (--check = errors fail)
estimate_change_cost    → .heyeddi/docs/cost-estimate-<date>.md (--check is for pre-merge-gate only)
append_decision         → ADR, gotcha, or how-it-works note (--type)
```

## Instructions

1. **Plan gate (every chat before coding):** `python scripts/check_engineering_plan.py --project-root <root> --check` It checks the engineering docs and prints the checklist. It never reads plan text: you answer the checklist yourself.
2. **First time in project:** `python scripts/init_engineering_docs.py --project-root <root>` writes the cost budget. Architecture is a doc you write from the real code and point to with `map.architecture` in `.heyeddi/stack.json`; the plan gate warns until it exists and fails when the entry points at a missing or empty file
3. **While coding:** read the `map` entries in `stack.json` that apply (architecture first), then search the code for what exists before adding a component, composable or service
4. **After meaningful change:** update the file `map.architecture` points to (write it from the real code if the entry is missing)
5. **Non-obvious trade-off:** `append_decision.py --title … --context … --decision …`
6. **Change gate (every chat after edits):** `audit_engineering.py --check` (errors fail; warns advisory). Use `--strict` only when the user asks for warn-blocking. `--files <path>...` judges only those files (errors elsewhere are reported as `repo_error_count`); `@pre-merge-gate` passes the PR's changed files.
7. **Cost estimate (only when the change moves the bill):** `estimate_change_cost.py --project-root <root>`. It measures the diff (min instances, CPU and memory sizes, Terraform resources, model calls, schedules, polling, Firestore reads) and returns `cost_change: false` with no report when nothing moves spend. It never stops the work. Over budget: keep the change on the branch and make `summary_warning` the first line of the final summary. `@pre-merge-gate` runs it with `--check` and blocks the merge until the user approves (`--approved "<their reason>"` writes an ADR). Detail: `reference/budget-gate.md`.

## Principles (how we enforce)

| Principle | Skill behavior |
|-----------|----------------|
| **KISS** | Warn on oversized files; **error** when extreme; prefer flat modules |
| **YAGNI** | Flag abstraction names without clear reuse in the code audit; for plans, the agent searches the code for an existing module itself |
| **DRY** | Search the code before adding; chain `@no-duplicate-ui` for UI |
| **SOLID** | Warn on fat routers; views thin, services fat |
| **Testable** | Note views missing smoke specs |
| **Reliability** | Timed work wakes up at its due time, failures arrive as events, queries read live rows only, one bounded backstop. The agent checks plans against it. Detail: `reference/event-driven-work.md` |
| **CI hardening** | The audit warns on actions not pinned by commit SHA, no `permissions` block, a download piped into a shell, and a pipe without `pipefail` |
| **Budget** | Price each cost driver in the diff, including Firestore reads per day; silent when the diff moves no spend; over budget or over the reads limit fails |

## `.heyeddi/` outputs

| Path | Purpose |
|------|---------|
| `map.architecture` in `.heyeddi/stack.json` (default `.heyeddi/docs/engineering/architecture.md`) | System map, data flow, boundaries: written from the real code, never templated |
| `.heyeddi/docs/engineering/decisions.md` | Engineering ADRs, trade-offs, gotchas, how-it-works notes (not design log). Read back with `@heyeddi` `context_index.py` |
| `.heyeddi/docs/engineering/budget.json` | Cost limits, usage assumptions, rate overrides |
| `.heyeddi/docs/engineering-audit-<date>.md` | Point-in-time audit report |
| `.heyeddi/docs/cost-estimate-<date>.md` | Cost drivers, monthly range, cheaper options |

Design decisions stay in `.heyeddi/design.md` Decision log: do not mix.

## Chain

- `@heyeddi`: always-on router before this skill when the task is ambiguous
- `@project-engineering`: scaffold first
- `@composable-patterns` / `@backend-type-bridger`: after architecture notes exist
- `@heyeddi-ops`: threat model, runbook, incident lessons, teardown
- `@pre-merge-gate`: final CI; includes `audit_engineering --check`

## When the task is complete: suggest next skills

```bash
python <skills>/heyeddi/scripts/suggest_next_skill.py --current-skill engineering-excellence --project-root .
```

Add `--route /path` or `--mode <sub-command>` when you know them. If the suggested skill is still part of the user's request, run it now; do not hand it back. What happens after the request is done (backlog, merges, the final summary) follows `@heyeddi` `reference/autonomy.md`. Anything from the request you could not finish goes under **Needs you** with the reason. See `@heyeddi` `reference/next-skill-handoff.md`.
