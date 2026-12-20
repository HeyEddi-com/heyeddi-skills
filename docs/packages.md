# Packages

**Date:** 2026-12-12 · **Hub:** v3.25.0

The hub ships 50 skills as 11 packages and one umbrella. Install the jobs you need. `core` is the always-on spine and the only package everything else assumes.

| Id | Package (plugin name) | Role | Requires | Skills it owns |
|----|-----------------------|------|----------|----------------|
| `core` | `heyeddi-core` | always-on | none | `heyeddi`, `heyeddi-orchestrator`, `heyeddi-setup`, `heyeddi-communication`, `heyeddi-local-first`, `engineering-excellence`, `pre-merge-gate` |
| `product` | `heyeddi-discover` | workflow | core | `heyeddi-intake`, `heyeddi-product`, `ux-flow-auditor` |
| `design` | `heyeddi-designer` | workflow | core | `taste-penpot`, `heyeddi-design`, `heyeddi-handoff`, `design-system-generalizer`, `visual-auditor`, `visual-verification`, `no-duplicate-ui` |
| `vue-ui` | `heyeddi-vue` | stack (vue) | core, design | `vue-design-system`, `quasar-foundation`, `primevue-aura`, `aura-design-tokens`, `motion-physics`, `layout-morph`, `fancy-ui-craft`, `cli-interface-design`, `primevue-openprops-architect` |
| `web-engineering` | `heyeddi-fullstack` | stack (vue, fastapi, firebase) | core | `project-engineering`, `backend-type-bridger`, `composable-patterns`, `verify-build` |
| `flutter` | `heyeddi-flutter` | stack (flutter) | core, design | `flutter-engineering`, `flutter-patterns`, `dart-type-bridger`, `design-handoff-flutter` |
| `review` | `heyeddi-reviewer` | workflow | core | `heyeddi-pr-review`, `heyeddi-pr-respond` |
| `ci` | `heyeddi-ci-skills` | domain | core, product, review | `heyeddi-ci-config`, `heyeddi-ci-guide`, `heyeddi-ci-fails`, `heyeddi-ci-runners` |
| `ops` | `heyeddi-operate` | domain | core | `heyeddi-ops`, `heyeddi-ai-products` |
| `gtm` | `heyeddi-growth` | domain | none | `heyeddi-gtm`, `heyeddi-site-visibility`, `heyeddi-gtm-content`, `-leads`, `-outbound`, `-growth`, `-agents` |
| `video` | `heyeddi-studio` | domain | none | `heyeddi-video`, `heyeddi-images` |
| `all` | `heyeddi-skills` | umbrella | every package | nothing of its own |

Every skill has exactly one home. `requires` is hard: the package does not work without it. `recommends` is soft. Skills still mention each other (`@taste-penpot` appears in most of them); the router tells you when a mentioned skill is not installed instead of failing.

## Presets

| Preset | Packages | For |
|--------|----------|-----|
| `web-app` | core, product, design, vue-ui, web-engineering, review | Vue + FastAPI + Firebase product |
| `flutter-app` | core, product, design, flutter, review | Flutter + FastAPI + Firebase product |
| `ci-only` | core, product, review, ci | HeyEddi Code Review on any repo |
| `design-studio` | core, design, vue-ui | Identity, Vue UI, visual QA |
| `marketing` | gtm, video | Go-to-market, site visibility, video |
| `everything` | all | The whole hub |

## Install

Claude Code, one package:

```bash
/plugin marketplace add HeyEddi-com/heyeddi-skills
/plugin install heyeddi-core@heyeddi-skills
```

Any agent, through the Vercel `skills` CLI. The exact command for each package (with its required skills) is in [`skills/heyeddi/reference/packages.json`](../skills/heyeddi/reference/packages.json), and `skill_packages.py recommend` prints the one your project needs:

```bash
npx skills add HeyEddi-com/heyeddi-skills -a claude-code -y --skill heyeddi --skill heyeddi-setup ...
```

From a clone: `./scripts/install-skills.sh --package core --global --agent claude-code`.

## The orchestrator: what is installed, what overlaps, what to add

`@heyeddi` reads every installed skill (project, user and plugin folders, any author) and answers three questions. Nothing is installed or deleted.

```bash
python3 skills/heyeddi/scripts/skill_packages.py scan       # every skill, its origin and package, package status
python3 skills/heyeddi/scripts/skill_packages.py overlaps   # skills that do the same job, a winner, the rule
python3 skills/heyeddi/scripts/skill_packages.py connectors # business apps (CRM, mail, analytics ...) configured here; skills use them when connected
python3 skills/heyeddi/scripts/skill_packages.py suggest    # other publishers' plugins worth installing next to a package, and which are installed
python3 skills/heyeddi/scripts/skill_packages.py recommend  # packages to add, overlaps to settle, stack.json blocks
python3 skills/heyeddi/scripts/skill_packages.py check      # cross-field problems in stack.json
python3 skills/heyeddi/scripts/skill_packages.py brief      # the short summary read at session start
python3 skills/heyeddi/scripts/skill_packages.py apply --write   # save the proposed blocks (only keys not set yet)
```

Add `--md` for a short report, `--scope project` to ignore the home folder.

### How an overlap is decided

[`capabilities.json`](../skills/heyeddi/reference/capabilities.json) lists 33 jobs (code review, worktrees, deploy, SEO, ...). A skill gets a job from its name, or, for a skill the table does not know, from phrases in its name and description (three points needed, so one stray word never counts). Two or more skills on one job is an overlap. The winner comes from, in order:

1. `skills.prefer.<capability>` in `stack.json`.
2. The job is always-on (router, permissions, merge gate, testing policy, worktrees, autonomy): HeyEddi wins.
3. `skills.overlap_policy`: `heyeddi` (default), `third_party`, or `explicit` (nothing decided without `prefer`).

A **behavior conflict** is an overlap where the other skill changes how the agent behaves, not only what it knows: a brainstorming skill that stops the turn for approval while HeyEddi runs the request to completion, or a worktree skill that picks its own folder. The report names the reason. The losing skill stays installed for explicit use.

Hidden by default: overlaps among other people's skills with no HeyEddi skill in them. Duplicate installs (the same skill from two folders or two plugins) are listed with the path to keep.

## Releases

Each package is released on its own, not only as part of the hub. A package's tag is `<pack>-v<version>`, for example `heyeddi-core-v1.0.1`, and its release holds the install lines, what it requires, the pack JSON and a `.tar.gz` of the plugin folder. It is released again only when its version in `packs/<pack>.json` goes up (`tests/test_version_bump.py` makes that happen when its skills change). See [distribution.md](distribution.md).
