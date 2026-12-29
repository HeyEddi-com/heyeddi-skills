# Bounded waits

Every wait ends, and ends with the result in hand. `gh pr checks` in plain watch mode fails both ways: a check that stays queued, a runner that never starts, or a required check that never reports keeps it open forever. When it does end, it prints a table and says nothing of why a check failed.

## Watching PR checks

Run `@heyeddi-ci-fails` `watch_checks --pr <N>` in the background. It waits 15 minutes at most and prints one JSON result, which is what you act on:

| Outcome | Exit | Result holds | Do |
|---|---|---|---|
| `green` | 0 | every check passed | run `pre_merge_gate.py --signoff` |
| `failed` | 1 | each failing check: name, link, tail of the failed Actions log | fix the cause, push, watch again |
| `pending` | 2 | the checks still running or queued | rerun a check that never started once, then Needs you |
| `unreadable` | 3 | why `gh` could not be read | use the GitHub MCP `pull_request_read`, or Needs you |
| `none` | 4 | no check registered within 2 minutes | confirm the workflow triggers on this PR, then Needs you |
| `moved` | 5 | the new head SHA | a push arrived: watch again |

It stops at the first failure so you can start fixing while other checks run. `--no-fail-fast` waits for all of them.

Where the script is not installed, fall back to `timeout 900 gh pr checks <N> --watch --fail-fast` (exit 8 or 124 means pending), then `gh pr checks <N>` once and `gh run view <run-id> --log-failed` for each failure.

Never start a second watcher on a PR while one is running. Never wrap a wait in `sleep` or `until` loops.

## Long local jobs

A test suite, an audit, the cost check, the gate, or a render runs in the background through `bounded_run`, not bare:

```bash
python3 scripts/bounded_run.py --timeout 1800 --name tests -- <command>
```

It kills the command and its children at the deadline and prints one JSON result:

| Outcome | Exit | Result holds | Do |
|---|---|---|---|
| `passed` | 0 | the log path | go on |
| `failed` | 1 | exit code and the tail of the output | fix the cause, run again |
| `timeout` | 2 | the tail, so you see where it stuck | rerun once with a longer `--timeout` only if the log shows progress, else Needs you |
| `error` | 3 | why it could not start | fix the command |

The full output is in `log_path`. Read the result before you say the job passed or failed.

## After a merge

A merge can start a workflow, such as `release.yml` on `main`. Wait for it with `@heyeddi-ci-fails` `watch_run`:

```bash
watch_run --workflow release.yml --sha <merge commit> --tag <vX.Y.Z>
```

The merge commit is `gh pr view <N> --json mergeCommit -q .mergeCommit.oid`. It returns `green` (with `--tag`, the release exists), `failed` with the log tail, `pending`, `none` (no run started for that commit), or `unreadable`. Never rerun a failed release: fix it on a new branch.

## Retry loops

"Fix, then rerun until it passes" stops after 3 tries on the same failure. On the third failure, stop. Report the exact error, what you tried, and what you need, under **Needs you**.

## Servers and watch modes

A dev server, `vitest` watch mode, or any process that runs until Ctrl+C starts in the background, and you stop it when the check that needed it is done. Give any readiness wait a deadline.
