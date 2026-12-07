# Examples

## Step table: before (bad)

| Step | Tier | Context tokens | Eval |
| --- | --- | --- | --- |
| answer | best model | whole chat | looked fine |

## Step table: after (good)

| Step | Tier | Context tokens | Max output tokens | Eval | Pass at | Cost cap USD |
| --- | --- | --- | --- | --- | --- | --- |
| classify | route | 800 | 50 | evals/triage/route.jsonl | 0.95 | 0.01 |
| plan reply | plan | 4000 | 600 | evals/triage/plan.jsonl | 0.90 | 0.20 |
| write reply | work | 1800 | 400 | evals/triage/reply.jsonl | 0.92 | 0.05 |

## Subagent brief: before (bad)

> Look into the auth code and tell me what you think, here is our whole discussion so far...

## Subagent brief: after (good)

```
Project root: /repo
Goal: list every place a session token is read
Read: src/auth/**, no other folder
Output: one line per hit, `path:line  reason`, under 40 lines
Stop when: all files under src/auth are read
```
Agent tool `model`: `haiku` (read-only search).
