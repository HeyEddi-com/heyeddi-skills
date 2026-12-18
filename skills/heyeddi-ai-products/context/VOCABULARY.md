# Vocabulary

- **Tier**: `route`, `work`, `plan`, `deep`. A step names a tier; `ai` in `stack.json` maps it to a model.
- **Row**: one provider's model for one tier: id, thinking levels, prices, `checked`, optional `sunset`.
- **Stale**: a row checked longer ago than `max_age_days`.
- **Brief**: all a worker knows, written so a stranger could do the job.
- **Context ceiling**: the largest token count any step may send, set per loop.
- **Thinking level**: `off, minimal, low, medium, high, xhigh, max`. Set per step, per reviewer.
- **Reviewer**: a side agent with one lens and a small brief. It returns findings with evidence.
- **Ledger**: `review-ledger.jsonl`. One record per finding: decision `accept`, `partial` or `reject`, and the reason.
- **Cap**: a limit that halts a run and reports which limit fired.
- **Cost per accepted output**: total spend divided by outputs that passed the check.
- **Escalation**: one move up a tier on a measured signal, counted against `max_escalations`.
- Say "the eval passed at 0.94", not "it works well".
