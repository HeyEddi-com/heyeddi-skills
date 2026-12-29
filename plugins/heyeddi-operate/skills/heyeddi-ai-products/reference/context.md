# Smallest context

A call is as good as its context and as cheap as its size. The aim is the least text that still lets the step pass its eval.

## What goes in

1. The task in one sentence.
2. The output schema and the stop rule.
3. The facts the step cannot work without, each with its source.
4. A few accept and reject examples when the output is judged by shape or tone.
5. Anything that never changes (rules, schema, tool list) first, so it can be cached. Anything that changes each call last.

## What stays out

- The conversation, earlier steps' reasoning, and other workers' briefs.
- Whole files when one function or section answers the step. Pass a path and a line range, or let the step read it.
- Tool results above `tool_result_max_tokens`. Keep a summary and a pointer.
- Rules for tasks the step will not do.
- Secrets. A step that needs access gets a scoped tool, not a key in its prompt.

## Set the number

1. Build the context for the step by hand.
2. Count the tokens. Write the count in `Context tokens`.
3. Remove one item at a time and re-run the step's eval. Keep a removal while the pass rate holds.
4. Set `context_ceiling_tokens` for the loop a little above the largest step. The check fails a step above it.

## Moving context between steps

- Pass results as structured fields, not as the prose that produced them.
- A worker returns the result plus a pointer to its evidence. The next step reads the pointer only when it needs it.
- Long jobs write state to a file or a table and re-read the part they need, instead of carrying it in the window.
- Compact a long history into a summary the loop itself writes, with the decisions and open items kept verbatim.

## Cache

Cached input costs less and returns faster. Order the call so the stable part comes first and does not change between calls: no timestamps, ids or per-run values above the cache point. Check the provider's cache rules and minimum size before relying on it.
