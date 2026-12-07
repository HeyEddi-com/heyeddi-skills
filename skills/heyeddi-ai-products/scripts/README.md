# Scripts

`ai_design.py --project-root <root> [--init --feature <name>] [--check]`

Creates `.heyeddi/docs/ai/models.md` and `.heyeddi/docs/ai/<feature>/design.md` without overwriting.
`--check` reads numbers, levels and file paths only:

- loop caps above 0, and a named `provider`
- each step and reviewer: tier known, thinking level known and accepted by that provider's model, context under the ceiling, output size above 0
- each step: cost cap under the run cap, eval file present, pass threshold in (0, 1]
- `models.md`: each used provider and tier has a priced, dated row listing known thinking levels
- `review-ledger.jsonl`: each record names a listed reviewer, a decision, and a reason for every reject or partial

Prints JSON with `problems` and `review_stats`; exit 1 with `--check` while any measurement fails.
