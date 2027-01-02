# Testing: test first, at the layers the change can break

**Date:** 2026-11-23

Every HeyEddi skill that changes code follows this. TDD is the default. It is not a ritual: write the tests that matter for this change.

## Loop

1. Write or update the test that states the behavior. For a bug, the test reproduces it.
2. Run it and read the failure.
3. Write the code.
4. Run it green, then refactor.
5. Run the project's test command for everything you touched. The commands are `testing.layers` in `.heyeddi/stack.json` and the session start prints them; if a layer you need has none, add it from the repo (`package.json`, `pyproject.toml`, CI file) in the same change. Run the full suite before the PR when it is fast.

## Pick the layers

| The change touches | Test it with |
|--------------------|-------------|
| Logic: a function, composable, store, service method, parser | Unit test |
| A boundary: API route, DB query, Firestore or security rules, queue, auth, an external client | Integration test against a local emulator, test DB, or test client |
| A component's states and events | Component test |
| A user flow: navigation, form, sign-in, visible state across screens | Playwright on the **local** app, signed in with the project's test login |
| A bug | A failing test at the lowest layer that reproduces it |
| Terraform | `terraform validate` and `terraform plan` (summarize it); policy tests when the repo has them |

Use the layers the change can break, not every layer every time. A new API field with a form needs an integration test and a component or Playwright test. A pure function needs a unit test.

Skip a test only for docs, copy, typos, or pure styling that visual QA covers. Say which layers you skipped and why in the final summary. The engineering audit, the cost check, the pre-merge gate, the full suite, and CI are never skipped: run them, in the background through `bounded_run` when they are long (`reference/bounded-waits.md`). A layer the change can break is not skippable because it takes longer or needs setup: set it up and run it.

## Test login

Use the project's documented test login (env var or local fixture). If there is none, create one in the local database or emulator through the project's seed or fixture path. If that is not possible, stub auth in the test and list the gap in the final summary. Never use a personal account. Never commit a secret.

## When local cannot reproduce

1. Local first. Always.
2. Test or staging, then production: logs, traces, `describe`, `SELECT`, a single object download, look and navigate. Run `@heyeddi-local-first` `check_permission.py` on the command; every preset runs a cheap read without a question. A costly read (a BigQuery scan with no `--maximum_bytes_billed`, a recursive bucket copy, a database dump) asks once.

On any hosted environment: read, never write. Do not create, edit, delete, submit, send, pay, or change settings; those go through `check_permission.py` as writes, and production ones need the user's yes to the exact command. Do not run a test that clicks a destructive control. If the bug only shows after a write, reproduce the write locally with the data you observed.

## Where the commands and environments are written down

`.heyeddi/stack.json` can hold them (`reference/skill-packages.md`):

- `testing.layers.<layer>.command` is the command for a layer. Run that one, not a guess.
- `environments.<env>.access` is `full` only for a local environment. Every hosted environment is `read-only`: the validator rejects `full` there.
- `testing.environments.<env>.layers` lists the layers that run against that environment. On a read-only environment `smoke` means loading pages and reading status, never submitting a form. `e2e`, `integration` and `load` listed there are flagged by `skill_packages.py check`: they may only look.
- `login` names the variable or fixture holding the test login. Never a personal account, never a printed value.
