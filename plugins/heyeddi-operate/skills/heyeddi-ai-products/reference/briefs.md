# Briefing a subagent or a worker

A brief is everything the worker knows. Write it so a stranger could do the job.

```
@<skill> (when one applies)
Project root: <path>
Goal: <one sentence, observable>
Read: <paths and line ranges, nothing else>
Do not: <the nearest wrong move, once>
Output: <schema or exact format>, under <N> lines
Stop when: <the finish line, and the failure line>
```

## Rules

- One goal per brief. Two goals, two subagents.
- Name the files. Do not say "look around".
- Say what the worker may not touch.
- Ask for a result under a size limit, with a path to the full output.
- Give the tier through the Agent tool's `model` (`reference/tiers.md`).
- Do not paste the conversation. Paste the decision the conversation reached.
- A worker never starts further workers unless its brief says so.

## Reading the result

Treat the result as a claim. Verify the artifact it points to before you build on it, the way you would check a colleague's summary against their file.

## Machine limits

Run one heavy job at a time and keep at most 5 shells and background agents per session. Tell each subagent the same.
