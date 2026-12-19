# `.heyeddi/stack.json`: what the orchestrator reads

**Date:** 2026-12-12 · Schema: [`reference/stack.schema.json`](../reference/stack.schema.json)

One file, read at the start of every session. Each key is checked by the shared `_skill_settings.py` (one copy per skill, byte for byte the template in `templates/skill/scripts/`). A missing key is never an error; an invalid one names the key and what it takes. Write values with `@heyeddi-setup` `write_setup.py --json '{"deploy.targets.prod.method": "ci"}'`, or let `skill_packages.py apply --write` fill what the repo shows.

Existing keys (`git`, `agent`, `design`, `communication`, `backlog`, `docs`, `targets`, `ai`, `frontend`, `backends`, ports, `setup`) are unchanged. New blocks:

| Block | Says | Filled from |
|-------|------|-------------|
| `project` | `name`, `about` (one line, written by a person), `kind` (web-app, api, mobile-app, library, cli, site, infra, monorepo, other), `stacks` | `package.json`, `pyproject.toml`, `pubspec.yaml`, `firebase.json`, `*.tf` (not `about`) |
| `commands` | Name to shell command: `install`, `dev`, `build`, `lint`, anything else the project runs. Test commands live in `testing` | `package.json` scripts, `uv.lock`, ruff |
| `map` | Name to `{path, about}` or `{url, about}`: what is worth opening and when (architecture, decisions, CI, tests). A `path` is relative to the repo and must exist. A `url` is an https docs index (llms.txt style) and also the only remote host `doc_nav.py` may read | files that exist: `README.md`, `AGENTS.md`, `docs/architecture.md`, `.github/workflows`, `tests`; `motion` (url) when `package.json` depends on `motion`, `motion-v` or `framer-motion` |
| `skills` | `packages` wanted, `disabled` skills, `prefer` (capability to skill), `overlap_policy` | `skill_packages.py recommend` |
| `environments` | Per name: `kind` (local, dev, staging, prod), `url`, `branch`, `access`, `login` | `git.environments`, the dev server port |
| `deploy` | `strategy`, and per environment `method`, `trigger`, `command`, `approval`, `verify`, `rollback` | `.github/workflows`, `firebase.json`, `vercel.json`, `eddi-ci.yaml` |
| `testing` | `layers` (layer to command) and per environment which `layers` run and which `login` | `package.json` scripts, `pytest`, `pubspec.yaml` |
| `tools` | Per tool name: `state` (`ready`, `installed`, `not-signed-up`, `off`) and `key_env`, the NAME of an env var that holds a key (never the key). A name not in the hub catalog can add `job`, `kind`, `account`, `get`, `use_when`. | `skills/heyeddi/reference/tools.json` and `skill_packages.py tools --job <job>` |
| `data` | Per data type (`leads`, `touches`, `drafts`, `evidence`, `metrics`, `revenue`, `backlog`, `incidents`, `content`, `documents`): `read_from` and `write_to`, each `repo` or a connector kind | `heyeddi init` ([rules](../skills/heyeddi/reference/init.md)) |
| `connectors` | Per kind (`crm`, `email`, `calendar`, `analytics`, `billing`, `support`, `ticketing`, `monitoring`, and more): `app` and `access` (`none`, `read`, `draft`, `write`; default `read`) | `.mcp.json`, plugin `.mcp.json` files, and the app tools in the agent's tool list |

```json
{
  "project": {"kind": "web-app", "stacks": ["vue", "fastapi", "firebase"]},
  "skills": {
    "packages": ["core", "product", "design", "vue-ui", "web-engineering", "review"],
    "prefer": {"code-review": "heyeddi-pr-review"},
    "overlap_policy": "heyeddi"
  },
  "environments": {
    "local":      {"kind": "local",   "url": "http://localhost:5173", "access": "full"},
    "staging":    {"kind": "staging", "url": "https://stg.example.com", "branch": "dev",  "access": "read-only", "login": "STAGING_TEST_USER"},
    "production": {"kind": "prod",    "url": "https://example.com",     "branch": "main", "access": "read-only"}
  },
  "deploy": {
    "strategy": "ci",
    "targets": {
      "staging":    {"method": "ci", "trigger": "merge:dev",  "approval": "auto", "verify": "npm run smoke -- --env staging"},
      "production": {"method": "ci", "trigger": "merge:main", "approval": "user", "rollback": "redeploy the previous tag"}
    }
  },
  "testing": {
    "layers": {
      "unit": {"command": "pytest -n 2"},
      "e2e":  {"command": "npx playwright test"}
    },
    "environments": {
      "local":      {"layers": ["unit", "integration", "component", "e2e"]},
      "staging":    {"layers": ["smoke"], "login": "STAGING_TEST_USER"},
      "production": {"layers": ["smoke"]}
    }
  }
}
```

## Rules the validator and `check` enforce

- `login` is the **name** of an environment variable or fixture, never a password or token.
- Only a `local` environment may have `access: full`. A hosted environment (dev, staging, prod) is read and navigated, never written to ([`reference/testing.md`](../skills/heyeddi/reference/testing.md)). `check` warns when `e2e`, `integration` or `load` is listed for a read-only environment: those layers may only look there.
- A `prod` deploy target with `approval: auto` is an error. Production deploys wait for the user.
- A `prod` target without `rollback` is a warning; `@heyeddi-ops` writes the runbook section.
- `connectors.<kind>.access` never means permission to send, publish, charge or delete: those need a yes in chat for that action. `draft` allows unsent drafts, `write` allows creating and updating records ([connected apps](../skills/heyeddi/reference/connected-apps.md)).
- `data.<type>.write_to` naming an app needs `connectors.<kind>.access` of `draft` (drafts, content) or `write` (the rest). Data about people written to an app gets a warning.
- `deploy.targets.<name>` and `testing.environments.<name>` should name an entry in `environments`.
- `environments.<name>.branch` should match `git.environments.<name>`.
- `skills.packages` entries must be known package ids; installed state is compared with what `scan` finds.

## The index

This file is where an agent learns how to work in the project, so the answer to "how do I test this?" is never a search. `commands`, `testing` and `map` hold the facts; `docs_sync.py check` fails a `map` path that points at nothing or at an empty file and lists the keys still missing (`project.about`, `testing.layers`, `commands`, `map.architecture`). No doc is created from a template to fill a gap: the gap is written from the real code.

`@heyeddi` `scripts/doc_nav.py` reads the `map` sources without loading whole files: `list`, `outline`, `find`, `section`, `grep`, `read`. A ref is a map key, a repo path, `skill:<name>/<file>`, or `<key>:<page>` for a remote source. Local files are read live, so there is no index to rebuild. Remote pages are cached with their ETag, re-checked once a day, and refetched once when a section or grep misses. `doc_nav.py check` reports a remote source that changed (exit 1); `doc_nav.py refresh [key]` rebuilds it on demand.

## Session start

`heyeddi_session_start.py` runs `skill_packages.py brief` and adds a **Project index** block to the session context: what the project is, commands, test commands per layer, which layers run in each environment (and the login variable name), environments, deploy methods, the `map` with each file's reason, skill packages, unresolved overlaps, and what is not written down yet. Skills read the same keys through their `manifest.json` `settings` list.
