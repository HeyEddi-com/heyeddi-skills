# stack.json prefs schema (@heyeddi-setup)

**Date:** 2026-12-02

Setup owns **git/env + agent** prefs. Tech keys (`frontend`, `backends`, `api_port`, `web_port`) live in the same file and are filled by the scaffold skills.

Every key is listed once in `scripts/_skill_settings.py` `KEYS`: its type, allowed values, default, and whether a person may set it. `write_setup` refuses an invalid value on every write path (`--json`, `--merge-stack`, `--defaults`). `verify_setup --check` fails on a missing required key or any invalid value, and lists keys nobody reads under `unknown`.

## Each skill checks its own settings

A skill names the keys it reads in its `manifest.json` `settings` list. On activation it runs its copy of `scripts/_skill_settings.py --project-root .`, which prints each key's value and source: `project` (stack.json), `personal` (preferences.json), `git`, or `default`. A missing key is never an error. Exit 1 names an invalid value and the file that holds it. Nothing is written.

- `verify_setup.py --skill <name>`: the same output for one installed skill.
- `verify_setup.py --all`: every key in stack.json with its source.
- Inside a linked worktree with no stack.json of its own, every reader uses the main checkout's copy.
- The template is `templates/skill/scripts/_skill_settings.py`. Every copy must match it byte for byte; a test checks this.

## `ai`: models for AI features (@heyeddi-ai-products)

Which model sits behind each tier (`route`, `work`, `plan`, `deep`) for each provider, with the thinking levels it accepts, its prices, the date someone read the provider's page, and an optional `sunset` date. A row here replaces the skill's shipped default for the same provider and tier. Fields and the refresh procedure: `@heyeddi-ai-products` `reference/providers.md`.

```json
"ai": {
  "provider": "google",
  "max_age_days": 30,
  "providers": {
    "google": {
      "docs": "https://aistudio.google.com/docs/models",
      "tiers": {
        "route": {"model": "gemini-3.5-flash-lite", "thinking": ["minimal", "low", "medium", "high"],
                  "input_usd": 0.30, "output_usd": 2.50, "checked": "2026-12-07"}
      }
    }
  }
}
```

## Example (complete prefs)

```json
{
  "frontend": "vue",
  "backends": ["fastapi"],
  "git": {
    "preset": "main_staging_dev",
    "default_branch": "dev",
    "pr_base": "dev",
    "environments": {
      "production": "main",
      "staging": "staging",
      "dev": "dev"
    },
    "worktrees": false,
    "custom_workflow": null
  },
  "agent": {
    "preset": "balanced",
    "permissions": {
      "merge": "ask",
      "write": { "staging": "ask" }
    }
  },
  "targets": {
    "prod": ["acme-prod-123", "gke_acme_prod"],
    "staging": ["acme-stg-456"]
  },
  "design": {
    "taste": "on",
    "penpot": "auto"
  },
  "communication": {
    "mode": "audhd"
  },
  "setup": {
    "version": 1,
    "updated": "2026-09-06"
  }
}
```

`main_dev` preset:

```json
"environments": {
  "production": "main",
  "staging": "dev"
}
```

## Required paths (verify_setup)

| Path | Values |
|------|--------|
| `git.preset` | `main_staging_dev` \| `main_dev` \| `custom` |
| `git.default_branch` | non-empty string |
| `git.pr_base` | non-empty string |
| `git.environments.production` | branch name |
| `git.environments.staging` | branch name |
| `git.worktrees` | boolean |
| `git.custom_workflow` | `null` or description string |
| `setup.version` / `setup.updated` | stamped by write_setup |

Optional: `git.environments.dev` (present on `main_staging_dev`).

Optional: `git.worktree_root`, the folder that holds linked worktrees as `<root>/<repo>/<topic>`. A relative path counts from the main checkout. When unset, the personal value applies, then `~/Documents/HeyEddi/worktrees`. `@heyeddi` `session_worktree.py path --topic <topic>` prints the place, and `claim` refuses a new worktree anywhere else. `verify_setup` prints it under `worktrees` with the two config files it read.

## Agent permissions (optional; read by `@heyeddi-local-first` `check_permission.py`)

| Path | Values |
|------|--------|
| `agent.preset` | `cautious` \| `balanced` (default) \| `autonomous` |
| `agent.permissions.<action>` | `auto` \| `ask` \| `deny` for `commit`, `push`, `push_protected`, `pr`, `merge`, `release`, `read_costly` |
| `agent.permissions.read.<env>` | same levels for `dev`, `staging`, `prod`; every preset sets `auto` |
| `agent.permissions.read_costly` | a read that bills or loads a live system: BigQuery with no byte cap, a recursive bucket copy, a database dump. `ask` in every preset |
| `agent.permissions.write.<env>` | same levels; `write.prod` is never better than `ask`, and every preset sets `ask`. `deny` refuses production changes, deletions included |
| `targets.<env>` | strings (GCP project, kube context, DB host) that mark a command as that env. A prod entry counts anywhere in the command; dev and staging entries count only in a target flag (`--project`, `--context`, `--host`, ...) or connection URL. Without them, names containing prod / staging / dev decide the same way, and an unnamed remote write counts as prod. |
| `agent.commit` / `agent.push` | legacy `ask` \| `auto`; accepted and ignored. Use `agent.preset` or `agent.permissions` |

Protected branches: `main`, `master`, `git.environments.production`, `git.environments.staging`, and `git.default_branch`.

## Design prefs (stamped on write, not required to pass verify)

| Path | Values |
|------|--------|
| `design.taste` | `on` only. `@taste-penpot` always owns look. |
| `design.penpot` | `auto` (default) \| `on` \| `off` |
| `communication.mode` | `direct` \| `explain` \| `audhd` \| `caveman`. Chat reply style, `@heyeddi-communication`. Optional: when unset, the personal default applies. `--defaults` never writes it. |

## Tech keys (filled by scaffolds, validated by setup)

| Path | Values |
|------|--------|
| `frontend` | `vue` \| `flutter` |
| `backends` | list of `fastapi`, `firebase` (legacy single `backend` is accepted) |
| `api_port` | port 1-65535; default `8090` |
| `web_port` | port 1-65535; unset means the dev server's own default |

Missing keys mean the same as the defaults: taste on, Penpot when connected, the personal chat mode or `direct`. `write_setup` fills them. Do not quiz which skills to install. `@heyeddi` sees which packs are installed (`heyeddi-skills`, `heyeddi-ci-skills`, `heyeddi-designer`).

## Backlog and documents (stamped on write, not required to pass verify)

| Path | Values |
|------|--------|
| `backlog.provider` | `local` (default) \| `mcp` |
| `backlog.mcp.server` / `backlog.mcp.project` | which MCP server and project, when `mcp` |
| `docs.provider` | `repo` (default) \| `mcp` \| `external` |
| `docs.mcp.server` / `docs.mcp.space` | which MCP server and space, when `mcp` |
| `docs.location` | where documents live, when `external` |
| `docs.keep` | repo documents to keep current with each backlog item |

Detail: `@heyeddi-product` `reference/backlog.md`. Commit `stack.json` in app repositories so every worktree reads the same choices. Record why in `decisions.md`.

## Custom workflow

If the user wants gitflow or anything else: set `git.custom_workflow` to a short description and `git.preset` to `custom`. Still require production + staging environment branch names.

## Personal prefs (`~/.heyeddi/preferences.json`)

One file per person, read by every project. It holds only the keys a person picks once for themselves (`scope: person` in `KEYS`): `communication.mode` and `git.worktree_root`. A project's `stack.json` value wins over it.

```json
{ "communication": { "mode": "audhd" }, "git": { "worktree_root": "~/Documents/HeyEddi/worktrees" } }
```

Write it with `write_setup.py --personal --json '{"communication.mode": "audhd"}'`; other keys are refused. `HEYEDDI_HOME` moves the folder (tests use it). `verify_setup` and `load_setup` print the resolved mode and its source: `{"communication": {"mode": "audhd", "source": "personal"}}`.
