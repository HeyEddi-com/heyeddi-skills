# HeyEddi Reviewer

Review a PR like a human reviewer, then respond to every review comment with fixes and in-thread replies.

Package id `review` (workflow). Requires: `core`. 9 skills.

Install in Claude Code:

```
/plugin marketplace add HeyEddi-com/heyeddi-skills
/plugin install heyeddi-reviewer@heyeddi-skills
```

Then ask for the job in plain words, or name a skill with `@skill-name`.

## Skills

`heyeddi`, `heyeddi-orchestrator`, `heyeddi-setup`, `heyeddi-communication`, `heyeddi-local-first`, `engineering-excellence`, `pre-merge-gate`, `heyeddi-pr-review`, `heyeddi-pr-respond`

Generated from [`packs/heyeddi-reviewer.json`](../../packs/heyeddi-reviewer.json) by `scripts/build-packages.py`:

```bash
./scripts/build-packages.py && ./scripts/sync-plugins.sh
```

See [docs/packages.md](../../docs/packages.md).
