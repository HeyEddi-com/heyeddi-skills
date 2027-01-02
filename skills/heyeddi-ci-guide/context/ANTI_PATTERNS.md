# Anti-patterns: HeyEddi Code Review guide

- NEVER ask whether to fix PR findings or post threaded replies - always do both
- NEVER skip `@heyeddi-ci-fails` on PR work because the user did not mention CI
- NEVER invent knobs or claim an FP API exists
- NEVER merge into production before the user's yes in the current turn (**authorize merge**, or a yes to a question that names the PR and what it ships). Below production, merge once `@pre-merge-gate --signoff` exits 0
- NEVER claim Spot/GHA jobs executed without Check or Spot evidence
- NEVER route human review comments to `@heyeddi-ci-fails` alone - use `@heyeddi-pr-respond` for threads
- NEVER write `pr-<N>-*` scratch files under `.heyeddi/docs/`; they live in the system temp folder
- NEVER ship AI prose slop; follow `context/PROSE_ANTI_SLOP.md`
