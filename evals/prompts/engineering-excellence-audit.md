@engineering-excellence

Run the engineering excellence workflow on this TaskFlow Vue project:

1. `init_engineering_docs` (writes the cost budget, no prose docs) if `.heyeddi/docs/engineering/budget.json` is missing
2. `audit_engineering` — write dated report under `.heyeddi/docs/engineering/`
3. Append one ADR via `append_decision` for composable-based API access

Do not implement new features. `npm test` optional if scripts exist.
