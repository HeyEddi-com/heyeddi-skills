# Thinking: on, off, or how much

Thinking is a setting on each step, written in the `Thinking` column of `design.md`. An eval sweep sets it. The words are `off, minimal, low, medium, high, xhigh, max`. OpenAI `none` is `off`.

## Why it matters

- Thinking tokens are billed as output tokens at the model's output price. A step that thinks for 2,000 tokens to emit a 20-token label costs about 100 times the label.
- Thinking adds seconds of latency before the first visible token.
- More thinking helps some steps and does nothing for others. Only an eval tells which.

## Starting points

These are where to begin the sweep, not answers.

| The step | Start at |
|----------|----------|
| Classify, route, extract fields, format, rewrite, summarize, pick an obvious tool | `off`, or the lowest level the model allows |
| Write from a clear brief, edit one file, answer from supplied text | `low` |
| Plan, split a job, review a diff, debug across files, choose among many tools, math, an unclear spec | `medium` |
| A step that failed at `medium` and is worth the cost | `high`, then `xhigh` or `max` |

## The sweep

1. Run the step's eval at the lowest setting the model allows.
2. Raise one level. Run again.
3. Record per run: pass rate, output tokens, wall seconds, cost per accepted output.
4. Keep the cheapest setting whose pass rate meets `Pass at`.
5. Repeat when the model, prompt or input mix changes.

If no setting passes, move the step up a tier before raising thinking again (`reference/tiers.md`).

## When the model cannot turn thinking off

| Provider | Cannot be turned off |
|----------|----------------------|
| Anthropic | `claude-fable-5-2`, `claude-opus-5-5` (always on), `claude-sonnet-5-5` |
| OpenAI | `gpt-6.2-sol`, `gpt-6.2-astra` (`none` returns an error) |
| Google | every Gemini 4 model. `gemini-3.5-flash-lite` can only go to `minimal` |

For these, the floor is the lowest level. If the floor costs too much or is too slow for the step, the step belongs on a model that allows less: `gpt-6-luna` or `gpt-6.1-terra` with `none`, `gemini-3.5-flash-lite` at `minimal`, or `claude-haiku-5-5`.

## Rules

- Write the level for every step and every reviewer. `design.md` fails the check without it.
- Write only a level the model's `Thinking levels` row lists. A level the model rejects returns a 400 and the run halts.
- Never send a fixed token budget and a level together. Never send a token budget to a model that rejects it.
- In a loop, thinking is paid on every turn. Keep tool-running turns low and raise thinking on the turns that plan or decide.
- A reviewer that checks shape (schema, a banned list) runs at the lowest level. A reviewer that judges logic runs at `medium`.
- Read the thinking tokens the API reports, per call, into the log (`reference/loops.md`).
