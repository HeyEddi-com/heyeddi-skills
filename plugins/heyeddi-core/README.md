# HeyEddi Core

The always-on spine: router, setup gate, chat style, permission gate, engineering audit and merge gate. Every other HeyEddi package builds on it.

Package id `core` (always-on). Requires: nothing. 7 skills.

Install in Claude Code:

```
/plugin marketplace add HeyEddi-com/heyeddi-skills
/plugin install heyeddi-core@heyeddi-skills
```

Then ask for the job in plain words, or name a skill with `@skill-name`.

## Skills

`heyeddi`, `heyeddi-orchestrator`, `heyeddi-setup`, `heyeddi-communication`, `heyeddi-local-first`, `engineering-excellence`, `pre-merge-gate`

Generated from [`packs/heyeddi-core.json`](../../packs/heyeddi-core.json) by `scripts/build-packages.py`:

```bash
./scripts/build-packages.py && ./scripts/sync-plugins.sh
```

See [docs/packages.md](../../docs/packages.md).
