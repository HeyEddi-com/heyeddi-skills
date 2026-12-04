# Bounded waits

Every wait ends. A watcher with no deadline hangs the turn when a check stays queued, a runner never starts, or a required check never reports.

## Watching PR checks

Run it in the background with a deadline and stop on the first failure:

```bash
timeout 900 gh pr checks <N> --watch --fail-fast
```

| Exit | Meaning | Do |
|---|---|---|
| 0 | every check passed | go on |
| 1 | a check failed | `gh run view <run-id> --log-failed`, fix, push, watch again |
| 8 | checks still pending | treat as a timeout |
| 124 | the 15 minutes ran out | treat as a timeout |

On a timeout:

1. Run `gh pr checks <N>` once.
2. List each check that is still pending, with its URL.
3. Rerun a check that never started once: `gh run rerun <run-id> --failed`.
4. If it is still pending, stop waiting. Finish the turn with the pending checks under **Needs you**.

Never start a second watcher on a PR while one is running. Never wrap a wait in `sleep` or `until` loops.

## Retry loops

"Fix, then rerun until it passes" stops after 3 tries on the same failure. On the third failure, stop. Report the exact error, what you tried, and what you need, under **Needs you**.

## Servers and watch modes

A dev server, `vitest` watch mode, or any process that runs until Ctrl+C starts in the background, and you stop it when the check that needed it is done. Give any readiness wait a deadline.
