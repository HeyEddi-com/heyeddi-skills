# heyeddi init

One command sets a project up, in the same order every time, and says what it decided and why.

```bash
python .agents/skills/heyeddi/scripts/heyeddi_init.py --project-root . --md --dry-run
python .agents/skills/heyeddi/scripts/heyeddi_init.py --project-root . --md --connected crm=hubspot
```

## The eight steps

| # | Step | What it does | Writes |
|---|------|--------------|--------|
| 1 | workspace | Refreshes `.heyeddi/skills-index`, `AGENTS.md` and `.cursor/rules/heyeddi-always-on.mdc` (`sync.py`). | those files |
| 2 | setup | Creates `.heyeddi/stack.json` with defaults when it is missing (`@heyeddi-setup`). | `stack.json` |
| 3 | skills | Lists every installed skill (project, user, plugins; any author), its package, overlaps with a winner, duplicate installs. | nothing |
| 4 | project | Reads repo files for stacks, project kind, test layers, deploy hints and environments. Every line names its evidence. | nothing |
| 5 | apps | Lists business apps that are configured and which are confirmed for this project. | nothing |
| 6 | data | For each kind of data, decides where it is read from and written to. | nothing |
| 7 | save | Writes only the `stack.json` keys that are not set yet: `project`, `environments`, `testing`, `deploy`, `skills.packages`, `connectors`, `data`. | `stack.json` |
| 8 | verify | Validates `stack.json` and runs the cross-checks (deploy, testing, environments, connectors, data). | nothing |

`--dry-run` writes nothing, not even the workspace files. A second run finds nothing to add.

## Confirmed apps

An app is **confirmed** for the project when one of these is true:

1. `.heyeddi/stack.json` already names it under `connectors`.
2. This project's own MCP config names it (`.mcp.json`, `.cursor/mcp.json`, `.vscode/mcp.json`).
3. The agent found its tools in its own tool list and passed `--connected KIND=APP`.

Plugin-bundled and user-level MCP files are listed under "configured elsewhere" but are not written into the project: they may need a sign-in, and they belong to the machine, not the repo. Only server names are read, never commands, URLs, headers or secrets.

## The data decision

Data kinds are in `reference/connectors.json` under `data_types`: `leads`, `touches`, `drafts`, `evidence`, `metrics`, `revenue`, `backlog`, `incidents`, `content`, `documents`. Each gets `read_from` and `write_to`, either `repo` or an app kind. The rule is fixed:

- **read_from**: the first app kind that can hold this data and is confirmed and not `none`. Otherwise `repo`.
- **write_to**: `repo`, unless `stack.json` already gives that app kind enough access: `draft` for `drafts` and `content`, `write` for the rest. Detection alone never routes a write to an app.

So a fresh project reads from the apps it has and writes only to files. The user opts in per app by raising `connectors.<kind>.access`, then runs init with `--redo-data` to recompute the routes. Data about people (`leads`, `touches`, `drafts`, `evidence`) gets a warning whenever its `write_to` is an app, because it leaves the repository.

`check` reports an error when `write_to` names an app whose access is too low, or `none`, and a warning when an app kind does not usually hold that data.

## What init never does

Install or delete a skill. Send, publish, charge or delete anything. Copy data from one app to another. Overwrite a `stack.json` key that is already set (except the `data` block, and only with `--redo-data`). Read or print a credential.

## After init

- `skill_packages.py recommend --md` shows the packages to install and other publishers' plugins that pair with the project.
- `skill_packages.py check` re-validates after a hand edit.
- Each GTM, product and ops skill reads `connectors` and `data` from `stack.json` (see its "Connected apps" section).
