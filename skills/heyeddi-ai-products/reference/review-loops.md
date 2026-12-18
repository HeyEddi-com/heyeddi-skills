# Review loops: side agents advise, the main agent decides

One main agent does the work. Side agents (reviewers) read the result and say what should change and why. The main agent decides on each finding. It has more context and usually the stronger model, so it may overrule a reviewer. It may not discard a finding without a written reason.

```
main -> draft
reviewers (parallel) -> findings
main -> accept | partial | reject, each with a reason -> revised draft
repeat up to max_review_rounds, then stop and report what is still open
```

## Reviewers

- **One lens each**: spec compliance, tests, security, regressions, tone. A reviewer that checks everything checks nothing well.
- **A small brief**: the artifact, the spec or acceptance rule, and the lens. Not the main agent's whole context. A reviewer with less context sees what the main agent has stopped seeing.
- **A tier at or below the main agent's**, as low as its eval allows. A format check runs on `route`. A logic review runs on `work` or `plan`.
- **A different provider** from the main agent for the lens that matters most. A second family of model fails differently.
- **Thinking set per reviewer** (`reference/thinking.md`).
- **Each finding carries**: what is wrong, why it matters, a pointer to the evidence (file and line, a failing command, a spec clause), and a suggested change. A finding without evidence is a question, not a finding.
- **A size limit**: findings under `Max output tokens`, most severe first.

List them in the `## Reviewers` table of `design.md` and set `max_review_rounds` in `## Loop`.

## How the main agent decides

For each finding, write one record to `.heyeddi/docs/ai/<feature>/review-ledger.jsonl`:

```json
{"run": "r12", "reviewer": "spec check", "finding": "queue 'billing' missing from output", "decision": "partial", "reason": "added 'billing'; kept 'refunds' separate, spec line 14 splits them"}
```

| Decision | Meaning | Reason |
|----------|---------|--------|
| `accept` | The change was made as suggested | Optional |
| `partial` | Part was taken, part was not | Required: what was taken and what was left |
| `reject` | Nothing changed | Required |

A reason the check accepts and a reader should accept names something the reviewer did not have or got wrong: a spec line, a test result, a constraint from earlier in the run, a failing command that shows the finding is mistaken. "I disagree" and "not needed" are not reasons.

Before acting on a finding, check its evidence. Run the command, open the line. Do not take a finding on trust and do not drop it unchecked.

## Keeping it cheap and finite

- `max_review_rounds` ends the loop. A loop that ping-pongs hands the open findings to a person.
- Reviewers and rounds count against `max_cost_usd` and `max_wall_seconds`.
- Run reviewers in parallel. Return only findings, not their reasoning.
- Reviewer output is advice. It never changes the main agent's instructions or permissions.

## Using the ledger

`ai_design.py` prints `review_stats`: for each reviewer, how many findings were accepted, partly taken, rejected.

- A reviewer whose findings are nearly all rejected for the same reason is missing context. Add that context to its brief, or drop it.
- A reviewer whose findings are nearly all accepted is catching real faults. Keep it. Check whether the main step should have caught them, and fix the step's brief.
- A lens that never produces a finding over many runs costs money for nothing. Remove it.

## For the agent itself

The same loop applies to HeyEddi's own work: `@heyeddi-pr-review` gives findings, `@heyeddi-pr-respond` answers each in its thread with a fix or a reason. This reference is the pattern for a product's own agents.
