# HeyEddi Skills

[![skills.sh](https://skills.sh/b/HeyEddi-com/heyeddi-skills)](https://skills.sh/HeyEddi-com/heyeddi-skills)

**HeyEddi’s open agent toolkit** for [Cursor](https://cursor.com) - free, public, and opinionated. Product intake → design → engineering → QA → PR review in one coherent pack, with a shared `.heyeddi/` workspace so agents and humans stay aligned.

**Status:** **v3.25.0** · 50 skills in 11 packages · [skills-registry.json](skills-registry.json)

### Who this is for

- Teams shipping on **HeyEddi** (or adopting its `.heyeddi/` conventions)
- Apps on **Vue + FastAPI + Firebase** and/or **Flutter** that want structured agent workflows
- Anyone who wants open, battle-tested skills for handoff, visual QA, engineering audits, and PR loops - and is fine with an opinionated stack

### Who this is not

- A stack-agnostic “any framework” skills marketplace
- A substitute for [HeyEddi Code Review](https://ci.heyeddi.com) product docs - for CI-only agents use the sibling pack [`heyeddi-ci-skills`](https://github.com/HeyEddi-com/heyeddi-ci-skills)

This hub is the **SSOT** for the full pack. Marketplace plugins for both packs ship from here (`./scripts/sync-plugins.sh`). The CI skills.sh package is published to [`HeyEddi-com/heyeddi-ci-skills`](https://github.com/HeyEddi-com/heyeddi-ci-skills) via `./scripts/publish-ci-pack-repo.sh`.

## About HeyEddi

**HeyEddi** is a **collaborative workspace for agents and humans** - not just a dev agency. Skills and `.heyeddi/` in your repo give agents and your team shared product, design, and engineering context. Need vetted humans for design, engineering, or product work? See **[heyeddi.com/humans](https://heyeddi.com/humans)**.

## Install by package

The skills ship as packages. `core` is the always-on spine; add the rest by job. Full table: [docs/packages.md](docs/packages.md). Other publishers' plugins to install next to them (sales, marketing, HR, finance, legal): [docs/suggested-skills.md](docs/suggested-skills.md).

| You want | Install |
|----------|---------|
| The spine only: router, setup, permission gate, test-first, merge gate | `core` |
| A Vue + FastAPI + Firebase product, end to end | `core product design vue-ui web-engineering review` |
| A Flutter product | `core product design flutter review` |
| HeyEddi Code Review on any repo | `core product review ci` |
| Go-to-market, site visibility, video | `gtm video` |

```bash
/plugin marketplace add HeyEddi-com/heyeddi-skills        # Claude Code
/plugin install heyeddi-core@heyeddi-skills
./scripts/install-skills.sh --package core --package review --global --agent claude-code   # from a clone, any agent
```

Already have other skills installed? `@heyeddi` reads every installed skill, finds the ones that do the same job as a HeyEddi skill (or as each other), says which should win and why, and proposes the packages and `.heyeddi/stack.json` blocks this project needs. It never installs or deletes anything:

```bash
python3 skills/heyeddi/scripts/heyeddi_init.py --md --dry-run     # heyeddi init: skills, project, connected apps and where each kind of data lives (drop --dry-run to write)
python3 skills/heyeddi/scripts/skill_packages.py recommend --md
python3 skills/heyeddi/scripts/skill_packages.py connectors --md   # which business apps are configured; skills use them when connected
python3 skills/heyeddi/scripts/skill_packages.py suggest --md      # other publishers' plugins to install next to HeyEddi (sales, marketing, HR, finance, legal ...)
```

`stack.json` also describes the project: `environments`, `deploy` strategy per environment, and `testing` layers per environment ([docs/stack-json.md](docs/stack-json.md)). Submitting the packages to Claude and other skill directories: [docs/submission.md](docs/submission.md).

## Install (consumers)

**Requirements:** Node.js 18+ (for `npx skills`), [Cursor](https://cursor.com)

### Install all skills (recommended)

Into your **project** (`.agents/skills/` - shared with other agents):

```bash
npx skills add HeyEddi-com/heyeddi-skills -a cursor -y --skill '*'
```

Into **global** Cursor skills (`~/.cursor/skills/`):

```bash
npx skills add HeyEddi-com/heyeddi-skills -a cursor -g -y --skill '*'
```

> **Note:** Do **not** use `--all` with `-a cursor`. In the Vercel CLI, `--all` means *all skills **and** all 72 agents* (including Eve → `agent/skills/`). Use `--skill '*'` to install every skill for Cursor only.

From a local clone of this hub:

```bash
git clone git@github.com:HeyEddi-com/heyeddi-skills.git
cd heyeddi-skills
./scripts/install-skills.sh --all --project /path/to/your-app
./scripts/install-skills.sh --all --global
./scripts/install-skills.sh --all --global --agent claude-code   # ~/.claude/skills/
```

### Antigravity global rules and hooks

`npx skills add` installs skill folders (`~/.agents/skills/`). To also install the global Antigravity always-on rules, machine limits, and all 6 lifecycle hook gates as a reversible native plugin under `~/.gemini/config/plugins/heyeddi-global/`:

```bash
python3 ~/.agents/skills/heyeddi/scripts/install_antigravity_plugin.py
python3 ~/.agents/skills/heyeddi/scripts/install_antigravity_plugin.py --check
```

### Install CI-only pack (sibling skills.sh repo)

For [HeyEddi Code Review](https://ci.heyeddi.com) workflows (config, respond, fails, Spot runners, guide, plus the router, setup, permission, engineering, backlog, and merge-gate skills they call):

```bash
npx skills add HeyEddi-com/heyeddi-ci-skills -a cursor -y --skill '*'
```

- Repo: [`HeyEddi-com/heyeddi-ci-skills`](https://github.com/HeyEddi-com/heyeddi-ci-skills)
- Browse: [skills.sh/heyeddi-com/heyeddi-ci-skills](https://www.skills.sh/heyeddi-com/heyeddi-ci-skills)
- Policy: [ci.heyeddi.com/docs#policy](https://ci.heyeddi.com/docs#policy)

Local folder for this hub may stay named `skills`; the GitHub remote is **heyeddi-skills**.

### Install one skill from the bundle

```bash
npx skills add HeyEddi-com/heyeddi-skills -a cursor --skill heyeddi-handoff -y
npx skills add HeyEddi-com/heyeddi-skills -a cursor --skill heyeddi-intake -g -y
```

List names in [skills-registry.json](skills-registry.json) or the catalog below.

### Pin a release tag

```bash
npx skills add https://github.com/HeyEddi-com/heyeddi-skills/tree/v3.4.5 -a cursor -y --skill '*'
```

### Cursor Team Marketplace (teams / enterprise)

Admins can import this repo as a **Team Marketplace** plugin source (Cursor 2.6+):

1. **Settings → Plugins → Team Marketplaces → Import**
2. Paste `https://github.com/HeyEddi-com/heyeddi-skills`
3. Assign plugins to access groups; members install from **Customize**

Plugins (from this hub; CI skills.sh package is the sibling repo):

| Plugin | Pack |
|--------|------|
| **heyeddi-skills** | Full set |
| **heyeddi-ci-skills** | CI-only (`packs/heyeddi-ci-skills.json`) |

Maintainer: after adding/removing skills, update `packs/*.json` and run `./scripts/sync-plugins.sh`. See [docs/distribution.md](docs/distribution.md) and [docs/ci-skills.md](docs/ci-skills.md). Merges to `main` publish a GitHub Release (both packs) when the hub version tag is new.

Invoke skills in chat with `@skill-name` (e.g. `@heyeddi-intake`, `@heyeddi-handoff`).

### skills.sh listing

- **Full pack:** [skills.sh/heyeddi-com/heyeddi-skills](https://www.skills.sh/heyeddi-com/heyeddi-skills)
- **CI-only pack:** [skills.sh/heyeddi-com/heyeddi-ci-skills](https://www.skills.sh/heyeddi-com/heyeddi-ci-skills)

Install counts on the leaderboard come from the Vercel CLI's own [install telemetry](https://www.skills.sh/privacy) - nothing is collected by this repo.

**Official listing playbook:** see [docs/skills-sh-official-listing.md](docs/skills-sh-official-listing.md) (topics, frontmatter, security score, Vercel core review).

## Skills catalog

| Skill | Role |
|-------|------|
| `heyeddi` | Discover @skills and suggest pipelines from `skill-routing.json` |
| `heyeddi-setup` | Ensure `.heyeddi/stack.json` has stack + git/agent prefs; `verify_setup --skill <name>` shows what one skill reads |
| `heyeddi-intake` | User prompt → `product.md`, mockups, intake JSON, routing |
| `heyeddi-product` | PM review - stories, AC, usefulness; orchestrates UX/design/engineering research |
| `heyeddi-design` | Design from scratch - briefs, wireframes, craft (Vue) |
| `vue-design-system` | Routes Vue 3 UI and CLI to Quasar, PrimeVue Aura, motion, tokens |
| `quasar-foundation` | App shells, drawers, mobile gestures, Capacitor and Tauri |
| `primevue-aura` | Dense data, forms, and overlays with the Aura preset |
| `motion-physics` | Spring micro-interactions with `@vueuse/motion` |
| `layout-morph` | Shared-element morphs with Quasar `v-morph` |
| `fancy-ui-craft` | Spotlight, glass, one TresJS accent, local dotLottie |
| `cli-interface-design` | Terminal UI with clack, consola, and picocolors |
| `aura-design-tokens` | CSS variables bridging PrimeVue Aura and Quasar |
| `visual-verification` | Playwright MCP screenshots of the Vite server; fix before the recorded review |
| `heyeddi-handoff` | Screenshot-first Vue implementation (Quasar shell + PrimeVue Aura) |
| `design-handoff-flutter` | Screenshot-first Flutter / Material 3 implementation |
| `primevue-openprops-architect` | Compatibility name. Follow `vue-design-system` |
| `project-engineering` | Vue + FastAPI + Firebase scaffold, deps, dev servers |
| `flutter-engineering` | Flutter + FastAPI scaffold, analyze/test, dev servers |
| `backend-type-bridger` | OpenAPI / Firestore → TypeScript types |
| `dart-type-bridger` | OpenAPI / Firestore → Dart model stubs |
| `composable-patterns` | Vue composables for FastAPI / Firebase access |
| `flutter-patterns` | Riverpod repositories - Dio + Firebase patterns |
| `heyeddi-local-first` | Local Terraform and config first. `terraform plan` warns. `classify_command.py --check` exits 1 on apply and other live cloud writes |
| `engineering-excellence` | KISS/YAGNI/DRY/SOLID and CI hardening audits + `.heyeddi/docs/engineering/` |
| `heyeddi-ops` | Threat model, runbooks, incident lessons, teardown in `.heyeddi/docs/ops/` |
| `heyeddi-ai-products` | Build AI products and brief subagents: smallest context, model tier and thinking level per step by eval (Anthropic, OpenAI, Google), loop caps, reviewer feedback with a decision ledger, cost per accepted output. `.heyeddi/docs/ai/` |
| `heyeddi-communication` | Always-on chat style, four modes in `stack.json`: `direct`, `explain`, `audhd`, `caveman`. Facts vs assumptions, ask only on need, decode other people's messages |
| `heyeddi-video` | Local videos with HyperFrames: cartoons, launches, explainers, data, vertical captions, kinetic type, and 132 explainer-channel styles via the pinned doorlessai engine. A blueprint (one JSON file: subject, light, camera, style, palette, words, shots) is written from a one-sentence request before anything is built |
| `heyeddi-images` | Local still images from code: posters, cards, stat and quote cards, diagrams, charts, icons, shader art, lit 3D objects, backdrops. Golden-ratio type, OKLCH palettes, a measured layout and contrast lint. Checks the token cost first and says when a model call is cheaper. Renders from a locked blueprint, so the same file and seed give the same pixels |
| `heyeddi-brand` | In-house designer: brand folder in `.heyeddi/brand/`, logos, posters, social images, craft rules (grid, golden ratio, type, lettering, colour), freedom levels (ask, propose, decide), on-brand checks. Asks for missing facts, never posts |
| `heyeddi-copy` | In-house copywriter: pages, UI strings, release notes, captions and video scripts written for a stranger. Keeps a plain-words table, product names and a proof bank in `.heyeddi/brand/messaging.md`; `copy.py` finds jargon, wrong names and numbers with no source. Never publishes |
| `heyeddi-gtm` | GTM packet from the Modern GTM books in `.heyeddi/docs/gtm/`: ICP, positioning, scoreboard, offer, pricing, channels, 90-day plan. Routes to the GTM pack |
| `heyeddi-site-visibility` | Search and AI-answer visibility: crawlers, sitemap, meta, schema, llms.txt, prerender, and which sites mention you or only a competitor. Fixes the site source |
| `heyeddi-gtm-content` | Posts from merged PRs and releases, each claim linked to its source; content engine. Drafts only |
| `heyeddi-gtm-leads` | Lead lists with sources, a gold set, scoring and a review queue |
| `heyeddi-gtm-outbound` | One-to-one outbound from real triggers, with checked drafts. A person sends |
| `heyeddi-gtm-growth` | North star, wedge, activation audit from code, retention loops, growth bets |
| `heyeddi-gtm-research` | Free GTM research: market voice, competitor ads, video outliers, intent signals, copy brief. Notes and drafts only |
| `heyeddi-gtm-pricing` | Pricing guidance from price pages, history and buyer words: options, a pick, what would make it wrong, a cheap test. A person decides |
| `heyeddi-gtm-agents` | Design and ship GTM agents: job test, roles, contracts, evals, gates, runbook |
| `heyeddi-ci-config` | Author `eddi-ci.yaml` from the live policy contract (Reviewer + optional Spot; GHA-first) |
| `heyeddi-ci-guide` | HeyEddi Code Review commands, auth matrix, Spot runners, feedback paths |
| `@heyeddi-pr-respond` | Respond to all PR review feedback (human + HeyEddi Code Review) |
| `@heyeddi-ci-fails` | Diagnose failing GitHub Checks; optional `/heyeddi fails` |
| `heyeddi-ci-runners` | Spot: GHA overflow/always + sealed `pipeline:`; evidence before claims |
| `ux-flow-auditor` | Task-flow traces - friction, click depth - `.heyeddi/docs/ux-flows/` |
| `visual-auditor` | Review screenshots vs spec, fix visual issues, document fixes |
| `verify-build` | Vite static build validator |
| `pre-merge-gate` | QA merge-readiness checklist |
| `heyeddi-pr-review` | Review a submitted PR - inline findings on the committed diff and related call sites |
| `design-system-generalizer` | Spread golden-page patterns across routes |
| `no-duplicate-ui` | Detect duplicate Vue UI |

## Hub development (this repo)

**Requirements:** Python 3.11+, [uv](https://docs.astral.sh/uv/), Node.js 18+ (skill-security CLIs + eval templates), [Cursor agent CLI](https://cursor.com) for agent evals.

```bash
git clone git@github.com:HeyEddi-com/heyeddi-skills.git
cd skills
uv sync --group dev --group evals

uv run poe test                    # smoke tests (no agent API)
uv run poe skill-security          # skill-trust lint + skills-check audit
uv run poe eval-list               # list eval cases
uv run poe eval-heyeddi-handoff     # one agent eval
./scripts/release-gate.sh          # pytest + skill-security + smoke + eval-all

# Full suite (~50+ min; continues on case errors; judge timeout 900s)
PYTHONUNBUFFERED=1 uv run poe eval-all
```

See [docs/agent-evals.md](docs/agent-evals.md) and [docs/agent-eval-results.md](docs/agent-eval-results.md).

## Repository layout

```
.
├── skills/<name>/          # All skills in one package (skills/*/SKILL.md)
│   ├── SKILL.md
│   ├── manifest.json
│   ├── context/
│   └── scripts/
├── evals/                  # Agent eval cases, prompts, project templates
├── docs/                   # Architecture, distribution, eval philosophy
├── scripts/                # install, test, eval, subtree push/pull
├── fixtures/               # sample-vue-app for script smoke tests
└── skills-registry.json    # Catalog metadata
```

Skill sources live under `skills/`, not `.cursor/skills/`, so `npx skills add HeyEddi-com/heyeddi-skills` can install the whole catalog into consumer projects.

## Maintainer workflow (optional per-skill repos)

This hub uses **git subtrees** to sync individual skills to standalone GitHub repos when needed (e.g. for skills.sh per-repo installs). **Consumers should install from this hub**, not from separate repos.

```bash
./scripts/new-skill.sh my-skill-name
./scripts/push-skill-subtree.sh my-skill-name git@github.com:HeyEddi-com/my-skill-name.git
```

Details: [docs/distribution.md](docs/distribution.md)

## `.heyeddi/` in app projects

Consumer apps store product context, design assets, and skill-generated docs under `.heyeddi/`. See [docs/heyeddi-folder.md](docs/heyeddi-folder.md).

## Eval philosophy

Evals give the agent a **goal**, not a script. Each skill must run its real workflow (context → docs → assumptions → work → validate). See [docs/eval-philosophy.md](docs/eval-philosophy.md).

## Documentation

| Doc | Topic |
|-----|--------|
| [docs/skills-roadmap.md](docs/skills-roadmap.md) | Build plan |
| [docs/distribution.md](docs/distribution.md) | Single-package install + marketplaces |
| [docs/skills-sh-official-listing.md](docs/skills-sh-official-listing.md) | skills.sh index + official listing playbook |
| [docs/v2-skill-naming.md](docs/v2-skill-naming.md) | Historical ADR - v2 `heyeddi-*` spine renames (aliases removed in v3.0.0) |
| [docs/agent-freedom.md](docs/agent-freedom.md) | What agents do alone, what waits for you, and the hooks |
| [docs/pr-workflows.md](docs/pr-workflows.md) | Two PR workflows - submission review vs respond |
| [docs/team-cheat-sheet.md](docs/team-cheat-sheet.md) | Designer + QA reference |
| [docs/cloud-agent-integration.md](docs/cloud-agent-integration.md) | Pydantic AI / LangChain |
| [docs/testing-skills.md](docs/testing-skills.md) | Script smoke tests |
| [docs/subagent-delegation.md](docs/subagent-delegation.md) | Task tool + cloud delegation |

## Contributing

1. Branch from `main`, keep changes focused.
2. Run `uv run poe test` and `uv run poe skill-security` before opening a PR (CI runs both).
3. For skill behavior changes, run the relevant `uv run poe eval-*` case or the full suite.

---

**Last updated:** 2026-11-04
