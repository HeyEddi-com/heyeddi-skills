# Model tiers

Four tiers. A step names a tier, never a model. `.heyeddi/docs/ai/models.md` maps a provider's tier to a model. `reference/providers.md` holds the default map for Anthropic, OpenAI and Google, with ids, thinking controls and the date they were read.

| Tier | For | Start here when |
|------|-----|-----------------|
| `route` | Classify, pick a tool, extract fields, format, summarize, scaffold boilerplate | The output is a label, a field, or text a schema can check |
| `work` | Single-phase work with a clear brief: one file, one report, one fix | The brief is self-contained and the result is checked by a test or a schema |
| `plan` | Break a job into briefs, review a diff, debug across files, find hidden dependencies | A wrong answer makes every later step fail or redo work |
| `deep` | The rare step `plan` fails on after an eval | Used on evidence only. It is the last rung, not the default |

| Tier | Anthropic | OpenAI | Google |
|------|-----------|--------|--------|
| `route` | Haiku 5.5 | Luna | 3.5 Flash-Lite |
| `work` | Sonnet 5.5 | Terra | 4 Hydrogen |
| `plan` | Opus 5.5 | Sol | 4 Neon |
| `deep` | Fable 5.2 | Astra | 4 Carbon |

The rows are our default, set by price. Ids are in `reference/providers.md`. Gemini 4 Argon is deprecated and not a tier.

## Choosing and moving a tier

1. Set the starting tier from the table's "Start here when" column. Record the reason in one line.
2. Run the step's eval set at that tier and at the thinking level `reference/thinking.md` starts from. Write the pass rate.
3. Try the tier below. Keep the move only while the pass rate stays at or above the step's `Pass at`.
4. A step that fails its eval at its tier moves up one tier. It does not get a longer prompt first.
5. Re-run the sweep when the model, the prompt or the input mix changes.

A cheaper tier is a saving only when the retries it causes cost less than the difference. Compare cost per accepted output, not cost per call.

## Thinking is a second dial

Tier and thinking level together set cost and quality. Sweep the thinking level on one tier before moving to the next (`reference/thinking.md`). Some models cannot turn thinking off. That is a reason to pick a different model for a step that must not think, not to accept the cost.

## Mixing providers

Tiers are per provider. A design names its main `provider` in the `## Loop` table. A reviewer has its own `Provider` column, so a second provider can review the main agent's work and fail in different places (`reference/review-loops.md`). `models.md` holds one row per provider and tier in use, and the check covers each.

## Planning is not automatically a cheap-tier job

A plan that misreads the codebase or splits the job badly makes every worker fail or redo work. Start plan steps at `plan`. Move one down only when its eval set passes there.

## The agent's own subagents

| Work | Tier | Agent tool `model` |
|------|------|--------------------|
| Read-only search, `explore`, listing files, running a script and reporting its result | `route` | `haiku` |
| One focused phase from a written brief: a report, one view, one fix | `work` | `sonnet` |
| A plan, a review of a diff, a design critique, a bug that spans files | `plan` | `opus` |
| A step `plan` failed on | `deep` | `fable` |
