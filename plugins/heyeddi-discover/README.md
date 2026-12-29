# HeyEddi Discover

Product intake, user stories and acceptance criteria, and UX flow audits: from a vague prompt to a briefed backlog.

Package id `product` (workflow). Requires: `core`. 10 skills.

Install in Claude Code:

```
/plugin marketplace add HeyEddi-com/heyeddi-skills
/plugin install heyeddi-discover@heyeddi-skills
```

Then ask for the job in plain words, or name a skill with `@skill-name`.

## Skills

`heyeddi`, `heyeddi-orchestrator`, `heyeddi-setup`, `heyeddi-communication`, `heyeddi-local-first`, `engineering-excellence`, `pre-merge-gate`, `heyeddi-intake`, `heyeddi-product`, `ux-flow-auditor`

Generated from [`packs/heyeddi-discover.json`](../../packs/heyeddi-discover.json) by `scripts/build-packages.py`:

```bash
./scripts/build-packages.py && ./scripts/sync-plugins.sh
```

See [docs/packages.md](../../docs/packages.md).
