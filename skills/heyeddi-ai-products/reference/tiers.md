# Model tiers

Four tiers. A step names a tier, never a model. `.heyeddi/docs/ai/models.md` maps tier to model.

| Tier | For | Start here when |
|------|-----|-----------------|
| `route` | Classify, pick a tool, extract fields, format, summarize, scaffold boilerplate | The output is a label, a field, or text a schema can check |
| `work` | Single-phase work with a clear brief: one file, one report, one fix | The brief is self-contained and the result is checked by a test or a schema |
| `plan` | Break a job into briefs, review a diff, debug across files, find hidden dependencies | A wrong answer makes every later step fail or redo work |
| `deep` | The rare step `plan` fails on after an eval | Used on evidence only. It is the last rung, not the default |

## Defaults for this stack (Anthropic)

| Tier | Model id | Agent tool `model` |
|------|----------|--------------------|
| `route` | `claude-haiku-5-5` | `haiku` |
| `work` | `claude-sonnet-5-5` | `sonnet` |
| `plan` | `claude-opus-5-5` | `opus` |
| `deep` | `claude-fable-5-2` | `fable` |

Another provider keeps the same four tiers with its own model ids. Prices change: write each tier's price and the date you read it into `models.md`, and read it from the provider's price page, not from memory.

## Choosing and moving a tier

1. Set the starting tier from the table's "Start here when" column. Record the reason in one line.
2. Run the step's eval set at that tier. Write the pass rate.
3. Try the tier below. Keep the move only while the pass rate stays at or above the step's `Pass at`.
4. A step that fails its eval at its tier moves up one tier. It does not get a longer prompt first.
5. Re-run the sweep when the model, the prompt or the input mix changes.

A cheaper tier is a saving only when the retries it causes cost less than the difference. Compare cost per accepted output, not cost per call.

## Thinking effort

Many models let you set how much reasoning a call may spend. Treat it as a second dial under the tier. Try a lower effort on the same tier before moving the step to a cheaper tier, and record the pass rate for each setting.

## Planning is not automatically a cheap-tier job

A plan that misreads the codebase or splits the job badly makes every worker fail or redo work. Start plan steps at `plan`. Move one down only when its eval set passes there.

## The agent's own subagents

| Work | Tier |
|------|------|
| Read-only search, `explore`, listing files, running a script and reporting its result | `route` |
| One focused phase from a written brief: a report, one view, one fix | `work` |
| A plan, a review of a diff, a design critique, a bug that spans files | `plan` |
