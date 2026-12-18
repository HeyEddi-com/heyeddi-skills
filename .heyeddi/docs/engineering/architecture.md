# Architecture

How this hub is built. Read it before changing structure, packaging or the shared scripts.

## One tree, many outputs

`skills/<name>/` is the only place a skill lives. Everything else is generated from it or points at it.

| Part | Path | What it does |
|------|------|--------------|
| A skill | `skills/<name>/` | `SKILL.md` (instructions), `manifest.json` (tools and the `settings` keys it reads), `scripts/` (stdlib Python the tools run), `reference/`, `context/`. New ones start from `templates/skill/` via `scripts/new-skill.sh`. |
| A package | `packs/<pack>.json` | Hand-written: `own` (skills whose home it is), `requires`, `recommends`, `stacks`, `version`. 11 packages plus the `heyeddi-skills` umbrella. |
| Generated from packs | `plugins/`, both marketplace files, `skills/heyeddi/reference/packages.json` | Built by `scripts/build-packages.py`; `scripts/sync-plugins.sh --link` links skills into each plugin. Never edit by hand. |
| Version | `skills-registry.json` | Hub version and skill list. `tests/test_version_bump.py` fails when released content changes without a bump; run `scripts/sync-skill-frontmatter.py` after bumping. |
| Release | `.github/workflows/release.yml`, `scripts/release-packages.py` | A merge to `main` publishes the hub; each package is tagged `<pack>-v<version>` with notes and a plugin archive. |

## The router and the project index

`skills/heyeddi` is the always-on router. Its `scripts/` hold the pieces other skills lean on:

- `heyeddi_init.py` fills `.heyeddi/stack.json` from what the repo shows (`_profile.py` reads manifests, scripts and CI files; nothing is guessed), then writes the docs map.
- `.heyeddi/stack.json` is the project index: `commands`, `testing` (command per layer, layers per environment), `environments`, `deploy`, and `map` (files worth opening). `_skill_settings.py` validates it; `_index.py` reports gaps and dead `map` paths.
- `docs_sync.py` writes `.heyeddi/docs/README.md` and `docs-map.json` from `reference/docs-map.json` plus each GTM skill's `artifacts.json`. It never creates a doc: owners write them from real content, and `check` flags generic or empty ones.
- `context_index.py` indexes `.heyeddi/docs/engineering/decisions.md` (decisions, gotchas, how-it-works) so a session can search it.

## Hooks (installed into `~/.claude/hooks/` by `worktree_guard.py --install`)

| Hook | Script | Effect |
|------|--------|--------|
| SessionStart | `heyeddi_session_start.py`, `context_index.py --hook` | Puts setup state, chat mode, the stack.json index and recent decision titles into the session. |
| PreToolUse | `worktree_guard.py` | Blocks edits and git writes in a worktree this session does not own. |
| Stop | `finish_guard.py` | Refuses to end a turn with unfinished state. |

## Shared copies

`_skill_settings.py` exists once per skill and must match `templates/skill/scripts/_skill_settings.py` byte for byte (`tests/test_packages.py`). Change the template, then copy it into every `skills/*/scripts/`.

## Tests and evals

`tests/` is pytest over the scripts (no network, no model calls). `scripts/test-skills.py` smoke-tests every manifest tool against `fixtures/`. `evals/` runs real agents against cases and costs model calls; `scripts/release-gate.sh` runs pytest, skill-security, smoke and the evals before a release.
