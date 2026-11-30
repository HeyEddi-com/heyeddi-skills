---
source:
  - https://github.com/HeyEddi-com/heyeddi-skills/pull/81
  - https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.11.0
pillar: Many agents, one repo
channel: x
status: draft
format: proof
proof: [PROOF-06]
cta: link
voice_version: v1
---

## Hook options

1. Your agent can now read prod logs without asking. It still cannot write to prod.
2. psql select on prod used to be denied because it contained the word delete.
3. A bq query with no byte cap asks first. With a cap, it just runs.

## Draft

Your agent can now read prod logs without asking. It still cannot write to prod.

Cheap reads run. bq with no byte cap, bucket syncs and pg_dump ask first. Writes and deploys on prod stay denied.

HeyEddi Skills v3.11.0: https://github.com/HeyEddi-com/heyeddi-skills/pull/81

## Claim map

| Claim | Source |
|---|---|
| Logs read on prod runs without a question | https://github.com/HeyEddi-com/heyeddi-skills/pull/81 (gcloud logging read row: ask to auto) |
| Writes on prod denied | https://github.com/HeyEddi-com/heyeddi-skills/pull/81 (last table row) |
| bq without byte cap, bucket sync, dumps ask (read_costly) | https://github.com/HeyEddi-com/heyeddi-skills/pull/81 |
| Released in v3.11.0 | https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.11.0 |

## Uncertainties

- "Without asking" holds under the cautious preset per the PR table; other presets were already auto for some reads. Wording "can now" is fair for cautious only. Keep or say "even under the cautious preset".
- Character count about 250 with the link. Check in the X composer.

## QA

Checklist 1 to 8 pass. One claim, one link. Edit: removed "finally" (tone drift). Decision: pass.
