# Examples

## Step table: before (bad)

| Step | Tier | Context tokens | Eval |
| --- | --- | --- | --- |
| answer | best model | whole chat | looked fine |

## Step table: after (good)

| Step | Tier | Thinking | Context tokens | Max output tokens | Eval | Pass at | Cost cap USD |
| --- | --- | --- | --- | --- | --- | --- | --- |
| classify | route | minimal | 800 | 50 | evals/triage/route.jsonl | 0.95 | 0.01 |
| plan reply | plan | medium | 4000 | 600 | evals/triage/plan.jsonl | 0.90 | 0.20 |
| write reply | work | low | 1800 | 400 | evals/triage/reply.jsonl | 0.92 | 0.05 |

## Ledger line: before (bad)

```json
{"reviewer": "spec check", "finding": "queue missing", "decision": "reject", "reason": ""}
```

## Ledger line: after (good)

```json
{"run": "r12", "reviewer": "spec check", "finding": "queue 'billing' missing", "decision": "reject", "reason": "spec line 14 files billing under 'refunds'; test_queues passes"}
```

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
