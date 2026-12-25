# Engineering excellence (always on)

**Date:** 2026-09-04

This skill is **always on** for every chat that plans or changes code. Not only when the user types `@engineering-excellence`.

## Three gates

### 1. Plan gate (before coding)

Every implementation plan must pass:

1. `init_engineering_docs` if `.heyeddi/docs/engineering/budget.json` is missing (it writes the budget only)
2. Read the `map` entries in `.heyeddi/stack.json` that apply (architecture first) and search the code before proposing new components/composables/services
3. Run:

   ```bash
   python ~/.agents/skills/engineering-excellence/scripts/check_engineering_plan.py \
     --project-root . --check
   ```

4. Reject or rewrite plans that add abstractions without a second call site, duplicate UI/API helpers, or fatten routers/views with business rules

### 2. Change gate (after edits)

After meaningful code changes (and before claiming done / merge):

```bash
python ~/.agents/skills/engineering-excellence/scripts/audit_engineering.py \
  --project-root . --check
```

- **`--check`**: exit 1 on **error** severity only
- **Warns / info**: advisory; fix or ADR, do not block unless `--strict`
- Update `architecture.md` / reuse rows when modules change
- `append_decision` for non-obvious trade-offs

### 3. Cost estimate (only when the change moves the bill; never stops the work)

```bash
python ~/.agents/skills/engineering-excellence/scripts/estimate_change_cost.py --project-root .
```

- Prices the cost drivers in the diff against `.heyeddi/docs/engineering/budget.json`
- No driver in the diff: `cost_change: false`, no warnings, no report. Say nothing about cost
- Over budget: keep the change on the branch; `summary_warning` is the first line of the final summary
- `@pre-merge-gate` runs it with `--check`: over budget blocks the merge until the user approves (`--approved "<reason>"`)
- Full rules: `budget-gate.md`

## Who must bookend

| Skill | Plan gate | Change gate |
|-------|-----------|-------------|
| `@project-engineering` | before feature code | after scaffold/feature edits |
| `@flutter-engineering` | before feature code | after scaffold/feature edits |
| `@heyeddi-handoff` | before Pass 2 Vue | after route complete |
| `@design-handoff-flutter` | before widget build | after route complete |
| `@heyeddi-pr-respond` | when planning fixes | after code fixes, before push |
| `@pre-merge-gate` | none | runs `audit_engineering --check` and `estimate_change_cost --check` |

## Severity policy

| Severity | Examples | Gate |
|----------|----------|------|
| **error** | Missing required engineering doc files; extreme oversized modules; change over budget | Fails `--check` |
| **warn** | Large files, fat handlers, an architecture entry that points at nothing, change over the warn line | Advisory |
| **info** | Abstraction name hints, missing smoke specs | Advisory |
