@ux-flow-auditor

Document one real user task for TaskFlow as a UX flow:

1. Pick a task from `.heyeddi/product.md`
2. Write `.heyeddi/docs/ux-flows/<task-id>.flow.json` (SKILL.md has the schema)
3. Write `.heyeddi/docs/ux-flows/<task-id>.md` naming one friction point and the suggested fix, from the product and the code

**Scope for this eval (init-only):**
- Do **not** implement Vue changes
- Do **not** run `trace_flow.py` or Playwright: full trace is a follow-up after `/settings` exists
- `trace_flow --check` is documented as the next step in the flow markdown, not required now
