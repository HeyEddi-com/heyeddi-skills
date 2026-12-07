# Scripts

`ai_design.py --project-root <root> [--init --feature <name>] [--check]`

Creates `.heyeddi/docs/ai/models.md` and `.heyeddi/docs/ai/<feature>/design.md` without overwriting.
`--check` reads numbers and file paths only: loop caps above 0, each step's context under the ceiling,
its cost cap under the run cap, its eval file present, and each used tier priced and dated in `models.md`.
Prints JSON; exit 1 with `--check` while any measurement fails.
