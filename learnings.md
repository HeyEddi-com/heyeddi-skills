# Learnings

Project-specific rules and preferences, appended over time.

## 2026-07-02: Skills collection uses git subtrees

**Context:** This repository aggregates independently distributable Cursor skills.

**Decision:** Use **git subtrees** (not submodules) to vendor each skill from its own repository into `skills/<skill-name>/`.

**Install:** Consumers use `npx skills add heyeddi/<name>` or `./scripts/install-skills.sh`: skills land in `.agents/skills/` or `~/.cursor/skills/`, not in this hub's `.cursor/` folder.

**Rationale:**
- Single clone includes all skills: no `submodule update` step.
- Edits happen in the hub without detached-HEAD submodule confusion.
- `git subtree push` publishes changes back to the skill's standalone repo.

**Process:**
- Scaffold: `./scripts/new-skill.sh <name>`
- Link remote: `./scripts/add-skill-subtree.sh <name> <url>`
- Sync: `pull-skill-subtree.sh` / `push-skill-subtree.sh`
- Register remotes in `skills-registry.json`

**Notes:** Individual skill repos remain the distribution unit for consumers who want only one skill.

## 2026-07-02: Dual-runtime skills (Cursor + Cloud Run)

**Context:** HeyEddi runs a custom agent on Cloud Run (Pydantic AI + LangChain). Skills must work locally in Cursor and in the cloud agent.

**Decision:** Every skill ships the **triad**: `SKILL.md`, `manifest.json` (flat tool schemas), `context/` + `scripts/`. Python scripts preferred for Cloud Run parity; Node via subprocess when needed.

**Process:** See `docs/skills-roadmap.md` for phased build plan and `docs/cloud-agent-integration.md` for Pydantic AI / LangChain registration.

**Notes:** `heyeddi-handoff` v1 uses screenshots only; Penpot export → API → MCP in later phases. **`heyeddi-design` v2 replaces impeccable**: discovery, web research, explore, wireframes, DESIGN.md, craft (Phase 5, 2026-07-02).

## 2026-07-02: All 11 skills scaffolded

**Context:** Bootstrap of full skill library per `docs/skills-roadmap.md`.

**Skills:** `project-engineering`, `primevue-openprops-architect`, `verify-build`, ...

**Process:** `./scripts/new-skill.sh` for one-offs; `python3 scripts/bootstrap-all-skills.py` to regenerate all. Eval Vue templates: `python3 scripts/apply-eval-vue-scaffold.py --all-vue`.

**Notes:** Scripts degrade gracefully without Playwright/gh/npm. Tune per app repo; push standalone repos via subtree when ready.

## 2026-07-02: Skill testing in hub

**Context:** Skills live in `skills/` as installable packages; need tests without a full Vue app.

**Decision:** `fixtures/sample-vue-app/` + `scripts/test-skills.py` (structure, smoke, cloud invoker). 54 checks across 11 skills.

**Process:** `./scripts/test-skills.py` before publish; extend fixture when skills need new file types; manual tests in real apps for Playwright/gh/npm.

## 2026-07-02: Agent-based skill evals

**Context:** Smoke tests do not verify SKILL.md instructions or agent behavior.

**Decision:** `scripts/run-evals.py` + `evals/cases/*.yaml`: copy fresh project template, install skills, run local Cursor Agent CLI (`agent` binary) with specific prompt, assert on files.

**Backends:** `local` (default: `agent` CLI on your PC), `cursor` (optional cursor-sdk + CURSOR_API_KEY for CI), `pydantic` (EVAL_MODEL + provider key, mirrors Cloud Run tools).

**Process:** `./scripts/verify-agent-cli.sh` → `./scripts/setup-evals.sh` → `uv run python scripts/run-evals.py <case-id>`. See `docs/agent-evals.md`.

## 2026-07-02: Eval Python deps via uv

**Context:** Quality gates need Playwright, Pillow, PyYAML.

**Decision:** Root `pyproject.toml` `[dependency-groups]`: `evals`, `evals-quality`, `evals-pydantic`, `evals-cursor`, `hub-tools`. Setup: `./scripts/setup-evals.sh`.

**Process:** `uv sync --group evals --group evals-quality` → `uv run playwright install chromium` → `uv run python scripts/run-evals.py`.

## 2026-07-02: project-engineering multi-stack

**Context:** HeyEddi uses Vue + FastAPI or Vue + Firebase; thin eval repos had no backend tooling.

**Decision:** `project-engineering` detects stack via `.heyeddi/stack.json`, `openapi.json`, `firestore.rules`, `PRODUCT.md`. Tools: `scaffold_stack` (auto/vue/fastapi/firebase/full), `ensure_python`, `run_backend_tests`, multi-server `dev_server_info`.

**Process:** `audit_scaffold` → `scaffold_stack --stack auto` → `ensure_npm` / `ensure_python` → implement → test.

## 2026-07-02: heyeddi-design v2 replaces impeccable

**Context:** Designer wants vague briefs ("enterprise view") without design jargon; full human design flow automated.

**Decision:** Expand `heyeddi-design` to v2 with pipeline: **discover → research → explore → shape (brief) → craft → polish**. Removed `disable-model-invocation` so Agent Decides on plain-language design intent.

**Sub-commands:** `init`, `discover`, `research`, `explore`, `shape`, `document`, `craft`, `polish`.

**Artifacts:** `designs/<feature>/research.md`, `wireframes/`, `brief.md`; project `PRODUCT.md` + `DESIGN.md`.

**Process:** Uninstall impeccable; use plain language or `@heyeddi-design shape`. Mockups → `@heyeddi-handoff` only.

**Notes:** Web search mandatory in shape unless user opts out. Concept images when harness supports generation.

## 2026-07-03: `.heyeddi/` workspace folder

**Context:** User liked `.heyeddi/stack.json`; wanted README + central place for all skill-generated docs.

**Decision:** Every HeyEddi app uses `.heyeddi/` for README (agents + humans workspace + free skills + heyeddi.com/humans), `stack.json`, `product.md`, `design.md`, `designs/`, `docs/`, `audits/`. `scaffold_heyeddi.py` runs with `scaffold_stack`. Skills resolve `.heyeddi/` first, legacy root `PRODUCT.md` / `DESIGN.md` / `designs/` as fallback.

**Process:** See `docs/heyeddi-folder.md`. Eval templates and fixtures migrated to `.heyeddi/designs/`.

## 2026-07-03: DESIGN.md Decision log (single file)

**Context:** Design skills should "talk design" like the [DESIGN.md ecosystem](https://getdesign.md/what-is-design-md): not a separate `getdesign.md` file.

**Decision:** One `.heyeddi/design.md` matching [awesome-design-md](https://github.com/VoltAgent/awesome-design-md) density: gold example: [Superhuman DESIGN.md](https://github.com/VoltAgent/awesome-design-md/blob/main/design-md/superhuman/DESIGN.md). YAML frontmatter + token refs in prose + component variants. HeyEddi adds **Decision log** at the end. Scaffold: `scaffold/heyeddi/design.md`.

**Process:** Normative values in frontmatter/sections; episodic handoff/polish rationale in Decision log only.

## 2026-07-03: Design foundations (always on)

**Context:** User wants baseline defaults in every design: responsive, system light/dark, en+es i18n with browser detection, accessibility, dyslexia-friendly reading mode.

**Decision:** `heyeddi-design/reference/foundations.md` + **Foundations (always on)** section in scaffold `design.md` and locale table in `product.md`. Waivers only via explicit `product.md` table.

**Defaults:** mobile-first 375/768/1024/1440; `prefers-color-scheme`; vue-i18n en+es; WCAG 2.2 AA; `data-reading-mode="dyslexia"` toggle with Atkinson Hyperlegible/OpenDyslexic.

## 2026-07-03: Handoff mockups are layout-only

**Context:** `heyeddi-handoff-only` eval failed partly because the judge compared button/toggle **color** to mockup PNGs. Captures also showed weak shell (flat sidebar, unstyled cards).

**Decision:** Mockup PNGs define **layout regions** (shell topology, cards, field order, CTA placement, responsive structure). **Colors** come from `.heyeddi/design.md` + OpenProps tokens: never sampled from PNG pixels.

**Process:**
- `heyeddi-handoff/reference/mockup-contract.md`: normative handoff contract
- App shell (`AppShell`, sidebar, top bar) required before route content when mockup shows in-app UI
- PrimeVue + `Card`/`InputText`/`Button`: not bare unstyled forms
- Eval judges compare **hierarchy/structure**, not mockup hue
- `handoff.json` includes `"mockup_contract": "layout_only"`

**Notes:** `generate-handoff-mockups.py` palette is illustrative for eval fixtures only.

## 2026-07-03: heyeddi-handoff is designer + frontend developer

**Context:** Handoff agent must resolve layout and component architecture, not only map pixels to PrimeVue.

**Decision:** `@heyeddi-handoff` explicitly owns **component strategy** per mockup region: reuse catalog | PrimeVue as-is | thin wrapper | custom `.vue`. Document in Decision log under **Component strategy**. Custom when PrimeVue can't match layout; reuse when catalog fits.

**Process:** `mockup-contract.md` decision table; `SKILL.md` step 6; judge checks strategy is logged.

## 2026-07-03: Mockup brief before implementation

**Context:** Eval run `heyeddi-handoff-only` produced shell components but ugly layout: agents read PNGs without a designer-eye brief (gray nav pills, poor CTA placement).

**Decision:** Handoff pipeline is **interpret (agent writes brief from PNGs) → sync design.md → implement**:
1. `mockup-brief.md`: **authored by `@heyeddi-handoff`** from `desktop.png` / `mobile.png` (designer-eye + region map). Hub `poe mockups` ships PNGs only: **not** the brief.
2. `describe_handoff.py --sync-design` merges agent brief into `.heyeddi/design.md`
3. `load_handoff.py` sets `interpret_required: true` when brief missing

**Process:** `load_handoff` → interpret PNGs → write `mockup-brief.md` → `describe_handoff --sync-design` → implement. Eval judges brief existence + layout compliance.

## 2026-07-03: Critique before improve (@heyeddi-design)

**Context:** Improving existing UI without diagnosing first repeats mistakes. Impeccable had `critique` → `polish`; heyeddi-design only had `polish`.

**Decision:** Add **`critique`** sub-command and routing: natural language ("what's wrong", "looks bad") hits critique, not discover. **`polish` requires critique first** (`.heyeddi/docs/<feature>-critique.md`). Handoff **`interpret`** = critique of target mockups, then brief, then code.

**Process:** Existing UI: critique → polish. Mockup handoff: interpret (critique mockups) → brief → implement.

## 2026-07-03: Surface completeness (generalized)

**Context:** Login eval shipped minimal fields-only UI; auth-specific `auth-surfaces.md` was too narrow.

**Decision:** `reference/surface-completeness.md`: general audit (hierarchy, states, spacing, affordances, **Deferred wiring**) + archetype table (sign-in, settings, list, dashboard, …). Applies to all routes; auth is one archetype row.

**Process:** shape/craft/critique → surface-completeness.md → full brief → implement UI chrome → deferred wiring table.

## 2026-07-03: Design-handoff designer vs implementer (`handoff-to-code.md`)

**Context:** Eval `08-33-59Z` wrote a decent `mockup-brief.md` but sidebar spacing wrong: no `margin-top: auto` on user chip, cramped cards. Designer prose without measurable **Implementation spec**; same pass rushed into Vue.

**Decision:** Two explicit passes in `@heyeddi-handoff`: (1) designer → brief + **Implementation spec** table (tokens, flex, PrimeVue overrides); (2) implementer → tokens → shell → `verify_handoff --phase shell` → route → `verify_handoff --phase full`. `describe_handoff --check` requires Implementation spec section.

**Process:** `handoff-to-code.md` + `verify_handoff.py`: closes gap between mockup interpretation and CSS.

## 2026-07-03: OpenProps optional

**Context:** OpenProps is HeyEddi scaffold default but not mandatory for every client or brownfield repo.

**Decision:** Detect token source from `package.json`, `tokens.css`, `design.md` before styling. Use OpenProps when already present; custom `:root` semantic vars (`--surface-1`, `--brand`) when not. Never add `open-props` mid-project without user/scaffold intent.

**Process:** `heyeddi-design/reference/token-strategy.md`; updated `heyeddi-handoff`, `primevue-openprops-architect`, `foundations.md`.

## 2026-07-03: Eval hard gates for heyeddi-handoff (tokens + rendered spacing)

**Context:** Eval `08-45-17Z` passed agentic judge with cramped UI. Root cause: circular `tokens.css` aliases (`--size-6: var(--size-6)`) zeroed padding; `verify_handoff` only matched source strings; pixel similarity 0.97 on mostly-white layouts; LLM judge trusted file contents over PNG spacing.

**Decision:** (1) Remove same-name OpenProps aliases from all eval Vue scaffolds + `project-engineering` scaffold. (2) `verify_tokens.py` skill tool. (3) Eval **hard gates** before agentic judge: `verify_tokens`, `verify_handoff`, Playwright computed spacing (sidebar ≥ 220px, card padding/gap ≥ 16px).

**Process:** `evals/lib/hard_gates.py` + `visual_capture.py` spacing checks; `heyeddi-handoff-only.yaml` verify_commands include both scripts.

## 2026-07-03: Wireframe handoff evals + theme coherence

**Context:** User wants to test generalization from ASCII/sketch wireframes on other pages; dark-mode mismatch (dark PrimeVue cards on light shell).

**Decision:** `low-fidelity-mockups.md` + `wireframe.md` inputs; eval cases `heyeddi-handoff-wireframe-dashboard` / `-team` on `vue-handoff-lowfi` template. `theme-coherence.md` + `verify_theme.py`; tokens use `light-dark()` + global `.p-card`/`.p-inputtext` semantic overrides in scaffolds.

**Process:** `uv run poe eval-heyeddi-handoff-wireframe` or per-case poe tasks.

## 2026-07-03: Subagents default in skills

**Context:** Cursor supports Task/subagents natively; custom Cloud Run backend will mirror delegation later.

**Decision:** Multi-phase skills **orchestrate in main chat** and **delegate by default** via Task (`explore`, `shell`, `generalPurpose`, etc.). Hub spec: `docs/subagent-delegation.md`; per-skill `reference/subagents.md`.

**Process:** heyeddi-handoff (two-pass), heyeddi-design (critique/craft/visual), visual-auditor (worker target), project-engineering, pre-merge-gate, heyeddi-pr-respond, primevue-openprops-architect. Cloud: same prompt → `delegate_to_skill` API.

## 2026-07-03: PrimeVue Card slot gates (eval hardening)

**Context:** `heyeddi-handoff-only` eval @ `22-07-26Z` failed with empty Profile/Notifications cards: fields were direct children of `Card`, not `<template #content>`. `verify_handoff` regex passed; judge caught it.

**Decision:** Three-layer fix:
1. **Skill docs**: `reference/primevue-card-slots.md`; ANTI_PATTERNS in heyeddi-handoff + primevue-openprops-architect
2. **Static verify**: `verify_handoff.py` scans all `<Card>` blocks for loose body elements
3. **Playwright content gates**: route-specific DOM checks (settings inputs/toggle, dashboard stats/table); optional `color_schemes: [light, dark]` captures

**Process:** Eval YAML adds `color_schemes`; `SettingsView.spec.ts` asserts form controls after handoff (placeholder-aware).

## 2026-07-03: engineering-excellence + ux-flow-auditor skills

**Context:** User wanted UX task tracing (clicks, ease of use) and engineering excellence (KISS, DRY, SOLID, YAGNI) with all notes under `.heyeddi/`.

**Decision:** Two new skills:
- **`engineering-excellence`**: `init_engineering_docs`, `audit_engineering`, `append_decision` → `.heyeddi/docs/engineering/` + `engineering-audit-<date>.md`
- **`ux-flow-auditor`**: `init_ux_flows`, `trace_flow` → `.heyeddi/docs/ux-flows/` + `ux-flows.md` index

**Process:** Chain after design/handoff; distinct from `@heyeddi-design critique` (static) and `@pre-merge-gate` (CI). Docs: `docs/heyeddi-folder.md` updated.

## 2026-07-03: Integration eval process proof (visual_audit per turn)

**Context:** `full-product-integration` step 5 had no audit screenshots until judge ran; steps 3-4 had no harness captures at all.

**Decision:** Playwright proof after **each UI turn** (3-6). Saves to `.heyeddi/audits/eval-process/<step-name>/` + rolling `manifest.json`. `hard_gates: visual` for heyeddi-design turns; `handoff` for settings only.

**Process:** `visual_audit.routes` supports multi-route turns; `references_by_route` for settings mockups on step 6.

## 2026-07-03: Agent turn scope vs harness (integration step 6 hang)

**Context:** After `npm run build` exit 0, agent turn ran 20+ min (`still running` heartbeat). Build was done; agent kept running Playwright/`@visual-auditor` manually while harness also captures post-turn.

**Decision:** Worker prompts for integration steps 5-6: **no dev server / Playwright in agent turn** (same as `heyeddi-handoff-only`). Harness runs visual QA + hard gates. Step 6 capped at `agent_timeout: 480`. Fixed `local_agent.py` to enforce timeout during stdout read (was only on `proc.wait` after EOF).

## 2026-07-03: Dashboard turn must not bind port 8000

**Context:** Step 4 agent curled `:8000`, tried backend, hung 6+ min; port often owned by stale uvicorn from prior eval.

**Decision:** Step 2/4 prompts: no long-running uvicorn; `useUsers()` renders with demo/empty when API down. **HeyEddi API default port is 8090** (`.heyeddi/stack.json` `api_port`): not 8000. Harness warns on busy 8090/4173; preview picks free port 4173-4182.

## 2026-07-03: API default port 8090 (migration complete)

**Context:** User asked to avoid `:8000` conflicts during integration evals.

**Process:** `dev_server_info.py` default + `stack.json` `api_port`; Vite `/api` proxy → `127.0.0.1:8090`; `warn_busy_eval_ports((8090, 4173))`; scaffolds `stack-fastapi.json` / `stack-full.json`; eval templates `product-app`, `api-vue`; docs/prompts/bootstrap examples updated.

## 2026-07-03: Flutter stack (engineering agent + skills)

**Context:** User wanted Flutter as frontend with FastAPI, Firebase, or both: not phased.

**Decision:** Four new skills:
- **`flutter-engineering`**: scaffold (Riverpod, go_router, Material 3), audit, `ensure_flutter`, `dev_server_info` (web **8085**, API **8090`), `verify_build`
- **`flutter-patterns`**: Dio/Firestore repositories + Riverpod providers
- **`dart-type-bridger`**: OpenAPI → `lib/models/api_models.dart`
- **`design-handoff-flutter`**: Material 3 handoff + `verify_handoff`

**Process:** `.heyeddi/stack.json` `"frontend": "flutter"`; `@visual-auditor` supports `FLUTTER_WEB_URL`; eval cases `flutter-engineering-scaffold`, `flutter-backend-bridger-users`; fixture `sample-flutter-app`. Default Flutter web port **8085** (`web_port` in stack.json).

## 2026-07-03: Dashboard eval gate + modern design reference

**Context:** Integration eval failed dashboard turn: harness required 3 stat cards; agent built correct TaskFlow roster (2 stats + 4 table rows). Generic hard-gate advice blamed tokens/Card slots incorrectly. User noted outputs look like plain PrimeVue admin.

**Decision:**
1. **`visual_capture.py`**: roster dashboards pass on table rows + optional stats; 3-stat rule only for KPI wireframe pattern without table.
2. **`hard_gates.recommendations_for_issues()`**: conditional fixes keyed to failed gate.
3. **`step-4-dashboard.md` / judge**: align with product.md (table primary).
4. **`heyeddi-design/reference/modern-reference.md`**: named product anchors + concrete PrimeVue/CSS techniques; required read for craft/shape on flagship routes.

**Process:** Research step cites Linear/Vercel/Stripe/etc.; craft anti-slop checklist before visual-auditor.

## 2026-07-03: heyeddi-intake skill (intake agent)

**Context:** User wanted an upstream agent that interprets prompts into product docs, professional mockups when none supplied, seeded briefs, and routing for downstream skills.

**Decision:** New `@heyeddi-intake` skill: `load_intake`, `write_product`, `write_translation`, `ingest_mockups`, `generate_mockups`, `seed_brief`, `write_routing`. Outputs under `.heyeddi/docs/intake/` + `designs/`. Differs from hub eval mockups (PNG only): translator **seeds mockup-brief.md** for `@heyeddi-handoff`.

**Eval:** `heyeddi-intake-intake` case + `uv run poe eval-translator`: thin template `evals/projects/translator-thin/`, assertions on product.md, skill-routing.json, settings mockups/brief.

## 2026-07-03: heyeddi-orchestrator (skill discovery + routing)

**Context:** Agent needs to know which HeyEddi skills exist and when to use them; Cursor cannot load all SKILL.md bodies at session start.

**Decision:** New `@heyeddi-orchestrator` skill: `load_catalog` (reads `skills-registry.json` + installed SKILL.md paths), `suggest_skills` (prompt keyword triggers + merge `.heyeddi/docs/intake/skill-routing.json`). Broad SKILL.md description for proactive discovery; agent must still **read** chosen skill's SKILL.md before invoking tools.

**Process:** Session start or ambiguous task → orchestrator → read top 1-3 SKILL.md files → invoke `@skill`. Greenfield without product.md → `@heyeddi-intake` first.

## 2026-07-04: Skills completeness pass (except Penpot)

**Context:** Audit found 8 PARTIAL skills vs roadmap; user requested full implementation.

**Completed:**
- `backend-type-bridger`: `sync_openapi.py` writes `src/types/api.ts` from OpenAPI schemas
- `composable-patterns`: full composable validator (reactivity, auth, loading/error)
- `design-system-generalizer`: golden-route scan + diff violations (tokens, hex, PrimeVue components)
- `pre-merge-gate`: wires `no-duplicate-ui` + optional `visual-auditor` per route
- `heyeddi-intake`: vendored `reference/clarify-before-act.md` + `product-translation.template.json`
- `design-handoff-flutter`: `verify_tokens.py`, `verify_theme.py`, route-generic `verify_handoff.py`
- `docs/skills-roadmap.md`: added 8 missing skills to inventory
- Agent eval cases: `engineering-excellence-audit`, `ux-flow-auditor-init`, `heyeddi-orchestrator-suggest`, `design-handoff-flutter-settings`

**Deferred:** Penpot mode (`heyeddi-handoff/reference/penpot-mode.md` Phase 6 only).

**Verify:** `python3 scripts/test-skills.py`: 210/210 passed.

## 2026-07-04: Eval case cleanup (no legacy)

**Context:** Too many overlapping poe tasks (composite bundles, wireframe cases, deprecated craft login, 2-turn combined handoff).

**Removed cases:** `heyeddi-design-craft-login`, `heyeddi-handoff-settings`, `heyeddi-handoff-wireframe-dashboard`, `heyeddi-handoff-wireframe-team`.

**Removed poe tasks:** `eval-case`, `eval-design`, `eval-heyeddi-design`, `eval-heyeddi-handoff-combined`, `eval-heyeddi-design-craft`, all wireframe tasks.

**Kept:** 15 cases: one `uv run poe eval-*` each + `eval-integration`, `eval-all`, `eval-list`, `eval-dry-run`. See `evals/README.md`.

**Notes:** Auto-load is **catalog + routing**, not literal injection of every skill body. Works with Cursor skill discovery and Cloud Run tool registration.

**Update (same day):** `suggest_skills` is **fully agnostic**: scores every installed skill from SKILL.md description + name tokens + optional `reference/triggers.md`. Removed hardcoded `TRIGGER_PATTERNS` map.

**Update (same day):** **`write_skills_index`** writes `.heyeddi/skills-index.json` + `skills-index.md`. `load_catalog` / `suggest_skills` read the cache by default: rescan with `--refresh` after skill installs. Agent reads one SKILL.md, not all.

## 2026-07-04: Audience-driven design excellence (all layers)

**Context:** User wanted high-quality design tied to product needs and target audiences: beyond `modern-reference.md` technique layer.

**Decision:** Ten-layer stack documented in `docs/design-excellence.md`:

1. `@heyeddi-intake`: extended `product.md` schema: **Personas**, **Per-route intent**, Competitors, Anti-audience, Voice & tone
2. `@heyeddi-orchestrator`: skills index cache
3. `@heyeddi-design discover/shape/research`: audience sections in brief + research
4. `reference/audience-design.md`: persona → aesthetic direction map
5. `reference/audience-fit.md`: post-build rubric (PASS/REVISE)
6. `load_context.py`: `audience_ready` + `audience_blocker` gates
7. `@heyeddi-handoff`: reads product personas before interpret pass
8. `docs/clarify-before-act.md`: hub-wide ask-before-guess convention
9. Integration eval **step 0 intake** + richer `product-app` product.md; steps 3-4 require shape + audience-fit
10. `heyeddi-intake-intake` asserts Personas + Per-route intent sections

**Process:** Read `.heyeddi/product.md` personas → pick direction row → brief with Audience section → craft → audience-fit critique → polish. Decision log cites persona + pattern borrowed.

**Notes:** Top quality still requires running the full pipeline: skipping shape caps at "nice admin UI."

## 2026-07-04: Spec-compliance fixes after agent eval audit

**Context:** 15 agent evals; 4 failed due to skill/eval gaps (not just agent mistakes).

**Fixes:**
- `verify_intake`: baseline `src/App.vue` allowed; block `src/views/**`; `repo-buildable` gate when `node_modules` present
- Backend templates: `[tool.poetry] package-mode = false` for `ensure_python`
- `verify_theme.py`: fail raw Aura when `--brand` defined without `definePreset`
- Eval Vue templates: `definePreset` indigo primary in `main.ts`
- API eval: `useUsers()` composable + `validate_composable --check`
- Flutter handoff judge aligned to Flutter skill (no Vue Decision log)
- `scaffold_fastapi.py`: patch CORS from `stack.json`; merge `fastapi` into `backends`

**Verify:** `python3 scripts/test-skills.py` (210/210) + `pytest tests/test_spec_compliance_fixes.py`

## 2026-07-06: Product-translator mockups: wireframe-first, not cookie-cutter PNGs

**Context:** `@heyeddi-intake` always called `generate_mockups` → identical settings-app-shell PNG with only product name changed. Wrong for varied products/routes.

**Decision:**
- **User images** → `ingest_mockups` (screenshots, sketches, competitor refs)
- **No images (default)** → `generate_wireframe`: layout from `product-translation.json` page purpose (marketing, login, dashboard table, settings, generic)
- **PNG preset** → `generate_mockups --confirm-preset-match` only as last resort when preset matches route
- `generate_mockups` without `--confirm-preset-match` **refuses** with hint

**Docs:** `reference/mockup-strategy.md`, updated `mockup-quality.md`, pipeline, SKILL v1.2.0.

## 2026-07-06: Product-translator: no PNGs in skill package

**Context:** Skill should not ship sample PNGs or Pillow template drawers. Testing PNGs belong in hub eval tooling (`poe mockups`), not distributable skills.

**Decision:**
- Removed `generate_mockups.py` and `_layout_mockups.py` from `skills/heyeddi-intake/`
- Added `prepare_mockup_prompts.py` + `reference/ai-mockup-images.md`: agent generates PNGs with native image tool when needed
- Hub `scripts/generate-handoff-mockups.py` remains eval/fixture-only
- SKILL v1.3.0

**Verify:** `python3 scripts/test-skills.py` heyeddi-intake passes; no `.png` under `skills/`.

## 2026-07-06: HeyEddi-design: project-specific ambition bar

**Context:** Designer on test projects only pushed harder when user explicitly asked for "artistic / top notch" design.

**Decision:** `reference/design-ambition.md`: impressive craft is **default** for flagship routes. Brief requires **Design signature** section; craft ends with ambition checklist; audience-fit adds **Visual distinction** dimension (≥4 when high fidelity). User saying "make it artistic" confirms the bar, does not replace `shape`/signature work.

**Verify:** shape → craft on flagship route; Decision log cites memorable detail per project.

## 2026-07-06: Visual-auditor v2: WCAG contrast + motion-over-text

**Context:** Auditor only captured screenshots: missed green-on-green text and light gray copy over animated gradients.

**Decision:** `audit_contrast.py` + in-page `contrast_probe.js`: WCAG AA ratios, same-hue detection, motion/background-image behind text. Reports under `.heyeddi/audits/visual/`. `pre-merge-gate` runs contrast audit with `--check`. `capture_screenshots --check` chains contrast.

**Verify:** `pytest tests/test_contrast_audit.py`; fixture `contrast-violations.html` must report errors.

## 2026-07-06: Visual-auditor paths under `.heyeddi/audits/visual/`

**Context:** Screenshots wrote to repo-root `.visual-audit/` while contrast reports used `.heyeddi/audits/visual/`.

**Decision:** All `@visual-auditor` artifacts under `.heyeddi/audits/visual/`: screenshots in `screenshots/` subdirectory. Eval harness mirrors to same path. Repo-root `.visual-audit/` is legacy read-only.

## 2026-07-06: Visual-auditor v3: review, fix, document

**Context:** User wanted auditor to review screenshots against product + design spec, fix issues immediately, not only report them.

**Decision:** v3.0.0: `load_visual_context`, `append_fix_log`, `finalize_visual_review`; `reference/visual-review.md` + `fix-loop.md`. Removed `disable-model-invocation`. Agent reads PNGs, edits Vue/CSS, logs each fix, re-verifies contrast.

## 2026-07-06: Product-manager skill (whole-product PM orchestrator)

**Context:** User wanted PM beyond backlog: verify product works, is useful, suggest better alternatives; delegate UX, design, engineering research in code.

**Decision:** New `@heyeddi-product`: `load_product_context`, `audit_product`, `write_feature_spec`, `check_features`, `write_review_plan`, `verify_product`. Artifacts under `.heyeddi/docs/product/`. Delegates to `@ux-flow-auditor`, `@heyeddi-design critique`, `@visual-auditor`, `@engineering-excellence` per `reference/delegation.md`.

**Chain:** `@heyeddi-intake` → `@heyeddi-product` audit + specs → design/engineering → PM review → `@pre-merge-gate`.

## 2026-07-07: Cross-pillar workflow sync (product · UX · design)

**Context:** User wanted product, UX, and design flows connected: when one runs, others opine and maintain docs.

**Decision:** `@heyeddi-orchestrator` v1.2.0: `init_workflow_sync`, `load_workflow_context`, `append_pillar_opinion`. Artifacts under `.heyeddi/docs/workflow/opinions/`. Mandatory bookends in `@heyeddi-product`, `@ux-flow-auditor`, `@heyeddi-design`. Hub `docs/cross-pillar-workflow.md`.

## 2026-07-07: Two PR workflows (submission review vs respond)

**Context:** User needed distinct skills: (1) review submitted PR on committed diff only: product, docs, engineering, tests; (2) respond to human review comments with fix-vs-decline and re-gate.

**Decision:**
- **`@heyeddi-pr-review`** (new): `fetch_pr_context`, `check_doc_drift`, `audit_pr_changes`, `write_pr_review`, `verify_pr_review` → `.heyeddi/docs/pr-<N>-review.md`
- **`@heyeddi-pr-respond`** (v1.1): adds `verify_response`, `reference/workflow.md`, mandatory `pre_merge_gate` before summary

**Process:** See `docs/pr-workflows.md`. Evals: `uv run poe eval-pr-submission`, `uv run poe eval-pr`.

**Notes:** Submission review = reviewer/QA; responder = PR author after feedback. Default output is `.heyeddi/docs/`: post `gh pr review` only when user asks.

## 2026-07-07: v2 skill naming plan (`heyeddi-*` spine)

**Context:** User asked whether to rename all skills to `heyeddi-*` or only main workflows.

**Decision:** **Spine only** (6-8 renames), not all 22. Canonical v2 names: `heyeddi-intake`, `heyeddi-product`, `heyeddi-orchestrator`, `heyeddi-handoff`, `heyeddi-pr-review`, `heyeddi-pr-respond` (+ optional `heyeddi-ship-gate`, `heyeddi-handoff-flutter`). Guardrails stay descriptive (`verify-build`, `engineering-excellence`, …).

**Migration:** v2.0.0 ships alias stub folders (symlink to canonical) + `skills-registry.json` `aliases` map + `migrate-skill-names-v2.py` for `.heyeddi/` routing JSON. Remove aliases in v3.0.0.

**Process:** Full plan in `docs/v2-skill-naming.md`. **Implemented in v2.0.0** (2026-07-07).

**Executed:** `git mv` + alias stubs (`bootstrap-skill-aliases.py`), bulk replace (`apply-v2-skill-names.py`), `migrate-skill-names-v2.py`, registry `aliases`, `_catalog.py` resolution. Smoke **386/386**; `tests/test_skill_aliases.py` **5/5**.

**Notes:** `@heyeddi-design` unchanged. Typing `@heyeddi` in Cursor surfaces the pipeline spine. v1 names remain as deprecated alias folders until v3.0.0.

## 2026-07-07: Auto `.heyeddi/` migration on session start

**Context:** User expected reinstall to update `.heyeddi/`: skills should migrate project artifacts, not a separate manual script.

**Decision:** `@heyeddi-orchestrator` v2.0.0: `migrate_heyeddi`, `sync_heyeddi_workspace`; `write_skills_index` and `load_catalog --refresh` run migration first. Writes `.heyeddi/sync-state.json` + `docs/skill-name-migration-2.0.0.json`.

**Process:** Session start → `sync_heyeddi_workspace`. After `npx skills add` → same. Hub `migrate-skill-names-v2.py` delegates to skill script.

## 2026-07-07: Zero-command auto-sync; tool renamed to `sync`

**Context:** User should not need to run a manual orchestrator command: any HeyEddi skill invocation should keep `.heyeddi/` current.

**Decision:** `_auto_sync.ensure_heyeddi()` runs from every spine skill's `resolve_project_root()` (orchestrator, intake, product, handoff, design, pr-review, pr-respond). Renamed `sync_heyeddi_workspace` → `sync` (`sync.py`).

**Process:** Reinstall skills → use any `@heyeddi-*` skill normally; migration + index refresh happen automatically. Optional explicit full sync: `@heyeddi-orchestrator` `sync`.

## 2026-07-08: Scanner hardening (Snyk/Socket), v2.0.2

**Context:** skills.sh scanners flagged SSRF (urllib on caller URL) and subprocess-spawn capability on several skills.

**Decision:** No `# nosec`. Real mitigations only:
- `sync_openapi.py` (dart + backend type-bridgers): `validate_fetch_url()` sanitizer gate: http/https only, no embedded creds, host required; use explicit `urllib.request.Request(url, method="GET")`.
- `run_command()` (all `_skill_cli.py`) + direct `npm` call: resolve exe via `shutil.which()` to absolute path, `shell=False` explicit. Python spawns already use `sys.executable` (absolute): left as-is.

**Also fixed:** `heyeddi-pr-respond` / `heyeddi-pr-review` `_skill_cli.py` had lost `run_command` when the auto-sync variant was copied over them: re-added (hardened). This restored 8 failing PR-fetch smoke tests → 392/392.

## 2026-07-08: Orchestrator: remove in-skill subprocess spawn, v2.0.3

**Context:** `heyeddi-orchestrator` `sync.py` spawned its own `init_workflow_sync.py` via `subprocess.run([sys.executable, ...])` → Snyk Med Risk.

**Decision:** Extract `scaffold_workflow(root, force=)` in `init_workflow_sync.py`; `sync.py` imports and calls it in-process. Orchestrator now has **zero** subprocess/urllib/eval. Cross-*skill* spawns elsewhere keep `sys.executable` (needed for isolation).

**Note:** skills.sh scan lags releases: capability-only flags (Socket on handoff/intake, Gen on pre-merge-gate) are benign and irreducible without `# nosec`.

## 2026-07-08: skills.sh page polish, v2.0.4

**Context:** skills.sh org page GitHub button points at `github.com/heyeddi-com` (not `/skills`); 28 skills listed due to v1 alias stubs.

**Decision:**
- Root `skills.sh.json`: Pipeline / Engineering / Design & QA groupings on [skills.sh/heyeddi-com/skills](https://www.skills.sh/heyeddi-com/skills).
- v1 alias folders (`design-handoff`, `product-translator`, …) → `metadata.internal: true` in SKILL.md (hidden from `npx skills add --list`).
- Canonical install command in docs: `npx skills add HeyEddi-com/skills --skill <name>` (hub, not per-skill standalone repos).

**Process:** Install counts = Vercel `npx skills add` only. Share repo page URL, not org page. Re-run `npx skills add` after release to refresh skills.sh cache. No custom HeyEddi usage telemetry in skills.

## 2026-07-08: Next-skill handoff at task complete, v2.0.6

**Context:** User wants a copy-paste **prompt** for the next `@skill` when a pipeline task finishes (e.g. `@heyeddi-design craft /settings`), not `python scripts/...` paths.

**Decision:**
- `suggest_next_skill.py` returns `prompt` + `user_block` with **Prompt:** line for chat.
- `--mode` (shape, craft, audit, sync, …) refines chain (e.g. design shape → craft).
- 12 pipeline SKILL.md files: task complete only; utilities stripped.
- `reference/next-skill-handoff.md`: examples table.

## 2026-07-14: Remove deprecated v1 skill alias folders

**Context:** User asked to remove all deprecated skill names (v1 aliases from v2 rename).

**Planned (awaiting approval):** Delete the 6 deprecated alias install folders (`product-translator`, `product-manager`, `skill-orchestrator`, `design-handoff`, `pr-submission-review`, `pr-review-responder`) from `skills/`, mirrored `.agents/skills/` and `plugins/heyeddi-skills/skills/`. Update `skills.sh.json`, `skills-lock.json`, README/docs counts. Keep `skill-name-aliases.json` + migrate path so consumer `.heyeddi/` artifacts still remap old names (unless user requests full alias-map removal). Leave `design-handoff-flutter` (not deprecated). Leave historical `evals/runs/` snapshots untouched.

## 2026-07-14: v3.0.0 remove all v1 skill aliases

**Context:** User approved full removal: alias folders, alias map, migrate path, and bootstrap scripts. Only they use these skills.

**Decision / Executed:**
- Deleted 6 alias stub folders from `skills/` and `.agents/skills/` (`product-translator`, `product-manager`, `skill-orchestrator`, `design-handoff`, `pr-submission-review`, `pr-review-responder`). Kept `design-handoff-flutter`.
- Removed `scripts/skill-name-aliases.json`, `bootstrap-skill-aliases.py`, `apply-v2-skill-names.py`, `migrate-skill-names-v2.py`, `tests/test_skill_aliases.py`, orchestrator `_heyeddi_migrate.py` / `migrate_heyeddi.py`.
- Stripped alias resolution from `_catalog.py` / `_next_skill.py`; auto-sync + `sync` only refresh skills index.
- Bumped registry / README / plugin / orchestrator to **v3.0.0**; cleared deprecated grouping in `skills.sh.json` and lock entries.
- Regenerated fixture skills index; reinstalled `.agents/skills` from hub.
- Left historical `evals/runs/` and `learnings.md` history entries as-is.

## 2026-07-15: Run tests before release (missed on v3.0.0)

**Context:** Shipped v3.0.0 without full pytest / `poe test` / agent evals; user asked afterward.

**Rule:** Before tagging a release, always run:
1. `uv run pytest tests/ -q`
2. `uv run poe test` (skill smoke)
3. At least `uv run poe eval-orchestrator` (or `eval-all` for major)

**Note:** `evals/prompts/design-handoff/` must match case paths (`heyeddi-handoff/`): rename drift broke `eval-list` after v2 rename.

## 2026-07-15: Full verification after v3.0.0

**Ran:** pytest 15/15; `poe test` 293/293; all 16 agent evals eventually PASS.

**Issues found:**
1. `evals/prompts/design-handoff/` vs cases expecting `heyeddi-handoff/`: fixed by rename (uncommitted at time of run).
2. `eval-all | tee` without `pipefail` reported exit 0 after judge `RuntimeError` timeout: suite aborted mid-run.
3. Default judge timeout 300s too low for some cases; `--judge-timeout 900` fixed retries.
4. `design-handoff-flutter-settings` flaked once (missing `verify_tokens` in evidence); passed on retry.

**Improvements to pursue:** release checklist script; `set -o pipefail` in eval docs/poe; raise default `EVAL_JUDGE_TIMEOUT`; structure test that prompt_file paths exist; continue-on-error for eval-all.

## 2026-07-15: Release gate tooling (v3.0.1)

**Implemented:** `scripts/release-gate.sh`, default judge timeout 900s, `--all` continues on case errors, eval prompt-path pytest, `evals/runs/` gitignored, poe `eval-all` / `release-gate` tasks with `PYTHONUNBUFFERED=1`.

## 2026-07-15: Snyk auto-sync / prompt-injection hardening

**Context:** skills.sh / Snyk flagged `_auto_sync.py` as high-risk (search home + env paths, `sys.path.insert`, dynamic import) and `load_context.py` for untrusted PRODUCT.md/DESIGN.md ingestion.

**Triage:**
- **Real:** auto-sync path search + `sys.path` mutation: supply-chain shaped.
- **Stale:** findings mentioning `_heyeddi_migrate.py` (removed in v3.0.0).
- **Mostly capability FP:** agent running `npm test` / skill scripts (expected for engineering skills).
- **Prompt injection:** legitimate risk surface; wrap project docs as data.

**Fix:** Allowlist-only orchestrator script roots (skill sibling + project `.agents`/`.cursor` only); load `_catalog.py` via `importlib.util.spec_from_file_location` (no `sys.path`); wrap product/design markdown in `UNTRUSTED_PROJECT_DOC` delimiters.

## 2026-07-15: OpenAPI sync local-file only (Snyk third-party content)

**Context:** Snyk flagged `sync_openapi.py --url` as third-party content exposure (fetch → JSON → agent context).

**Decision:** Remove all network fetch from backend + dart type-bridgers. Sync only from a local file under project root (`openapi.json` or `--openapi <relpath>`). SKILL.md instructs agents to refresh with `curl … -o openapi.json` when needed. Stdout remains a summary (counts/names), never raw schema dump.

## 2026-07-15: Handoff brief third-party content wrapping

**Context:** Snyk flagged `load_handoff.py` reading outsider-authored `mockup-brief.md` (and possibly wireframe/design) into agent JSON as third-party content exposure.

**Fix:** Shared `_untrusted_doc.wrap_untrusted_doc()` used by:
- `heyeddi-handoff` `load_handoff.py` / `describe_handoff.py`
- `design-handoff-flutter` `load_handoff.py`
- `heyeddi-design` `load_context.py` (same helper; product/design already wrapped)

Emitted `mockup_brief_text`, `wireframe_md_text`, and `design_md_excerpt` are delimited as `UNTRUSTED_PROJECT_DOC` with an explicit data-only note. Paths remain unwrapped.

## 2026-07-15: PR review third-party content wrapping

**Context:** Snyk flagged `fetch_pr_context` (`gh pr view` / `gh pr diff`) ingesting outsider PR title/body/author/file list into JSON that `write_pr_review` embeds in `.heyeddi/docs/pr-<N>-review.md`.

**Decision:** Cannot remove `gh` fetch (core of the skill). Bound free text instead:
- `heyeddi-pr-review`: wrap title/body/author (+ `changed_files_text`) as `UNTRUSTED_EXTERNAL_CONTENT`; report H1 is only `PR #N` (title not in heading); metadata section is DATA-only.
- `heyeddi-pr-respond`: wrap comment/review `body` fields the same way in `fetch_pr_comments`.

## 2026-07-15: Product skill: auto-sync tighten + prompt boundaries + verify allowlist

**Context:** Scanner flagged (1) `_auto_sync` loading catalog from project `.agents`/`.cursor`, (2) `load_product_context` / `audit_product` / `check_features` ingesting `product.md` + feature specs without boundaries, (3) `verify_product` subprocess as execution vector.

**Fixes:**
1. `_auto_sync` allowlist = skill-tree sibling `heyeddi-orchestrator/scripts` only (plus self when running as orchestrator). No project-root path search, no env, no `sys.path`, no migrate.
2. Product scripts emit `product_md_text` / `feature_spec_texts` / wrapped `purpose` with `UNTRUSTED_PROJECT_DOC`.
3. `verify_product` only execs allowlisted sibling basenames (`audit_product.py`, `check_features.py`) with fixed `--check` flag filtering.

## 2026-07-15: PR respond comment fetch wrapping (reinforced)

**Context:** Snyk flagged `fetch_pr_comments.py` emitting outsider review/discussion/inline bodies into the agent “analyze vs PR goals” step.

**Status:** Wrapping was already applied earlier in this security batch; reinforced with:
- Also wrap `diff_hunk` free text
- Explicit DATA-only notes in SKILL.md / workflow.md / ANTI_PATTERNS
- `tests/test_fetch_pr_comments_untrusted.py`

## 2026-07-15: Handoff SUSPICIOUS trust-chain (triage + docs)

**Context:** Scanner marked screenshot-to-code handoff SUSPICIOUS: untrusted design inputs + code/shell subagents + chained skills without stated provenance. No exfiltration/malware shown.

**Triage:** Accepted as **elevated agent-safety / trust-chain risk**, not malware. Core workflow is coherent and intentional.

**Mitigations documented/enforced:**
- Existing `UNTRUSTED_PROJECT_DOC` wraps on brief/wireframe/design excerpts
- New `heyeddi-handoff/reference/trust-boundaries.md`: DATA-only inputs, Pass 1/2 separation, same-install-tree skill provenance allowlist
- Subagent worker trust preamble; ANTI_PATTERNS against mockup-driven installs
- Flutter handoff SKILL.md points at the same policy

## 2026-07-15: CI skill security: skill-trust (+ skills-check), not skills.sh CLI

**Context:** User asked to run skills.sh-adjacent security tools in CI. `npx skills` has no test/audit command.

**Decision (avoid duplication):**
- **Primary:** `@mnvsk97/skill-trust` `lint` on each `skills/*/`.
- **Secondary:** `skills-check audit --fail-on high` (injection/command). Do **not** also run `skills-check lint` (overlaps skill-trust; noisy `product-version` metadata).
- **Skip** `--include-registry-audits` in CI (local hub → skills.sh API 400; platform audits refresh after publish).

**Added:** `scripts/skill-security-scan.sh`, root `package.json` + lockfile, `.github/workflows/ci.yml` (pytest + smoke + scan), `poe skill-security`, release-gate step.

## 2026-07-15: v3.0.2 security hardening + CI + release

**Shipped:** Untrusted-doc wraps (handoff, design, product, PR review/respond, orchestrator opinions), auto-sync skill-tree-only allowlist, OpenAPI local-only, verify_product allowlist, trust-boundaries docs, CI skill-security scans. Merge PR #1 → tag **v3.0.2**.

## 2026-07-16: v3.0.3 path-only emit (Snyk W011)

**Context:** skills.sh still showed Med/Critical-class badges on v3.0.2 installs for skills that emit project/PR free text (W011 third-party content exposure). Wrapping alone did not clear scanners.

**Change:** Loaders no longer put outsider free text on stdout.
- Handoff / flutter / design / product / orchestrator → paths + `agent_read_paths`; agent uses Read tool
- PR review/respond → wrapped payload written under `.heyeddi/docs/`; stdout is path + counts/structure
- Also: filesystem-only `_auto_sync` (no `exec_module`), no home/env catalog roots, bridger schema summaries, handoff_meta whitelist

**Ship:** bump hub to **v3.0.3**; platform rescans after tag/release.

## 2026-07-16: Prose anti-slop (no em dashes / AI filler)

**Context:** Skills had UI anti-slop (`modern-reference.md`) and Cursor `deslop` for code, but no shared ban on em dashes or AI prose filler. Skill docs themselves were full of em dashes.

**Decision:**
- Canonical: `docs/prose-anti-slop.md`
- Copied to every skill as `context/PROSE_ANTI_SLOP.md` (+ template)
- Every `context/ANTI_PATTERNS.md` gets NEVER + pointer
- Scrubbed em/en dashes from skill docs and scripts
- Design craft checklist also gates UI copy via PROSE_ANTI_SLOP

**Note:** ASCII ` - ` is allowed; Unicode em/en dashes are not.

## 2026-07-16: Expanded AI prose slop ban list

**Context:** User demanded stronger prevention of obvious AI slop beyond em dashes.

**Expanded `docs/prose-anti-slop.md` / every `context/PROSE_ANTI_SLOP.md` with:**
- Soft-focus verbs, nouns, and adjectives (the list lives in `verify_prose.py`)
- Corporate sludge and chatbot residue
- Blog filler phrases and fake profundity patterns
- Structure bans (emoji theater, triad padding, hedge stacks)
- Replacement table + Slack smell test
- Stronger ANTI_PATTERNS NEVER line on all skills

## 2026-07-16: Automated GitHub releases on main

**Context:** Merge to main only ran CI; tagging was manual.

**Decision:** `.github/workflows/release.yml` on push to `main` reads `skills-registry.json` version and creates `vX.Y.Z` GitHub Release if the tag is missing. Version bumps stay in PRs. No full eval gate on release (PR CI is the gate).

**Maintainer:** bump version in PR → merge → auto-tag.

## 2026-07-18: Always post GitHub PR review after heyeddi-pr-review

**Context:** After `@heyeddi-pr-review`, default was report-only in `.heyeddi/docs/` unless the user asked to post.

**Decision:** Always post the review to GitHub via `gh pr review` when the submission review completes (Approve / Request changes / Block mapped to `--approve` / `--request-changes` / comment+block rationale). Keep the full report in `.heyeddi/docs/pr-<N>-review.md`.

**Exception:** GitHub forbids approving your own PR: post `--comment` with the same verdict text and note that a second reviewer must click Approve if branch rules require it.

**Process:** After `verify_pr_review --check` passes, run `gh pr review <N>` with the verdict; do not wait for a separate "post it" ask.

## 2026-07-24: Prose hard gate (`verify_prose.py`)

**Context:** User still saw em dashes in website copy despite July 2026 advisory `PROSE_ANTI_SLOP` rules. Agents skipped optional checklist items.

**Decision:**
- New `@heyeddi-design` tool `verify_prose.py --check` scans `src/**/*.vue`, `src/**/*.json`, locale paths, `.heyeddi/product.md`, `.heyeddi/design.md` for em/en dashes (U+2014/U+2013) and high-signal AI filler words/phrases.
- `@pre-merge-gate` runs prose audit by default (`--skip-prose-audit` to omit).
- `@heyeddi-design` setup step **3g** + `craft.md` step 11 require `verify_prose --check` before done.
- `@heyeddi-handoff` Pass 2 step 10b requires same before route complete.

**Process:** Fix reported file:line; replace dash with period/comma/colon or ASCII ` - `; rewrite filler per `context/PROSE_ANTI_SLOP.md`.

**Verify:** `uv run pytest tests/test_verify_prose.py`; `python3 scripts/test-skills.py heyeddi-design`.

## 2026-07-24: skills.sh official listing hygiene

**Context:** User wants HeyEddi skills listed as official on skills.sh (beyond telemetry indexing).

**Decision:**
- Playbook: `docs/skills-sh-official-listing.md` (installs → topics → frontmatter → security → vercel-labs/skills review).
- `scripts/sync-skill-frontmatter.py` sets `version` (manifest), `product-version` (hub registry), `author: HeyEddi-com` on all 22 `SKILL.md` files.
- GitHub topics on hub repo: `agent-skills`, `skills-sh`, `ai-agents` (+ existing `cursor`, `claude-code`).
- Template `templates/skill/SKILL.md` includes the three metadata fields for new skills.

**Process:** Run frontmatter sync on every hub version bump; drive installs via pinned `npx skills add` URLs; open vercel-labs/skills PR after traction.


## 2026-08-05: PR respond: hard-gate individual thread replies

**Context:** `@heyeddi-pr-respond` (and the PR review handler rule) often posted a summary or marked tracking RESPONDED without posting a reply in each GitHub comment thread.

**Decision:**
- Replies draft must use `## Comment <id>` sections with `## Summary` last.
- New `post_thread_replies.py` posts every drafted reply and writes `pr-<N>-posted.json`.
- `verify_response --check` fails if any tracked ID lacks a draft or posted log; `--live` also checks GitHub `in_reply_to_id` for inline comments.
- Fixture/eval path still uses `--fixture` (drafts only; optional `--dry-run` for posted.json).

**Process:** draft replies → `post_thread_replies` → `verify_response --check [--live]` → summary last.

**Notes:** Skill version **1.2.0**. Parent `pr-review-handler.mdc` got a hard-gate callout pointing at this flow.

## 2026-08-05: Skills update: detect and ask (no silent self-update)

**Context:** User asked whether skills should auto-self-update when newer versions exist, or ask first.

**Decision:** Detect + ask. Never silent install.
- Hub-wide check (max installed `product-version` vs GitHub latest release via `gh`)
- Runs on `@heyeddi-orchestrator` `sync` and `check_skills_update` (not every skill invoke)
- 24h throttle; kill switch via `--disable`, sync-state, or `HEYEDDI_SKILLS_UPDATE_CHECK=off`
- Agent must show `user_block` and wait for approval before `npx skills add`

**Process:** `check_skills_update` → ask → on yes install; on skip `--dismiss --latest`.

**Notes:** Orchestrator skill **3.1.0**. See `reference/skills-update.md`.

## 2026-08-05: PR respond: ban top-level acknowledgement spam

**Context:** Agents posted Conversation-tab spam like "Acknowledged review attachment PRR_…" instead of replying in the reviewer's thread.

**Decision:**
- Individual replies MUST use `…/pulls/<N>/comments/<ID>/replies` only
- `gh pr comment` allowed at most once for final Summary
- Review submission bodies are not threads (skip top-level post)
- Ban acknowledgement body patterns in `post_thread_replies`

**Notes:** Skill **1.2.1**. Parent `pr-review-handler.mdc` updated.

## 2026-08-07: PR respond: discussion quote-reply (no bare main-node)

**Context:** Agents still answered `@heyeddi-ci` Conversation comments as bare top-level `gh pr comment` posts (main Conversation node), not nested under the parent and without quoting it.

**Decision:**
- Inline / review-thread: `/pulls/<N>/comments/<ID>/replies` only
- Discussion IssueComments: no public nest API → **quote-reply** (`> parent snippet` + answer); refuse bare `@bot` posts
- If inline `/replies` fails → same quote-reply fallback
- Fix routing: tracking `type=discussion` wins even when the id is numeric (IssueComment databaseId)
- `post_thread_replies` injects the quote from `pr-<N>-comments.json` when the draft omits it
- Live verify only requires `in_reply_to_id` for explicit `inline` rows

**Process:** draft → `post_thread_replies` → `verify_response --check [--live]` → optional Summary last.

**Notes:** Skill **1.3.0**. Parent `pr-review-handler.mdc` hard gate updated.

## 2026-08-09: Recreated HeyEddi CI skill pack (symlink-safe)

**Context:** `heyeddi-ci-guide`, `heyeddi-ci-respond`, `heyeddi-ci-fails`, `heyeddi-ci-runners` were wiped by a checkout. `plugins/heyeddi-skills/skills` is a symlink to `../../skills`.

**Process:** Write only under `skills/<name>/`. Copy into `plugins/heyeddi-ci-skills/skills/` with `cp -a` (real dirs). Never `rm -rf` via the heyeddi-skills symlink path. CI respond uses `pr-{n}-ci-*` artifact names; ephemeral PR scratch is gitignored via project-engineering scaffold snippet.


## 2026-08-09: HeyEddi CI skill pack + ephemeral PR scratch

**Context:** CI-only agent skills for config, responding to HeyEddi findings, Check failures, runners placeholder, and guide. Orphan `.heyeddi/docs/pr-*` files after merge.

**Decision:**
- Ship `@heyeddi-ci-config|guide|respond|fails|runners` in hub + marketplace plugin `heyeddi-ci-skills`
- Runners skill is PLACEHOLDER (fail-closed; never claim jobs ran)
- Feedback: debate + support@ only (no FP API)
- PR artifacts (`pr-*-{tracking,replies,posted,comments,context,review,ci-*}`) are ephemeral: never commit; gitignore via project-engineering scaffold
- `plugins/heyeddi-skills/skills` is a symlink to `../../skills`: never `rm -rf` through it

**Process:** Author under `skills/<name>/`; `cp -a` into `plugins/heyeddi-ci-skills/skills/`. Living contract via `load_policy_contract`. Merge only with **authorize merge**.

**Notes:** Hub **v3.2.0**. Docs: `docs/ci-skills.md`.

## 2026-08-09: Packs: heyeddi-skills + heyeddi-ci-skills from one hub

**Context:** Brand the hub as **heyeddi-skills**; ship CI as a separate pack/plugin without a second skill monorepo. Legacy `plugins/heyeddi-skills/skills → ../../skills` whole-dir symlink made `rm -rf` delete SSOT.

**Decision:**
- SSOT: `skills/<name>/` only
- Packs: `packs/heyeddi-skills.json` (full), `packs/heyeddi-ci-skills.json` (CI subset)
- Sync: `./scripts/sync-plugins.sh` → per-skill symlinks (default) or `--copy`
- Marketplace lists both plugins; landing `heyeddi-ci-skills/` is install docs only
- Optional later: rename GitHub repo `skills` → `heyeddi-skills`

**Process:** Edit pack JSON when adding skills → `sync-plugins.sh` → commit plugin link/copy updates as needed.

## 2026-08-09: GitHub CI releases both packs (no repo rename)

**Context:** Keep GitHub repo `HeyEddi-com/skills`. Publish **heyeddi-skills** + **heyeddi-ci-skills** on each hub version tag.

**Decision:**
- `ci.yml`: sync-plugins + registry↔pack consistency before pytest
- `release.yml`: sync-plugins; require full pack version == registry; create `vX.Y.Z` with notes from `write-release-notes.py` and attach both pack JSON assets
- No GitHub rename

**Process:** Bump `skills-registry.json` + `packs/heyeddi-skills.json` (and CI pack version when needed) in PR → merge main → Release workflow.

## 2026-08-09: Dual public repos for skills.sh (v3.3.0)

**Context:** skills.sh indexes GitHub repos 1:1. Branding packs as heyeddi-skills / heyeddi-ci-skills inside one `skills` repo left a single skills.sh page.

**Decision:**
- Rename GitHub `HeyEddi-com/skills` → `HeyEddi-com/heyeddi-skills` (redirects keep old URL)
- Publish CI pack mirror `HeyEddi-com/heyeddi-ci-skills` via `scripts/publish-ci-pack-repo.sh`
- SSOT remains the hub `skills/<name>/`; CI repo is mirror only
- App CTAs install `heyeddi-ci-skills`; orchestrator update checks hub `heyeddi-skills`
- `inspect_repo` accepts heyeddi-skills, heyeddi-ci-skills, and legacy `skills` lock pins
- Release workflow syncs CI mirror when `CI_PACK_PUSH_TOKEN` / cross-repo token available

**Process:** Bump hub + CI pack versions → sync-plugins → merge → Release tags hub → publish-ci-pack-repo pushes mirror.

**Install:**
```bash
npx skills add HeyEddi-com/heyeddi-skills -a cursor -y --skill '*'
npx skills add HeyEddi-com/heyeddi-ci-skills -a cursor -y --skill '*'
```

## 2026-08-09: Monorepo only (no CI skills.sh mirror)

**Context:** Dual GitHub repos for skills.sh conflicted with the agreed monorepo model (one hub, two Marketplace packs).

**Decision:**
- Single public hub: `HeyEddi-com/heyeddi-skills` (local folder may stay `skills`)
- Packs `heyeddi-skills` + `heyeddi-ci-skills` are plugins/manifests inside the hub: **not** a second GitHub skill tree
- Remove `publish-ci-pack-repo.sh` / `CI_PACK_PUSH_TOKEN` / mirror sync
- Archive `HeyEddi-com/heyeddi-ci-skills` if it was created as a publish mirror
- CI install: selective `--skill heyeddi-ci-*` from the hub, or Marketplace plugin **heyeddi-ci-skills**

**Process:** Author under `skills/<name>/` → `sync-plugins.sh` → release attaches both pack JSON assets.

## 2026-08-09: Dual skills.sh repos restored (v3.4.0 / CI 1.2.0)

**Context:** The monorepo-only decision (single hub, Marketplace packs only) conflicted with skills.sh indexing **one page per GitHub repo**. CI consumers need a dedicated install URL.

**Decision (reverses “Monorepo only (no CI skills.sh mirror)”):**
- Hub GitHub remains `HeyEddi-com/heyeddi-skills` (local folder may stay `skills`)
- Publish CI pack mirror `HeyEddi-com/heyeddi-ci-skills` via `scripts/publish-ci-pack-repo.sh`
- SSOT stays `skills/<name>/` in the hub; CI repo is a published skills.sh package only
- Marketplace still lists both plugins from the hub
- Release workflow optionally syncs the CI mirror when secret `CI_PACK_PUSH_TOKEN` is set (never use `secrets.X || github.token`: invalid Actions expression)

**Install:**
```bash
npx skills add HeyEddi-com/heyeddi-skills -a cursor -y --skill '*'
npx skills add HeyEddi-com/heyeddi-ci-skills -a cursor -y --skill '*'
```

**Process:** Bump hub + CI pack versions → `sync-plugins.sh` → merge → Release tags hub → `publish-ci-pack-repo.sh --push` (or Actions with token).

## Commit + push before PR/CI reply posts (2026-08-10)

**Context:** `@heyeddi-ci-respond` posted “Fixed” while fixes were still local; HeyEddi debate correctly said it could not verify (remote HEAD unchanged).

**Rule:** After applying fixes, **commit + push** to the PR branch **before** `post_thread_replies`. Hard gate: `assert_fixes_pushed --check` (also enforced inside `post_thread_replies` unless `--dry-run` / `--allow-unpushed`). Decline-only may use `--allow-unpushed`. Never claim Fixed while dirty/unpushed.

**Skills:** `heyeddi-ci-respond` v1.1.0, `heyeddi-pr-respond` v1.4.0 in hub `skills/`.

## 2026-08-11: Skills release needs a version bump

**Context:** Merged docs-only routing clarity (#15) without bumping `skills-registry.json`; Release workflow no-oped because `v3.4.1` already existed.

**Process:** Bump hub + CI pack versions in a release PR → `sync-skill-frontmatter.py` → `sync-plugins.sh` → merge `main` → verify hub GitHub Release. If Actions logs `Skipping CI mirror push` (no `CI_PACK_PUSH_TOKEN`), run locally:

```bash
./scripts/publish-ci-pack-repo.sh --out ../heyeddi-ci-skills --push
```

**Notes:** Released **v3.4.2** (hub) / **v1.2.2** (CI pack) for respond-skill routing clarity.

## 2026-08-11: Merge `@heyeddi-pr-respond` + `@heyeddi-ci-respond` (v2.0.0)

**Context:** User wanted one respond skill, no `pr-*` scratch files, commit+push before Fixed replies, and proper handling of HeyEddi CI **root review summaries** (review submission bodies listing path:line findings).

**Decision:**
- **`@heyeddi-pr-respond` v2.0.0** is the single respond skill for human + HeyEddi CI + all bots
- **`@heyeddi-ci-respond`** deprecated alias (`metadata.internal`, empty manifest tools)
- No `.heyeddi/docs/pr-*` or `pr-*-ci-*` files: temp cache + `--replies-text` only
- New `build_comment_inventory.py`: parses root review bodies for `` `path:line` ``, links to inline IDs, flags orphans
- Mandatory pipeline: fetch → inventory → fix/decline all items → commit+push → post_thread_replies → verify `--use-inventory --live`

**Process:** CI-specific scripts merged into `heyeddi-pr-respond/scripts/`; `docs/pr-workflows.md` unified.

**Notes:** Reinstall `@heyeddi-pr-respond` in consumer projects. Delete legacy scratch files under `.heyeddi/docs/`.

## 2026-08-11: Delete `@heyeddi-ci-respond` (v3.4.4)

**Context:** v3.4.3 left `heyeddi-ci-respond` as a deprecated alias; `npx skills add` still installed two respond skills.

**Decision:** Remove `skills/heyeddi-ci-respond/` entirely from registry, packs, and skills.sh. One skill only: `@heyeddi-pr-respond`.

**Process:** Uninstall stale copy: `rm -rf .agents/skills/heyeddi-ci-respond` (or `~/.cursor/skills/heyeddi-ci-respond`).

## 2026-08-13: Calm wow in heyeddi-design + visual-auditor

**Context:** Volta Studio inspiration; consumer asked for wow on marketing + app while staying calm B2B. First edit landed only in `heyeddi-tool/.agents/skills/` (install copy); corrected to SSOT.

**Process:**
- Edit `skills/heyeddi-design/` and `skills/visual-auditor/` in this hub first
- Then install/sync into consumer `.agents/skills/` (do not treat install trees as SSOT)

**Date:** 2026-08-13

## 2026-09-04: Always-on: orchestrator + engineering excellence + prose

**Context:** User wants engineering excellence on every chat (plans and changes), with orchestrator always-on as router. Errors fail; warns advisory.

**Decision:**
- Hub policy: `docs/always-on-skills.md` (orchestrator + excellence + prose + clarify-before-act)
- `@engineering-excellence` v1.1.0: `check_engineering_plan` (plan gate) + `audit_engineering --check` (change gate); missing eng docs / extreme files = **error**; warns advisory
- `@pre-merge-gate` v1.2.0: runs `audit_engineering --check` by default (`--skip-engineering-audit` emergency only)
- Next-skill chain: handoff → engineering-excellence → visual-auditor → pre-merge-gate
- Bookends on project-engineering, flutter-engineering, heyeddi-handoff, design-handoff-flutter, heyeddi-pr-respond
- `@heyeddi-orchestrator` always-on router (`reference/always-on.md`)

**Verify:** `uv run pytest tests/test_engineering_always_on.py tests/test_next_skill.py`; `python3 scripts/test-skills.py engineering-excellence`

## 2026-09-04: Spot runners shipped: retire CI skills PLACEHOLDER

**Context:** HeyEddi CI product (`heyeddi-tool/heyeddi-ci`) runs sealed `pipeline:` on Spot and GHA overflow/always under entitlement. Skills still said PLACEHOLDER/fail-closed.

**Decision:**
- `@heyeddi-ci-runners` v2.0.0: GHA-first (`HEYEDDI_RUNS_ON`) + sealed `pipeline:` for no-GHA; evidence before execution claims
- `@heyeddi-ci-config` v1.2.0: drop placeholder language; prefer `pipeline: {}` when workflows exist
- Cascade: guide, fails, registry, README, `docs/ci-skills.md`, packs, orchestrator next-skill
- Replace `assert_runners_placeholder` with `assert_runners_claims` (deprecated alias kept)

**Claim rule:** Jobs *can* run when entitled; jobs *did* run only with Check/Spot evidence (`HeyEddi Runner: …` or workflow Check).

**Verify:** `uv run pytest tests/test_heyeddi_ci_skills.py`

## 2026-09-06: `@heyeddi-setup`: stack + prefs in `stack.json`

**Context:** Need a re-runnable project setup that captures git/tools/agent prefs alongside stack, so agents always honor one file.

**Decision:**
- New skill `@heyeddi-setup`: Q&A writes **only** `.heyeddi/stack.json` (no separate prefs file)
- Required keys: frontend/backends/ports + `git.*` + `tools.*` + `agent.*` + `setup.*`
- Job is **ensure keys exist** (ask/confirm), not silent repo sniffing
- Re-run: `list_questions` shows current defaults → `write_setup` → `verify_setup --check`
- Orchestrator session start suggests setup when prefs incomplete; next-skill: orchestrator → setup → intake

**Process:** `load_setup` → ask → `write_setup --json` → `verify_setup --check`

**Verify:** `uv run pytest tests/test_heyeddi_setup.py tests/test_next_skill.py`; `python3 scripts/test-skills.py heyeddi-setup`

## 2026-09-06: `@heyeddi-setup` prefs-only + env presets

**Context:** Frontend/backends/package manager/CI should not be quiz questions; they are discovered as the project evolves. Git model should default to production+staging envs with an escape hatch.

**Decision:**
- Setup asks only: env preset (`main_staging_dev` | `main_dev`), custom workflow (null or description), worktrees, agent commit/push
- Always require `environments.production` + `environments.staging`
- `custom_workflow` non-null → `preset: custom`
- Tech keys optional for `verify_setup`

**Verify:** `uv run pytest tests/test_heyeddi_setup.py`

## 2026-09-06: Prefer host surfaces; no capability probe

**Context:** Agents should use native plan / data / visual tools when the host provides them (Cursor, other IDEs, CLI, Cloud Run), without Cursor-only hardcoding.

**Decision (lean):**
- Orchestrator `reference/host-surfaces.md`: intent → prefer session tools → portable fallback
- Always-on cite in orchestrator + `docs/always-on-skills.md`
- Discovery = injected tool list only; **no** skill-side probe script
- Design `visual-tools.md` points at host-surfaces for degrade policy

**Anti-pattern:** Guessing IDE capabilities from the filesystem.

## 2026-09-08: `@heyeddi-setup` HARD prefs gate

**Context:** Setup skill existed with `verify_setup --check`, but always-on policy only soft-suggested it. Agents could invent git/agent prefs.

**Decision:**
- Promote `@heyeddi-setup` to always-on **hard gate** for git/CI/commit/push/agent assumptions (non-git work may continue)
- `reference/setup-always-on.md`; hub `docs/always-on-skills.md` fail rule; orchestrator hard-routes on fail
- `@pre-merge-gate` runs `verify_setup --check` (`setup-audit`; emergency `--skip-setup-audit` only)
- Bookends: project-engineering, flutter-engineering, heyeddi-pr-respond
- Skill v1.2.0 ALWAYS-ON description

**Process:** `verify_setup --check` before prefs-dependent actions; incomplete → `@heyeddi-setup` until pass

**Verify:** `uv run pytest tests/test_setup_always_on.py tests/test_engineering_always_on.py tests/test_heyeddi_setup.py`

## 2026-09-14: Better design escalates to shape (not polish-only)

**Context:** Asking for a "better design" routinely produced spacing/token tweaks because improve-existing intent was routed to critique → polish, which forbids IA change.

**Decision:** `heyeddi-design` v2.5.1: critique **ambition gate** (Escalate shape | Stay polish). Redesign phrases ("better design", "make it better", "redesign", "new look", "overhaul", "wow", "top notch") plus template/name-swap/missing signature triggers → **shape → craft → implement**. Polish only when gate says Stay.

**Process:**
1. Critique writes Ambition gate section
2. Escalate → `shape` (Design signature) → craft → stack implementer
3. Stay → P0/P1 implement + visual-auditor

**Files:** `skills/heyeddi-design/SKILL.md`, `reference/critique.md`, `polish.md`, `design-ambition.md`, `context/ANTI_PATTERNS.md`, `VOCABULARY.md`, `EXAMPLES.md`, `manifest.json`

**Notes:** Reinstall/sync skill into consumer `.agents/skills/` after publish; do not treat install trees as SSOT.

## 2026-09-20: Design briefs: named taste + hard rejects + 6-width done gate

**Context:** First ships often landed as "random framework + dark mode" because briefs opened with adjectives ("professional", "clean") instead of named aesthetic + rejects. Three audit widths also missed large-phone, layout-hinge, and wide-stretch bugs.

**Decision:**
- **`heyeddi-design` v2.6.0**: ALWAYS-ON description for any design/look/feel talk. New `reference/brief-language.md` (auto-load): subject/metaphor, hard rejects, hero composition, type roles, accent vs edge, responsive contract, token SSOT, ask-next table, pasteable prompt. Design signature + discover/shape/ambition/aesthetic/ANTI_PATTERNS wired. Done = logo-off brand test + auditor `--preset done`.
- **`visual-auditor` v3.2.0**: `fast` = `375,768,1440` (iteration); `done`/`flagship` = `375,430,768,1024,1440,1920`. `finalize_visual_review` defaults to done. Scripts: `_widths.py`, `--preset` on capture/contrast/finalize.

**Process:**
1. Any design talk → load `brief-language.md` first; pin taste + rejects before craft
2. Iterate with fast widths; before flagship/marketing done → `--preset done` and fix
3. Reinstall/sync skills into consumer `.agents/skills/` after publish

**Files:** `skills/heyeddi-design/reference/brief-language.md`, `SKILL.md`, `discover.md`, `shape.md`, `design-ambition.md`, `aesthetic-direction.md`, `foundations.md`, `critique.md`, `ANTI_PATTERNS.md`, `VOCABULARY.md`, `EXAMPLES.md`, `manifest.json`; `skills/visual-auditor/` presets + docs; `skills-registry.json`

## 2026-10-07: @heyeddi routes design to taste, then product

**Context:** `heyeddi-design` kept shipping generic UI because it is a process skill. Taste has to be a one-pass partner, not another discover/shape pipeline.

**Decision:** Hub **v3.5.0**.
- Router folder is `skills/heyeddi` (`@heyeddi`). `heyeddi-orchestrator` is a deprecated alias.
- `taste-penpot` owns look (one pass). Vendored Anthropic `frontend-design` (Apache-2.0) under `third-party/frontend-design/`.
- `heyeddi-design` v2.7.0 records personas and those tokens, then hands off. It does not invent a second palette.
- `.heyeddi/stack.json`: `design.taste` stays `on`; `design.penpot` is `auto` | `on` | `off` (stamped on write, not required for verify).
- Design skills.sh mirror: pack `heyeddi-design-skills`, repo slug `HeyEddi-com/heyeddi-design-skills` (not the skill name). Publish with `./scripts/publish-design-pack-repo.sh`.

**Process:** `@heyeddi` → `@taste-penpot` → `@heyeddi-design` → handoff. Reinstall skills after publish.

## 2026-10-22: Vue design system and Penpot API MCP

**Context:** Vue UI was still routed through PrimeVue plus optional OpenProps, and Penpot visuals used the browser plugin MCP (`@penpot/mcp`, `execute_code`).

**Decision:** `@vue-design-system` routes implementation. Vue 3 Composition API only. No React, no Tailwind, no Bootstrap.

- App shell, drawers, mobile gestures, Capacitor/Tauri: `@quasar-foundation`
- Dense data, forms, overlays: `@primevue-aura` (Aura preset, Quasar CSS first)
- Motion: `@motion-physics` (`@vueuse/motion` springs; no linear spatial easing)
- Terminal: `@cli-interface-design` (`@clack/prompts`, `consola`, `picocolors`)
- Color: `@aura-design-tokens` (`--app-*` bridge to `--p-*` and `--q-*`)
- Designer visuals and demos: `@taste-penpot` via **Penpot API MCP** (`penpot-api` / `penpot-api-mcp`). Do not use the plugin MCP. The API server reads, searches, and exports; demos are a brief plus an export, not `execute_code`.
- `@primevue-openprops-architect` stays as a compatibility name and still runs `validate_vue.py`.

**Process:** `@heyeddi` → `@taste-penpot` (API MCP) → `@heyeddi-design` → `@heyeddi-handoff` → `@vue-design-system` and the matching child skill.

**Notes:** MCP config for PrimeVue and Quasar is stdio `npx`. Penpot API MCP is HTTP on `127.0.0.1:3051`. Never print `PENPOT_ACCESS_TOKEN`.

## 2026-10-22: Visual verification and CLI stdout

**Context:** The Vue design system could route components but could not see the rendered page. PrimeVue and Quasar MCP servers do not render pixels. CLI skills stopped at the source file.

**Decision:** `@visual-verification` runs after GUI motion. It screenshots `http://localhost:5173` with the Playwright MCP (`@playwright/mcp`: `browser_navigate`, `browser_resize`, `browser_take_screenshot`) at 1440×900 and 390×844, then fixes overlap, wrap, padding, and unstyled type before done. Not Puppeteer. `@visual-auditor` still records the review. `@cli-interface-design` runs the script and reads ANSI stdout instead of using a browser.

**Process:** GUI → `@motion-physics` → `@visual-verification` → `@visual-auditor`. CLI → run → read stdout.

## 2026-10-23: Local-first gate for Terraform and live cloud writes

**Context:** An agent was asked to prepare a calendar-account change and instead started changing live Google resources. Prompt text that says "do not apply" did not stop it.

**Decision:** `@heyeddi-local-first` is always on for infra and account work. `terraform plan` (and OpenTofu plan, Pulumi preview, Ansible check) is allowed, and the agent must warn from the plan. The Cursor user hook denies `terraform apply` / `destroy` / `import` / state edits, mutating `gcloud`, GAM writes, Firebase deploy, kubectl/helm/aws writes, and the same commands hidden in `bash -c`, `python -c`, command substitution, or a local script. Google API writes via curl are denied. Reads stay allowed.

**Process:** Edit the repo, run `terraform plan`, warn, stop. Live apply stays in Cloud Build `terraform-release` after review, or in a terminal the human runs. Install the hook with `python3 skills/heyeddi-local-first/scripts/install_user_hook.py` (`~/.cursor/hooks.json`, fail closed).

**Notes:** The hook does not wrap the human's own shell. There is no agent bypass flag.

## 2026-10-23: Local-first gate lives in the skill, for every agent

**Context:** The first cut installed a Cursor user hook (`~/.cursor/hooks.json`). That only blocks Cursor. The request was to put the gate in the HeyEddi skills so every agent that loads them follows it.

**Decision:** `@heyeddi-local-first` is the gate, same shape as `verify_setup --check`. Every agent runs `classify_command.py --check` before Terraform, gcloud, Firebase, Kubernetes, or Google account commands. Exit 1 means do not run the command. `terraform plan` exits 0 and the agent must warn from the plan. `@heyeddi` lists this next to setup and engineering.

**Process:** Edit the repo, checker, plan, warn, stop. Live apply stays in Cloud Build `terraform-release` after review, or in a terminal the human runs.

## 2026-10-23: Code-to-design, zcube Penpot, morph, and depth

**Context:** Asking an agent to redesign an app from scratch kept the current look. Skills were design-to-code. The read-only Penpot API MCP could not create boards across projects.

**Decision:** A from-scratch, redesign, new-look, or overhaul request loads `@taste-penpot` `references/code-to-design.md` first. Scope is the whole app, the named pages, or one page. The pass inventories routes, components, CSS, and lazy loading, writes fixes, and proposes a new look. It does not edit Vue until the user asks to build. Designer boards use `npx -y penpot-mcp-server` (`@zcubekr/penpot-mcp-server`). Delete tools stay off unless the user named that exact target. `@layout-morph` is Quasar `v-morph` for a shared element in one view. `@fancy-ui-craft` is spotlight, glass, one TresJS accent, and a local dotLottie, only where depth was requested. Colors stay in `design-tokens.css`.

**Process:** Audit → proposal → Penpot boards → stop. Build is a later request and follows `@vue-design-system` for the scoped pages only.

## 2026-10-27: Penpot skills use only @zcubekr/penpot-mcp-server

**Context:** `npx -y penpot-mcp-server` resolves to the unscoped npm package (Mart1M: `get_board`, `get_tokens`), which is the default Penpot MCP. Designer boards must use the scoped server instead. `@penpot/mcp` (plugin, `execute_code`) and `penpot-api-mcp` stay forbidden.

**Decision:** `@taste-penpot`, `@vue-design-system`, `@heyeddi-handoff`, and `@heyeddi-design` use only `@zcubekr/penpot-mcp-server` (`npx -y @zcubekr/penpot-mcp-server`, GitHub `zcube/penpot-mcp-server`). A connected server counts only when `list_teams` and `create_frame` are present. If that server is missing and `design.penpot` is not `off`, ask once and merge it into the project's `.cursor/mcp.json` only after an explicit yes. Never write `PENPOT_ACCESS_TOKEN` into the file. A no, or `design.penpot: off`, falls through to the written spec. Do not call the other Penpot servers while waiting.

**Process:** `skills/taste-penpot/references/penpot-mcp.md` is the install contract. Plugin trees are symlinks to `skills/`. The live install under `~/.agents/skills/` was copied from those files on 2026-10-27.

## 2026-10-29: Penpot layout is Flex or CSS Grid

**Context:** Penpot uses browser CSS Flexbox and CSS Grid on the canvas. Design skills still specified spacing and frames, so agents could fake stacks with absolute rectangles and hand off CSS that did not match Inspect.

**Decision:** `taste-penpot` v1.1.0 owns `references/flex-grid.md`. 1D regions (components, nav, chips, cards) are Flex (Shift+A): direction, justify, align, gap, wrap, and child Fit Content / Fill / Fix. 2D regions (page skeletons, dashboards, galleries) are CSS Grid (Ctrl/Cmd+Shift+A): `fr`, `px`, `auto`, `minmax`, and cell spans. `penpot-demo.md` records the engine per region. Inspect CSS is the implementation spec. The app frame stays Quasar (`q-drawer` width and `q-header` height are the fixed tracks). `view="lHh Lpr lFf"` is the full-height sidebar with the header in the main column. Page interiors use the named engine. `heyeddi-design` v2.8.0, `heyeddi-handoff` v1.4.0, and `vue-design-system` v1.0.1 load that reference. Hub **v3.8.2**. Design pack **v1.2.2**.

**Process:** PLAN names the engine. ACT writes it on the frame when the MCP schema allows, otherwise into the demo brief and the HTML fallback. Handoff copies `display: flex` or `display: grid` into the Implementation spec. At 375 a sidebar track becomes the drawer.

## 2026-10-29: Penpot layout field names

**Context:** A plugin-API note used `layoutChild` sizing (`fix`, `fill`, `auto`), grid tracks, and TypeScript boards. `create_frame` on `@zcubekr/penpot-mcp-server` does not set those fields. Two names in the note were wrong, and the samples hardcoded a hex and a font.

**Decision:** `taste-penpot` v1.1.1 records the file-format names in `references/flex-grid.md`. Child sizing is `fix`, `fill`, or `auto` (panel Fit Content is `auto`). Grid track type `flex` means `fr`. Track type `fixed` is px. Child `fix` is not track `fixed`. Placement is `appendChild(child, row, column)`. Span is `layoutCell.rowSpan` and `columnSpan`, not `layoutChild.rowSpan`. Do not set width or height on a child the layout owns. Do not call `@penpot/mcp` to run `penpot.createBoard()`. Hub **v3.8.3**. Design pack **v1.2.3**.

## 2026-10-30: Penpot 2.19 per-side strokes and shared tokens

**Context:** Penpot 2.19 can set a stroke on each side of a board or rectangle, and tokens can be published from a shared library. A video note also included keyboard shortcuts, the path editor, and API calls that are not in the plugin schema.

**Decision:** `taste-penpot` v1.2.0 owns `references/strokes-and-tokens.md`. A divider is `strokeWidthBottom` (and the other sides at 0), not a 1px flex child. Inspect CSS is `border-*-width`. Alignment is `center`, `inner`, or `outer`. Tokens bind by name with `applyToken`. A shared library publishes `design.md` roles. `create_frame` still sends one `strokeWidth` until the schema grows. Do not call `@penpot/mcp`. Hub **v3.8.4**. Design pack **v1.2.4**. CI pack **v1.4.4**.

## 2026-11-02: pr-respond thread resolve must never "not find" a thread

**Context:** Agents running `@heyeddi-pr-respond` sometimes reported they could not find a GitHub thread and skipped the reply. Root causes: numeric discussion ids posted to `/pulls/.../comments/.../replies`, a non-existent `/issues/comments/{id}/replies` endpoint, child reply ids (GitHub rejects reply-to-reply), unpaginated fetches, and no MCP escape hatch.

**Decision:** `heyeddi-pr-respond` v2.2.0: `_comment_resolve.py` classifies every id (cache → live GET review comment → live GET issue comment → GraphQL node). Walk `in_reply_to_id` to the **root**. Inline: REST `/replies` then GraphQL `addPullRequestReviewThreadReply`. Discussion: **quote-reply** via `POST .../issues/{pr}/comments`. `fetch_pr_comments` paginates. New `resolve_reply_targets`. On any script error, agent **must** use GitHub MCP `add_reply_to_pull_request_comment` (inline root id) or `add_issue_comment` with quote: never stop with "thread not found". Primary path remains `gh` CLI.

**Process:** fetch (paginate) → inventory → fix/push → `post_thread_replies` → on error `resolve_reply_targets` + MCP → `verify_response --live`.

## 2026-11-02: Release hub v3.8.5 / CI pack v1.4.5

**Context:** Ship `heyeddi-pr-respond` v2.2.0 reliable thread resolve (REST → GraphQL → MCP fallback).

**Decision:** Hub **v3.8.5**. CI pack **v1.4.5**. Design pack unchanged at 1.2.4.

## 2026-11-02: Design identity gate (≥3 options before pixels)

**Context:** Design requests without a pinned style often shipped generic UI; users had to ask for a redo with a real identity.

**Decision:** `@taste-penpot` v1.3.0 owns `references/identity-gate.md`. When no style/brand is pinned and the task is not a refine of an existing `design.md` system: present **≥3** project-grounded identities (metaphor, typography, named hex colours, hard rejects, why this product), **stop until the user chooses**, then PLAN → ACT. Text + hex is enough; GenerateImage optional. Refine preserves identity (skip gate). Redesign / from scratch re-opens the gate after code audit. `@heyeddi-design` v2.9.0 and `@heyeddi` router sync. Design pack **v1.2.5**.

**Process:** Design talk → taste identity gate (if unset) → choice → tokens → heyeddi-design record → craft/handoff.

## 2026-11-02: Release hub v3.8.6 / design pack v1.2.5

**Context:** Ship design identity gate (`taste-penpot` v1.3.0, `heyeddi-design` v2.9.0).

**Decision:** Hub **v3.8.6**. Design pack **v1.2.5**. CI pack unchanged at 1.4.5.

## 2026-11-04: Layout hard gates (hi-fi bar for taste + design)

**Context:** Suite / settings passes shipped "words in a gray rectangle" because (1) `@zcubekr/penpot-mcp-server` only places absolute frames/rects/text (no Flex, no nest), and (2) agents treated connected MCP as done, skipped ACT 2.6 HTML, skipped separate field rows on an 8px grid, and skipped visual QA.

**Decision:** Hub **v3.8.7**. Design pack **v1.2.6**. CI pack unchanged at 1.4.5.
- `@taste-penpot` **v1.4.0** owns `references/layout-hard-gates.md`:
  - Gate A text-wall reject (separate fields on 8px grid)
  - Gate B absolute MCP ≠ Flex claim (boards are low-fi sketches)
  - Gate C ACT 2.6 `hifi.html` **mandatory** while MCP cannot Flex/nest (connected MCP does not waive)
  - Gate D visual QA before done (export/render, read pixels, CRITIQUE)
- `@heyeddi-design` **v2.10.0** blocks craft/handoff when those gates fail (`craft.md` prerequisite 5, setup 3k, ANTI_PATTERNS, surface-completeness settings/suite rows)
- `@heyeddi` router points at the same bar
- `@heyeddi-handoff` **v1.4.1** prefers `hifi.html` for Implementation CSS; rejects text-wall briefs

**Process:** Taste PLAN → ACT (optional low-fi MCP + required `hifi.html`) → CRITIQUE on pixels → heyeddi-design records → handoff copies CSS from hi-fi / real Inspect, never from absolute geometry.

**Verify:** Re-read gates on next settings/suite design; refuse text-wall before handoff.

## 2026-11-04: HeyEddi Penpot MCP fork (Flex/Grid + nesting)

**Context:** Layout hard gates required `hifi.html` because `@zcubekr/penpot-mcp-server` only placed absolute frames/rects/text (always parented to the page root). Penpot's update-file API already supports `layout` / `layoutFlexDir` / `layoutItemHSizing` and `parentId` nesting.

**Decision:**
- New public repo [`HeyEddi-com/penpot-mcp-server`](https://github.com/HeyEddi-com/penpot-mcp-server) (`@heyeddi/penpot-mcp-server` **v1.1.0**): fork of zcube + `parentId` on create_*, `set_frame_layout`, `set_layout_item`, `reparent_shape`, layout fields on `update_shape`
- `@taste-penpot` **v1.5.0**: prefer HeyEddi MCP; Gate C HTML waived when Flex/nest is live; still reject text-walls + require visual QA
- Install until npm publish: `npx -y github:HeyEddi-com/penpot-mcp-server`
- Design pack **v1.2.7**

**Process:** Install HeyEddi MCP → create_frame with `layout: flex` → create_text/rect with `parentId` + Fit/Fill → export_shape → CRITIQUE. Upstream zcubekr alone still forces ACT 2.6.

**Notes:** npm publish needs org auth (`npm login` for `@heyeddi`). Local path `node …/dist/index.js` also works.

## 2026-11-06: Taste gates A-G (MCP Flex reality + design system first)

**Context:** Hi-fi Flex phones looked empty: API saved `layout: flex` / `parentId` while children stayed at `0,0`; `layoutItem*` on create often null; invented fonts (Sora/Nunito) missing in Penpot; `create_image` weaker than rect fills; `export_shape` hit Cloudflare; `audit_board` false-passed after hand coords. Fault was **both** MCP gaps and agent process.

**Decision:** Hub **v3.8.9**. Design pack **v1.2.9**.
- `@taste-penpot` **v1.6.0**: Gates E (design system + fonts), F (Flex reflow / `set_layout_item` / absolute 8px escape after one fail), G (page hygiene); Gate B/D tightened (0,0 ≠ Flex; PNG required; audit hint-only); `penpot-mcp.md` design-system-first order + known MCP limits table
- `@heyeddi-design` **v2.11.0**: craft prerequisite 5 / setup 3k / ANTI_PATTERNS sync to A-G
- `@heyeddi` **v3.4.1**: router points at design-system-first + gates A-G

**Process:** colours/typographies → boards → `set_layout_item` + read x/y → escape if 0,0 → export PNG → CRITIQUE. Never rebuild nested Flex; never ship on audit alone.

**Notes:** MCP Flex reflow / quieter audit / image paint remain server-side follow-ups; skills stop papering them over.

## 2026-11-07: Designer-thinking identity gate (3-5 options + .heyeddi docs)

**Context:** Agents skipped `@taste-penpot` identity gate while scaffolding (e.g. “Fraunces + teal while EPUB works”), admitting the design skill pipeline did not run.

**Decision:** Hub **v3.8.10**. Design pack **v1.2.10**.
- `@taste-penpot` **v1.7.0**: `references/identity-gate.md` Phase 0 (project / peers / follow-vs-unique) → write `.heyeddi/designs/<feature>/identity-thinking.md`; ask 2-3 clarifying questions when blocked; present **3-5** What/Why/How options → `identity-options.md`; stop for A-E. Scaffolding/MVP never waives the gate.
- `@heyeddi-design` **v2.12.0**: sync brief-language / shape / team / ANTI_PATTERNS; no craft while gate open.
- `@heyeddi` **v3.4.2**: router points at designer-thinking gate.
- Docs: `docs/design-excellence.md`, `docs/clarify-before-act.md`, `docs/heyeddi-folder.md`.

**Process:** Design talk → taste Phase 0 (document + ask) → 3-5 options → user pick → PLAN → ACT → heyeddi-design record → craft/handoff.

**Notes:** Dogfood after release: reinstall skills, then any “design X” without a pinned look must stop at options, not ship a default type pairing.

## 2026-11-07: Prose anti-slop is universal (no UI/book carve-out)

**Context:** Agents skipped `PROSE_ANTI_SLOP` on book manuscripts, claiming the gate was UI/product/`.heyeddi` only. Always-on wording and `verify_prose` defaults made that excuse easy.

**Decision:** Hub **v3.8.11**. Design pack **v1.2.11**.
- Canonical `docs/prose-anti-slop.md` (+ every `context/PROSE_ANTI_SLOP.md`): applies to **any prose the agent authors** (chat, books, docs, UI, PRs). Section 6 is examples, not an allowlist. Explicit bans on manuscript exemptions and substituting Cursor `deslop`.
- `@heyeddi` **v3.4.3** / always-on docs: behavioral always-on for all authored prose; `verify_prose --check` + `--glob` when non-default paths change.
- `@heyeddi-design` **v2.13.0**: setup 3i + `verify_prose.py` wording generalized; defaults still Vue/locale/`.heyeddi` so lit trees do not explode.

**Process:** Write clean → apply PROSE_ANTI_SLOP → run checker on defaults and `--glob` for other edited prose → never claim "not for books."

## 2026-11-07: PR review is line-level code review; respond handles self-review

**Context:** `@heyeddi-pr-review` was a product/docs/gate checklist writing `.heyeddi` reports. Agents did not leave GitHub inline comments. `@heyeddi-pr-respond` skipped threads authored by the responding account, breaking self-review → respond.

**Decision:** Hub **v3.8.12**.
- `@heyeddi-pr-review` **v2.0.0**: real code review (security/logic/related code); **not** lint/pre-commit; **not** `@pre-merge-gate`. Mandatory `post_inline_review` on exact lines (`<!-- heyeddi-pr-review -->`). Zero findings → APPROVE.
- `@heyeddi-pr-respond` **v2.4.0**: reply to unresolved review roots even when same GitHub user left them; skip only after a responder reply exists.
- Flow: **review → respond → pre-merge-gate**. `@heyeddi` **v3.4.4** pipelines/next-skill updated.

**Process:** Review posts inline findings → respond fixes/replies → pre-merge-gate for ship.

## 2026-11-07: pre-merge-gate v2 is the ship bar (--signoff)

**Context:** After review→respond, agents still needed a hard merge gate: CI green, unresolved threads closed, clean/pushed tree, Flutter analyze/test, prose on changed md, and no silent emergency skips.

**Decision:** Hub **v3.8.13**. `@pre-merge-gate` **v2.0.0**.
- Local smoke: omit `--signoff` / `--pr` (tests keep working with emergency skips as SKIP).
- Merge claim: `--signoff` (auto-detect PR) or `--pr <N>` → git-clean, git-pushed, `gh pr checks`, unresolved review threads, emergency skips FAIL, visual required when `.heyeddi/product.md` exists.
- Flutter: `dart analyze` / `flutter test` when `pubspec.yaml` present.
- `@heyeddi` **v3.4.5**: pipelines + next-skill prompt `--signoff`.

**Process:** `@heyeddi-pr-review` → `@heyeddi-pr-respond` → `@pre-merge-gate --signoff` → authorize merge. Exit 0 required before merge-ready claims.


## 2026-11-07: Always-on via AGENTS.md + Cursor alwaysApply (not skill bodies)

**Context:** Skill `ALWAYS-ON` descriptions are opt-in by relevance; agents skipped setup/engineering/prose/local-first gates.

**Decision:** Hub **v3.8.14**. `@heyeddi` **v3.4.6**.
- Thin every-chat checklist in project **`AGENTS.md`** (managed `<!-- heyeddi-always-on:* -->` block) + **`.cursor/rules/heyeddi-always-on.mdc`** (`alwaysApply: true`).
- Skills stay playbooks/scripts; auto-sync / `sync` / `ensure_always_on_agents.py` install and refresh the thin files.
- Do not paste full skill packages into AGENTS.md.

**Process:** Open Agent chat in a HeyEddi project → Cursor injects the rule/AGENTS block → agent runs the named skill/script when a gate fires.


## 2026-11-07: Always-on agents must test project fixes (not a skill)

**Context:** Agents in consumer projects fixed bugs / shipped code without adding tests. User clarified this is an **AGENTS.md / alwaysApply** gate, not a skills-hub TDD policy.

**Decision:** Hub **v3.8.15**. Always-on checklist item **Tests (this project)**: bug → locking test then fix; new behavior → focused test with the change; skip only docs/typos/unautomatable. Delivered only via `AGENTS.md` + `.cursor/rules/heyeddi-always-on.mdc` templates (no new skill).


## 2026-11-09: Frontend bugs: Playwright on local, then ask

**Context:** Reproduce-first was a one-line always-on rule. Frontend bugs were still fixed without a browser test, and agents had no order for local vs hosted apps.

**Decision:** Hub **v3.8.17**. Same gate, no new skill. `@heyeddi` **v3.4.10** `reference/reproduce-first.md`. A pure frontend bug is a Playwright test: project test login, navigate the flow, **local app first**. If local cannot reproduce, ask before a test env, and ask again before production. On any non-local environment: look and navigate only. No destructive action whatsoever. If the bug needs a write, stop and ask. Do not perform the write.

## 2026-11-08: @heyeddi hard gate: run ensure/sync before any chat

**Context:** Global skills install does not write project AGENTS.md. Agents could `@heyeddi` and answer without running a script, so always-on files never appeared.

**Decision:** Hub **v3.8.16**. `@heyeddi` **v3.4.8**. First action on every invoke: run `ensure_always_on_agents.py` or `sync.py`; confirm AGENTS.md + alwaysApply rule; **forbidden** chat-only. Then route as usual.


## 2026-11-12: Browser platform: Modern Web Guidance and Chrome DevTools MCP

**Context:** Frontend and design skills had no step to find outdated platform patterns in existing UI, and no way to check performance, memory, or reduced motion in a real browser.

**Decision:** Hub **v3.8.19**. `@heyeddi` **v3.4.11** `reference/browser-platform.md`, added as always-on gate 5. Frontend and design skills run Modern Web Guidance `legacy-scan` on the files they will touch, verify each hit, then fix from the guide. Chrome DevTools MCP is optional and local only, on a fresh profile, for traces, memory, and `prefers-reduced-motion`. Quasar, PrimeVue Aura, and Aura tokens stay the components. Playwright stays the screenshot and signed-in test tool. A missing install never blocks a design-only pass. `install-skills.sh --agent` installs for agents other than Cursor (default stays `cursor`).

## 2026-11-20: Cost gate: estimate what a change costs to run

**Context:** A few decisions about Firestore reads ran to over 30 million reads a day on a project with almost no users, and the bill passed 1,000 USD. Nothing in the pipeline priced a change before it shipped, and usage-based cost never shows up in Terraform.

**Decision:** Hub **v3.8.20**. `@engineering-excellence` **v1.2.0** adds `estimate_change_cost.py` as a third always-on gate. It reads the diff, prices cost drivers (Terraform resources, min instances, model calls, cron, CI runners, polling, Firestore reads per day), and checks the total against `.heyeddi/docs/engineering/budget.json`. Over budget, or over `firestore_reads_per_day_limit`, fails `--check`; the agent asks the user, and `--approved "<reason>"` writes an ADR. It warns when usage-based cost has no `google_billing_budget` alert in Terraform. It never calls a cloud or pricing API: `--terraform-plan-json` and `--infracost-json` validate infra. `@pre-merge-gate` gains a `cost-estimate` row; skipping it fails sign-off. The estimate depends on usage assumptions in `budget.json`, and a billing alert is the runtime backstop.

## 2026-11-23: One permission policy instead of per-skill ask rules

**Context:** Agents asked before every commit and push, asked before even looking at test or prod, needed the exact phrase "authorize merge" (copied into about 12 files), and could not touch staging. At the same time the local-first classifier allowed `psql $PROD_URL -c 'delete ...'`, `git push --force origin main`, and `gh release create`, because it keyed on the tool, not on the action or the environment. A missing `stack.json` key blocked all git work until the user sat through the setup interview.

**Decision:** Hub **v3.8.21**. `@heyeddi-local-first` **v1.1.0** adds `check_permission.py` (exit 0 allow, 2 ask once, 1 deny) and `permission_policy.py`. The policy is `agent.preset` (`cautious`, `balanced` default, `autonomous`) plus optional `agent.permissions` overrides in `.heyeddi/stack.json`. It covers commit, push, push to a protected branch, PR, merge, release or publish, and reads and writes on dev, staging, and prod. The env comes from `targets` in `stack.json`, else from names in the command; an unnamed remote write counts as prod. Hard limits no preset lifts: force push or delete on a protected branch, destructive statements on prod, `gh repo delete`, prod writes never better than `ask`. The Cursor shell hook uses the same gate and returns allow, ask, or deny. `@heyeddi-setup` **v1.3.0** drops `agent.commit` / `agent.push` from the required keys (still honored as legacy) and adds `write_setup.py --defaults`, so missing prefs are filled from the repo instead of stopping the task. `assert_no_merge.py` (`@heyeddi-ci-fails` **v1.2.0**, `@heyeddi-pr-respond` **v2.5.0**) honors `agent.permissions.merge`; "authorize merge" still approves under `ask`. `reproduce-first.md` lets agents look at test and prod when the policy allows reads.

## 2026-11-23: One working agreement; agents run requests to completion

**Context:** Since v3.8.14 the managed `AGENTS.md` block reaches every chat, and each release after it added a rule that ended in "ask the user": local repro (v3.8.17), report before editing (v3.8.19), cost yes (v3.8.20). The identity gate and brief confirmation stopped build requests too, and every pipeline skill ended by handing a "copy this Prompt" line back instead of running the next step. "Implement 3 features" turned into 3 to 6 stops. The same rules were restated in the template, `@heyeddi` SKILL, `reference/always-on.md`, and `docs/always-on-skills.md`, and drifted.

**Decision:** Hub **v3.8.21**. The managed block in `templates/always-on/AGENTS.section.md` is the only copy of the working agreement: autonomy, router, setup, permissions, tests, engineering, cost, browser platform, prose, ship. Other docs point at it. `@heyeddi` **v3.5.0** adds `reference/autonomy.md` (a build request approves the whole pipeline on a branch; the only pauses; one final summary: Cost, Done, Tests, Assumptions, Needs you, Next) and `reference/testing.md` (test first at the layers the change can break: unit, integration, component or Playwright; replaces `reproduce-first.md`). Cost never stops the work: over budget leads the final summary, and `@pre-merge-gate` blocks the merge until the user approves (`@engineering-excellence` **v1.3.0**, `summary_warning` in the estimate). The identity gate and brief confirmation stop only design requests; in a build request the agent picks the recommended option and records it (`@taste-penpot` **v1.8.0**, `@heyeddi-design` **v2.14.0**). A missing Penpot server, `gh` login, or hub update goes under **Needs you**. Pipeline skills chain the next skill while it is part of the request. `tests/test_coherence.py` fails on a new stop rule outside a short allowlist, a broken `@heyeddi` reference link, template drift, or a restated merge rule.

## 2026-11-23: pr-respond resolves fixed threads; the smoke run stops writing into fixtures

**Context:** On [PR #64](https://github.com/HeyEddi-com/heyeddi-skills/pull/64) the HeyEddi Reviewer would not review the fix commit while its thread stayed open, and `@heyeddi-pr-respond` only replied, so the thread had to be resolved by hand. Every run of `scripts/test-skills.py` wrote dated reports and rewrote workflow files under `fixtures/`, which then failed `assert_fixes_pushed` on unrelated work.

**Decision:** Hub **v3.8.21**. `@heyeddi-pr-respond` **v2.6.0**: `post_thread_replies.py` resolves a review thread right after a reply that starts with Fixed, Done, or Addressed posts (`resolveReviewThread`). Declines and partial fixes stay open for the reviewer; `--no-resolve` turns it off; a failed resolve is reported in `resolve_errors`, not as a failed reply. `scripts/test-skills.py` runs every tool against a temp copy of `fixtures/`; `tests/test_smoke_fixture_isolation.py` fails if a run changes the tracked fixtures.

## 2026-11-24: Timed work is event-driven; the plan gate warns on polling

**Context:** In November 2026 the HeyEddi CI Firestore database read 54M to 155M documents a day (about $30 to $90 a day) with little traffic. A drain job ran every minute and two lookups read every finished row. Cloud Monitoring for the 30 days to 2026-11-24 shows about 1 billion reads, around $610 at list price, almost all of it on Nov 4 to 5 and Nov 10 to 17. After the fix, reads are about 1M a day. The budget gate covered scale to zero and polling cost, but not the reliability side: queries that grow with history, and what catches a lost event.

**Decision:** Hub **v3.8.23**. `@engineering-excellence` **v1.4.0** adds `reference/event-driven-work.md`: a wake-up at each due time (Cloud Tasks, named for dedupe), failures as events, live rows only with limits and TTL, one bounded backstop every 5 to 15 minutes, scale to zero, check the bill after the change. `check_engineering_plan.py` warns (Reliability) when a plan polls for work and names no event path, and its checklist points at the doc. The cost-gate worktree draft from 2026-11-11 is dropped; its rules live here.

## 2026-11-25: Sessions own worktrees; everything else is read-only

**Context:** On one machine several agent sessions run at once, each in its own worktree off a shared repository. Worktree and branch names describe the task, not the session, so after a summary an agent could not tell its own work from another session's: it misread which build was live, listed other sessions' worktrees as its own, and pushed a merge commit under a wrong author. That author came from a test that, run inside a pre-push hook, inherited `GIT_DIR` and wrote `user.name test` into the real repository's config; 113 commits on HeyEddi CI main carry it.

**Decision:** Hub **v3.8.24**. `@heyeddi` **v3.5.0** adds `scripts/session_worktree.py` and `reference/session-worktrees.md`. A JSON marker in each worktree's git directory (never tracked, no `.gitignore` needed) names the owner session, contributors, task, PR, and handoffs. Owners do anything; contributors commit and push; unlisted sessions only read. Ownership moves by the owner or with the user's approval. The always-on block gains item 4, **Sessions and worktrees**. Tests that build fixture repos strip `GIT_*` from the environment.

## 2026-11-26: Finish the request; never report leftovers

**Context:** Agents ended runs with lists of work they had not done, or skipped work because a doc did not mention it. The autonomy rules banned ending a turn for status but never required the request to be finished.

**Decision:** Hub **v3.8.25**, CI pack **v1.4.9**. The always-on block gains **Finish it**, `reference/autonomy.md` gains "Finish before you report", and "most conservative reading" is replaced by the reading that delivers a complete working feature.

## 2026-11-26: Skill changes fail CI without a version bump

**Context:** PR #71 changed skills and merged with the hub version unchanged, so the Release workflow passed and published nothing.

**Decision:** Hub **v3.8.26**. `tests/test_version_bump.py` fails when `skills/` or `packs/` differ from the released tag and the hub, skill manifest, or pack version is not bumped. CI checks out full history for the tags.

## 2026-11-26: Legacy `agent.commit` / `agent.push` no longer block agents

**Context:** Repos set up earlier still carried `"commit": "ask", "push": "ask"`, which overrode the `balanced` preset. An agent stopped to ask before committing and pushing a PR branch in `heyeddi-infra`. The project scaffold still wrote those keys.

**Decision:** Hub **v3.8.27**, CI pack **v1.4.10**. The gate ignores both keys; asking needs `agent.preset: cautious` or `agent.permissions`. Under `balanced`, merges below the production branch are automatic once the pre-merge gate passes; production merges and pushes always ask, under every preset. `reference/autonomy.md` says an allowed check is the agent's to run and a missing dependency is the agent's to add and install. Agents stay out of sibling folders, and `session_worktree.py claim` now refuses another session's worktree without `--user-approved` (before, any session could join and then commit and push). Only the owner writes; `worktree_guard.py` enforces it as a Claude Code hook, and `finish_guard.py` stops a turn from ending on a wait for "go". Doable backlog items get done, not listed.

## 2026-11-26: Audit of every skill for stops and contradictions

**Context:** The owner wants agents to run to completion, above all once specs and a backlog exist. Four audits found that nothing drove the backlog, pipeline skills could not be self-invoked, a declined review thread deadlocked the merge gate, and several gates denied ordinary commands.

**Decision:** `heyeddi-product/scripts/backlog.py` drives the backlog loop. The gate, permission, worktree and finish hooks, scaffolds and type bridges were fixed with tests (`tests/test_audit_*.py`). Rerun `worktree_guard.py --install` to refresh installed hooks.

## 2026-11-26: Backlog and documents have a provider per repository

**Context:** The backlog is local for now and may move to a task or project manager over MCP. Documents may move elsewhere too.

**Decision:** `.heyeddi/stack.json` holds `backlog.provider` (`local`, `mcp`) and `docs.provider` (`repo`, `mcp`, `external`); reasons go to `decisions.md`. No MCP server is wired yet: the script prints the operation for the agent to run.

## 2026-11-27: Context recall, from a look at claude-mem

**Context:** Projects wrote decisions into `.heyeddi/` and little made an agent read them back. claude-mem reads back well, but stores memory outside the repo and calls a model to record tool use.

**Decision:** Hub **v3.8.28**, CI pack **v1.4.11**. Borrow the read side only: `context_index.py` (index first, entry on demand), a `SessionStart` hook, typed entries (`gotcha`, `how-it-works`), and a credential check in `append_decision.py` and the merge gate. No database, daemon, or automatic capture. Recall by file was left out.

## 2027-01-02: Production changes warn and ask, they are not refused

**Context:** `balanced` denied every production write and `--approved` could not lift it, so remote-control sessions stopped at the deploy. The same gate let `vercel --prod`, `fly deploy`, `gh workflow run deploy-prod.yml` and `gcloud run services update-traffic` run with no question.

**Decision:** Hub **v3.40.0**, `@heyeddi-local-first` **v1.3.0**. Production writes, deletions and protected-branch force pushes ask under every preset with consequences, an undo and an `approval_id` tied to the exact command. Deploy tools, deploying workflows and package scripts are classified. Cursor's MCP hook follows the same policy. Still refused: deleting a repository, or a whole production database, project or environment.
