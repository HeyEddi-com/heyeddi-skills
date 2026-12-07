# Scripts

`ai_design.py --project-root <root> [--init --feature <name>] [--check] [--models]`

`--init` creates `.heyeddi/docs/ai/<feature>/design.md` without overwriting.
`--check` reads numbers, levels, dates and file paths only:

- loop caps above 0, and a provider (in the design or `ai.provider`)
- each step and reviewer: tier known, thinking level in the model row's `thinking` list, context under the ceiling, output size above 0
- each step: cost cap under the run cap, eval file present, pass threshold in (0, 1]
- each used provider and tier: a model row exists, `checked` is within `max_age_days`, `sunset` has not passed (a sunset within 30 days is a warning)
- `ai` in stack.json is valid
- `review-ledger.jsonl`: each record names a listed reviewer, a decision, and a reason for every reject or partial

Prints JSON with `problems`, `warnings` and `review_stats`; exit 1 with `--check` while a measurement fails.

`--models` prints every model row in effect with its age, source and docs URL.

`models.json` holds the shipped defaults. A project row in `ai` replaces the default for the same provider and tier.
