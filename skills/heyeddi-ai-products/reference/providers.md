# Models are configuration

No model id, price or thinking level is written in this skill's text. They live in two places:

1. `scripts/models.json`: dated defaults shipped with the skill, for Anthropic, OpenAI and Google, one row per tier.
2. `ai` in the project's `.heyeddi/stack.json`: the project's own rows. A project row replaces the default row for the same provider and tier.

`python3 scripts/ai_design.py --project-root <root> --models` prints every row in effect: model, thinking levels, prices, the date it was checked, its age, whether it is stale, whether it came from the project or the default, and the provider's docs URL.

## The `ai` key

```json
"ai": {
  "provider": "google",
  "max_age_days": 30,
  "providers": {
    "google": {
      "docs": "https://aistudio.google.com/docs/models",
      "tiers": {
        "route": {
          "model": "gemini-3.5-flash-lite",
          "thinking": ["minimal", "low", "medium", "high"],
          "input_usd": 0.30,
          "output_usd": 2.50,
          "checked": "2026-12-07",
          "sunset": null,
          "note": "Thinking cannot be turned off."
        }
      }
    }
  }
}
```

| Field | Meaning |
|-------|---------|
| `provider` | Default provider for a design that does not name one in its `## Loop` table |
| `max_age_days` | A row checked longer ago than this fails the check. Default 30 |
| `providers.<name>.docs` | The provider's official docs page. A refresh reads it |
| `tiers.<tier>` | `route`, `work`, `plan` or `deep`. Any provider name works, so a gateway or a local model fits |
| `model` | The id the API takes |
| `thinking` | Levels the model accepts: `off, minimal, low, medium, high, xhigh, max`. Leave `off` out when the model rejects it. OpenAI `none` is `off` |
| `input_usd`, `output_usd` | USD per million tokens. Thinking tokens bill as output |
| `checked` | The date someone read the provider's page |
| `sunset` | Optional. The date the model stops working. The check fails on or after it and warns 30 days before |
| `note` | Optional. What is not verified, or a quirk worth knowing |

`write_setup.py --project-root <root> --json '{"ai": {...}}'` merges a patch and refuses an invalid value. Every skill that reads `ai` checks it on activation.

## Why a row can fail

- The design's thinking level is not in the row's `thinking` list. The provider would return an error.
- `checked` is older than `max_age_days`.
- `sunset` has passed.
- The design names a provider and tier that has no row.

## Refreshing a row

Models, prices and levels change. Refresh when `--models` shows `stale: true`, when a provider ships a model, or when a `sunset` warning appears.

1. Read `--models` for the provider's `docs` URL.
2. Send one subagent per provider on the `route` tier, with the web-fetch agent. Its brief: read the provider's models, pricing and thinking or reasoning pages; report exact model ids, accepted thinking levels, whether thinking can be turned off, input and output USD per million tokens, and any deprecation date. Quote strings. Write "not stated on the page" for anything missing.
3. Official provider pages only. Third-party price and model-list pages disagreed with each other and with the provider's own page.
4. Write the rows with `write_setup.py`, set `checked` to today, list only levels the page confirmed, and put every unverified fact in `note`.
5. Rerun `--check` on the designs that use the provider.

Which model sits in which tier is the project's choice. The default is set by price ladder: `route` is the cheapest model that can follow a schema, `deep` the most capable. An eval sweep moves a step (`reference/tiers.md`).
