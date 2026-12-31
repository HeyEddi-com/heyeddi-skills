---
name: heyeddi-local-first
description: "ALWAYS-ON permission and local-first gate for every agent. check_permission.py decides allow / ask / deny for commit, push, PR, merge, release, and dev / staging / prod reads and writes from the agent preset in .heyeddi/stack.json (default balanced). terraform plan is allowed and must be summarized. Use before any git write, gh write, publish, database client, infra, Terraform, gcloud, Firebase, Kubernetes, or Google account change."
version: 1.2.9
product-version: 3.37.0
author: HeyEddi-com
---

# Local first

**Script paths:** `<skills>` in a command is the folder that holds this skill's folder (the parent of the folder with this `SKILL.md`). It differs between a project install and a home-folder install, so use the real path of the copy you loaded.

**Settings (on activation):** run `python3 <skills>/heyeddi-local-first/scripts/_skill_settings.py --project-root .` and use the values it prints (`agent.preset`, `agent.permissions`, `git.default_branch`, `git.environments.production`, `git.environments.staging`, `git.environments.dev`, `targets`). Each comes with its source: project `stack.json`, personal `preferences.json`, git, or the default. Exit 1 means a value is invalid: fix it with `@heyeddi-setup` `write_setup.py` first.

**Always on** for every agent that loads HeyEddi skills (Cursor, Claude, Codex, Cloud Run, or any other host). Edit code and Terraform in the repo. `check_permission.py` alone decides what may run against a live system. A cheap read runs in every environment under every preset. A costly read asks once. Writes, infrastructure changes, and production changes stay gated: under `balanced`, dev writes run, staging writes ask once, and prod writes are denied.

## Permission gate

Before commit, push, PR writes, merge, release or publish, a database client, or any Terraform, OpenTofu, Pulumi, gcloud, GAM, Firebase, kubectl, Helm, aws, gsutil, bq, or Google API command, run:

```bash
python <skills>/heyeddi-local-first/scripts/check_permission.py --check --command "<the exact command>"
```

From this hub, the script path is `skills/heyeddi-local-first/scripts/check_permission.py`.

| Exit | `decision` | Agent does |
|------|-----------|------------|
| 0 | `auto` | Run it. No question, no status report. |
| 2 | `ask` | Ask once. Batch it with any other open question. On a yes, rerun with `--approved` and continue. Keep working on everything else while you wait. |
| 1 | `deny` | Never run it, not through `bash -c`, a script, or an API. Hand that one step to the user or the deploy pipeline and finish the rest of the task. |

The policy is `agent.preset` plus `agent.permissions` in `.heyeddi/stack.json` (`@heyeddi-setup` `reference/stack-schema.md`). No policy means `balanced`:

| Action | `balanced` |
|--------|-----------|
| Commit, push a feature branch, open or update a PR, rerun CI | auto |
| Merge into dev, test, staging, or a stacked parent (after `@pre-merge-gate --signoff` exits 0) | auto |
| Merge or push into the production branch (never better than ask, under any preset) | ask |
| Push to the staging branch, release, publish, push a tag | ask |
| Read dev, staging, prod (logs, describe, list, `SELECT`, one object download, look and navigate); `auto` in every preset | auto |
| Costly read: `bq query` with no `--maximum_bytes_billed`, a recursive `gsutil` / `gcloud storage` / `aws s3` copy or sync, `pg_dump` / `mysqldump` / `mongodump` / `mongoexport` against a live server | ask |
| Write dev | auto |
| Write staging | ask |
| Write prod | deny (deploy pipeline) |

Hard limits, under every preset: force push or delete on a protected branch, destructive statements on prod (`DROP`, `TRUNCATE`, `delete`, `destroy`), `gh repo delete`, prod writes never better than `ask`.

The env comes from the command's shell words, with quotes removed and `# comments` dropped. A prod name anywhere (or a `targets.prod` entry from `stack.json`) makes it prod. Dev or staging come only from target values: `--project`, `--context`, `--host`, `--profile` and similar flags, connection URLs, and `$..._URL` variables, and only when every target value agrees. An IP, an unnamed target, or a label like `--tags=dev` never lowers it: an unnamed remote write counts as prod.

`classify_command.py` stays as the infra classifier underneath. `"action": "plan"` (`terraform plan`, `tofu plan`, `pulumi preview`, `ansible-playbook --check`) runs; summarize what it would create, change, or destroy, then keep going.

A plan command is `terraform plan`, `tofu plan`, `pulumi preview`, or `ansible-playbook --check`.

## Process

1. Change the Terraform, config, or app code in the working tree.
2. Run the gate on the plan command. Exit 0 means run the plan.
3. Warn the user. Quote the resource addresses the plan would add, change, or destroy.
4. Commit and review that diff. Run an apply when `check_permission.py` allows that exact command (a named dev target; staging after one yes). A prod apply stays in the project's deploy pipeline (Cloud Build `terraform-release` for HeyEddi Code Review). Then keep going with the rest of the task.

## What counts as a read

A SQL payload is a read when it has no write keyword outside string literals and comments: `WHERE kind = 'delete'` and `replace(name, ...)` stay reads. A Mongo `--eval` is a read when it calls no write method. An interactive `psql` or `mongosh` session counts as a write, since it can do anything. `bq query` is a read unless it writes, sets `--destination_table`, or replaces a table. A `cp` or `rsync` from `gs://` or `s3://` to a local path is a read; any other direction is a write.

## What counts as a live write

Under `balanced` these run on dev, ask on staging, and are denied on prod or an unnamed target.

- `terraform` / `tofu` `apply`, `destroy`, `import`, `refresh`, `state rm`, `workspace delete`
- `gcloud` writes (`delete`, `deploy`, `create`, `submit`, IAM changes). `list`, `describe`, `get`, `config`, and `auth` stay allowed.
- GAM writes, including calendar account changes. `gam info` and `gam print` stay allowed.
- `firebase deploy`, kubectl writes, `helm upgrade`, aws writes, `gsutil rm`, uploads with `gsutil cp` / `gcloud storage cp` / `aws s3 cp`, `gcloud storage rm` / `mv`, `bq` statements that change data
- A POST, PUT, PATCH, or DELETE request to a Google API
- The same commands wrapped in a shell, a Python one-liner, command substitution, or a local script

`firebase emulators:start` is local and stays allowed.

## Tools

| Script | Purpose |
|--------|---------|
| `check_permission.py --check` | The gate. Exit 0 allow, 2 ask, 1 deny. `--approved` after the user's yes. |
| `classify_command.py --check` | Internal to the gate: spots live infrastructure writes. Its exit 1 means "live write", not "forbidden"; `check_permission.py` decides. |

## Related

- `@heyeddi` always-on list
- `@engineering-excellence` for the code change gate
- HeyEddi Code Review `cloudbuild.yaml` step `terraform-release` is the reviewed apply path
