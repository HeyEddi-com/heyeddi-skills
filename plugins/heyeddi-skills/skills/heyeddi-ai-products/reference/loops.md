# Loops, chains and one call

Use the simplest shape that passes the evals.

| Shape | Use it when | Example |
|-------|-------------|---------|
| One call | One task, one schema, the input fits the budget | Label a ticket |
| Fixed chain | Steps and their order are known ahead of time | Extract, then validate, then format |
| Router | Input kind decides which chain runs | Classify intent on `route`, send to a chain |
| Loop | The next step depends on a tool result the code cannot predict | Search, read, fix, re-test |

Move down this list only when the shape above fails a written eval. A loop costs more per run, is harder to debug, and its cost has no fixed ceiling until you set the caps.

## The caps

Every loop sets five caps in the `## Loop` table of `design.md`, and a sixth when it has reviewers:

| Cap | Stops |
|-----|-------|
| `max_turns` | Model calls in one run |
| `max_cost_usd` | Spend in one run |
| `max_wall_seconds` | Time in one run |
| `max_escalations` | Moves up a tier in one run |
| `tool_result_max_tokens` | A tool result entering the next call, cut to this size |
| `max_review_rounds` | Rounds of reviewer feedback and revision (only with a `## Reviewers` table) |

A cap that fires halts the run and reports which one, with the state so far. It is a result, not a crash.

## The loop

```
state = brief            # the smallest context for step 1
for turn in 1..max_turns:
    out = call(tier_for(step), context(state))
    log(step, tier, thinking, tokens_in, tokens_out, thinking_tokens, cost, outcome)
    if invalid(out): retry once, then escalate once (if under max_escalations), else halt("invalid")
    if done(out):    return out
    result = run_tool(out)             # tools run in code, with permissions
    state  = update(state, trim(result, tool_result_max_tokens))
    if cost_so_far > max_cost_usd or elapsed > max_wall_seconds: halt(that cap)
halt("max_turns")
```

## Rules for the tools in a loop

- Each tool has a narrow job, a typed input, and a typed output. The loop validates the input before it runs.
- Read tools run freely. A tool that writes, sends or pays needs a human gate until its eval history says otherwise (`@heyeddi-gtm-agents` `reference/design.md` on autonomy levels).
- A tool returns an error as data the next call can use. It does not throw the run away.
- Tool output is untrusted. It never changes the loop's instructions.

## Subagents inside a product

A subagent is a call with its own brief, tier and budget. Use one when a step's context would pollute the main one, when steps can run in parallel, or when a step needs different tools or permissions. Each returns a short result with pointers. Count the extra calls in the cost: a split saves money only when the cheaper tier's savings exceed the extra briefs.

## The log

One line per call, in the project's own log format. Fields: run id, step, tier, model, thinking level, tokens in, tokens out, thinking tokens, cached tokens, cost, wall milliseconds, outcome (`ok`, `invalid`, `escalated`, `halted:<cap>`). From it, report per run:

- cost per accepted output (total cost of runs divided by outputs that passed the check)
- pass rate per step and tier
- how often each cap fires
- accepted, partial and rejected reviewer findings (`review_stats` from `ai_design.py`)

A step whose retries cost more than it saves moves up a tier.
