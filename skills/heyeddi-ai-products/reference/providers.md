# Providers and their tiers

Read on 2026-12-07 from each provider's own docs. Ids and thinking controls change slowly. Prices change often: a project copies the row it uses into `.heyeddi/docs/ai/models.md` with the date it checked, and that file is the one the check reads. Re-read the source before relying on a row older than a month.

Sources: [Anthropic models](https://platform.claude.com/docs/en/about-claude/models/overview), [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing), [OpenAI models](https://developers.openai.com/api/docs/models), [OpenAI pricing](https://developers.openai.com/api/docs/pricing), [OpenAI reasoning](https://developers.openai.com/api/docs/guides/reasoning), [Google models](https://aistudio.google.com/docs/models), [Google thinking](https://aistudio.google.com/docs/thinking?generate-content=true), [Google pricing](https://aistudio.google.com/docs/pricing).

The tier for each model is our default, set by where it sits on the provider's price ladder. A provider does not label its models this way. An eval sweep moves a step (`reference/tiers.md`).

## Anthropic

| Tier | Model id | USD per Mtok in / out | Thinking |
|------|----------|-----------------------|----------|
| `route` | `claude-haiku-5-5` | 0.10 / 0.50 (prompts up to 100k tokens; 0.50 / 2.50 above) | Adaptive, default effort `medium` |
| `work` | `claude-sonnet-5-5` | 2 / 10 | Adaptive, default `high`. Cannot be turned off |
| `plan` | `claude-opus-5-5` | 4 / 20 | Always on, default `medium` |
| `deep` | `claude-fable-5-2` | 8 / 40 | Always on, default `high` |

- Depth is set with `output_config: {effort: ...}`. The pages read name `high` and `medium`. Read the effort page for the full list before filling `Thinking levels`.
- `thinking: {type: "enabled", budget_tokens: N}` is rejected with a 400 on these models.
- The Models API reports per model which thinking types it supports (`thinking.types.*.supported`). Read it, do not assume.
- Not stated on the pages read: whether Haiku 5.5 accepts `thinking: {type: "disabled"}`. Test it before putting `off` in its row.
- Batch API is half price. Thinking tokens are part of the billed output tokens.

## OpenAI

| Tier | Model id | USD per Mtok in / out | `reasoning.effort` |
|------|----------|-----------------------|--------------------|
| `route` | `gpt-6-luna` | 0.10 / 0.50 | `none`, low, medium, high, xhigh, max. Default `medium` |
| `work` | `gpt-6.1-terra` | 1 / 5 | `none`, low, medium, high, xhigh, max |
| `plan` | `gpt-6.2-sol` | 2 / 10 | low, medium, high, xhigh, max. `none` returns an error |
| `deep` | `gpt-6.2-astra` | 8 / 40 | low, medium, high, xhigh, max. `none` returns an error |

- The parameter is `reasoning.effort` on the Responses API. Values are model-dependent.
- Prices are the standard tier for input up to 272K tokens.
- Reasoning tokens are billed as output tokens.
- Not stated on the pages read: the default effort for Terra, `gpt-6.2-sol` and Astra. Set it explicitly.

## Google

| Tier | Model id | USD per Mtok in / out | `thinkingLevel` |
|------|----------|-----------------------|-----------------|
| `route` | `gemini-3.5-flash-lite` | 0.30 / 2.50 | minimal, low, medium, high. Default `minimal` |
| `work` | `gemini-4-hydrogen` | 1.50 / 7.50 | low, medium, high, xhigh. Default `high` |
| `plan` | `gemini-4-neon` | 3 / 15 | low, medium, high, xhigh. Default `high` |
| `deep` | `gemini-4-carbon` | 4 / 20 | low, medium, high. Default `medium` |

- Gemini 4 models cannot turn thinking off. `low` is the floor. Flash-Lite cannot turn it off either: `minimal` means it will likely not think.
- `gemini-4-argon` is deprecated. The pricing page says it leaves AI Studio on 2026-12-15 and API requests route to `gemini-4-carbon` at Carbon rates. Do not start a design on it.
- `gemini-3.5-flash-lite` is the newest Flash-Lite on the models page. That page lists no Gemini 4 Flash-Lite.
- `thinkingBudget` is deprecated for Gemini 4. Sending it with `thinkingLevel` returns a 400.
- Output price includes thinking tokens.
- The pricing page was read in part. Read the rest before using a model not in this table.

## Filling `models.md`

One row per provider and tier the design uses. `Thinking levels` lists what the model accepts, in the words `off, minimal, low, medium, high, xhigh, max`. Write `off` only for a model whose docs or a test call show it accepts thinking disabled.

```
| Tier | Provider | Model | Thinking levels | Input USD per Mtok | Output USD per Mtok | Checked on |
| --- | --- | --- | --- | --- | --- | --- |
| route | google | gemini-3.5-flash-lite | minimal, low, medium, high | 0.30 | 2.50 | 2026-12-07 |
| work | openai | gpt-6.1-terra | off, low, medium, high, xhigh, max | 1.00 | 5.00 | 2026-12-07 |
```

OpenAI's `none` is `off` in this file.
