# Examples: HeyEddi Code Review guide

## Default PR workflow

User opens a PR or asks to handle review feedback → run `@heyeddi-ci-fails` then `@heyeddi-pr-respond` automatically. Fix, commit, push, and post threaded replies without asking.

## User asks how to disagree with a finding

Point them to `/heyeddi ask …` or a threaded reply on the inline finding. Offer to draft a `support@heyeddi.com` note for product feedback. Do not invent an FP endpoint.

## User asks to merge after CI respond

Below production, pass `@pre-merge-gate --signoff` and merge. For production, merge only on the user's yes in the current turn (**authorize merge**, or a yes to a question that names the PR and what it ships); otherwise ask that question now.

## User asks if Spot ran their pipeline job

Look up Checks (`gh pr checks` / `@heyeddi-ci-fails`). Cite `HeyEddi Runner: …` or the workflow Check conclusion. If none, say unknown - YAML lint is not execution. See `@heyeddi-ci-runners`.
