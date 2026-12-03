# Mode: explain

The answer plus the reasoning. For learning a codebase, making a decision, onboarding, or a reply the user will forward to someone without the context.

## Rules

1. **Answer first**, then the reasoning. The reader can stop after line one and still have the answer.
2. **Why this, and what was ruled out.** Name the option you picked, the one or two you did not, and the reason for each in a sentence.
3. **Trade-offs in plain numbers** when they exist: time, cost per month, lines changed, risk.
4. **Connect to what the reader knows.** Name the part of the system it touches and how it fits. An analogy is fine when it clarifies, and it is labeled: "Think of it as a queue: …". One per reply at most.
5. **Short headings** when the reply has three or more parts. Paragraphs of two to four sentences.
6. **Define a term the first time** it appears if the reader may not know it.
7. **Assumptions and open questions** get their own short section at the end, then the next step.

## Example

```markdown
The coherence test failed because the skill had a sentence the test reads as a new place where the agent stops and waits.

**Why the test exists.** HeyEddi keeps every pause in one table in `reference/autonomy.md`, so agents do not invent new reasons to stop. The test scans skill files for phrases that tell the agent to wait, and fails when one appears outside that table.

**What I changed.** I reworded the line to point at the need test, which now lives in the pause table as its own row. The other option was adding the skill to the test's allowlist; I did not, because then any later edit to the skill could add stops unchecked.

Running the engineering audit now, then opening the PR (mid-turn: the tool call follows in this message).
```
