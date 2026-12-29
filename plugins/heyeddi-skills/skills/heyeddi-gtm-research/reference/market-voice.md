# Market voice

Goal: the words buyers use, the tools they compare, the complaints, and where they talk.

## Steps

1. Write the question in one line: who, what pain, what period. Put it under `## Question`.
2. Run `/last30days <problem phrase>`, then `/last30days <category> --competitors`. Record each run under `## Runs` with its date, topic, and sources that returned results.
3. List the saved signals: `python3 scripts/import_signals.py --match <topic> --since <date> --min-score 25`.
4. Copy phrases as the buyer wrote them. Paraphrase only for length, and keep the link.
5. Group by what they mean: pain words, tool names, complaints about a competitor, places.

## What counts

| Item | Counts as | Never counts as |
|------|-----------|-----------------|
| A thread describing the problem | The pain exists and has words | Proof your ICP buys |
| A complaint about a competitor | A hook and an objection to answer | Permission to message the poster |
| A tool comparison | Evidence for the alternatives list | Proof you win |

## Not reachable

If last30days is not installed or a source returned nothing, write `Assumption: <where the talk happens>. Validate: run /last30days on <topic>` and keep going.
