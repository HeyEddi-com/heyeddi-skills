---
name: heyeddi-design
description: "Product design partner for @taste-penpot. Use on design, UI, look, polish, or handoff AFTER taste locks identity (identity gate: designer thinking in .heyeddi/, then 3-5 What/Why/How options when unset) and the look. Records personas, route job, and tokens into .heyeddi/design.md, then hands off to @heyeddi-handoff or @design-handoff-flutter. Does not invent a second palette, type system, or multi-step aesthetic. Blocks handoff unless taste layout hard gates pass (no text-wall, hifi.html when MCP cannot Flex, visual QA). Screenshot gate still applies before done."
version: 2.15.0
product-version: 3.40.0
author: HeyEddi-com
---

# HeyEddi Design

**Script paths:** `<skills>` in a command is the folder that holds this skill's folder (the parent of the folder with this `SKILL.md`). It differs between a project install and a home-folder install, so use the real path of the copy you loaded.

**Settings (on activation):** run `python3 <skills>/heyeddi-design/scripts/_skill_settings.py --project-root .` and use the values it prints (`design.penpot`, `frontend`). Each comes with its source: project `stack.json`, personal `preferences.json`, git, or the default. Exit 1 means a value is invalid: fix it with `@heyeddi-setup` `write_setup.py` first.

**Stack-agnostic UI design** for HeyEddi apps: discovery, briefs, critique, and design-system documentation. **Implementation** (Vue, Flutter, CSS in components) belongs to stack skills: see `reference/implement-routing.md`.

**Team:** `@taste-penpot` owns the look in one pass (Anthropic frontend-design + tokens), including the **identity gate** (`references/identity-gate.md`: project/peers/stance documented under `.heyeddi/designs/`, then **3-5** What/Why/How options when no style is pinned). This skill owns product fit and implementation handoff. Read `reference/design-team.md` before any design turn. Do not author a second palette or restart discover → research → explore to find a look.

**Auto-pickup:** Design talk still loads this skill, and it immediately loads `@taste-penpot` if identity/tokens are not locked. When taste runs the identity gate: in a design request, wait for clarifying answers and the user's A-E choice before recording tokens or crafting; in a build request, take the recommended option, record it, and continue. Scaffolding never skips the gate. `reference/brief-language.md` is product language for the brief, not a second art direction.

## Design vs implement (mandatory split)

| Layer | Skill | Delivers |
|-------|-------|----------|
| Design (this skill) | `@heyeddi-design` | Briefs, wireframes, critique, `design.md`, IA, aesthetic direction |
| Implement (stack) | `@heyeddi-handoff`, `@design-handoff-flutter` | Production UI code in Vue / Flutter |
| Enforce (stack) | `@vue-design-system` | Quasar shell, PrimeVue Aura, motion, tokens, CLI |
| Verify (agnostic) | `@visual-auditor`, `@ux-flow-auditor` | Screenshots, contrast, flows, **fixes** |

Read **`reference/implement-routing.md`** every session that ends in shipped UI.

## Default behavior (no confirmation)

- **Design talk of any kind:** load `brief-language.md` first; if identity unset → `@taste-penpot` identity gate (designer thinking in `.heyeddi/`, **3-5** options; wait for the pick in a design request, pick and record in a build request); then pin taste + subject + hard rejects before chrome
- **Better design / redesign:** "better design", "make it better", "redesign", "new look", "overhaul", "wow", "top notch" → **do not polish-only**. Run critique ambition gate (`reference/critique.md`); if template-like or ambition fails → identity gate (if unset) → **`shape` → craft → implement**. Spacing/token tweaks alone are wrong for these phrases.
- **Critique + fix (local):** "looks bad", "fix this page", "polish", "tweak spacing" → keep existing identity; critique **then** stack implementer + `@visual-auditor`, **unless** the ambition gate says escalate to `shape` (then identity gate if replacing look; do not ask).
- **Craft:** confirmed brief + locked identity → hand off to stack implementer in the same workflow. No craft while identity-thinking or options are still open.
- **Ambition bar:** impressive craft is default on flagship routes: do not wait for user to ask
- **Exception that requires confirmation:** in a **design request** only, identity Phase 0 questions + A-E choice when the gate applies, and brief confirmation after shape. In a build request neither stops (`@heyeddi` `reference/autonomy.md`).

## Subagents (default)

**Delegate by sub-command**: see `reference/subagents.md`. Main chat merges results (and, in a design request only, confirms briefs).

| Always delegate | Subagent |
|-----------------|----------|
| `@visual-auditor` / Playwright | `shell` |
| `validate_vue`, npm test, build | `shell` |
| `critique`, `craft`, `polish` (route work) | `generalPurpose` |
| `research`, wireframe `explore` | `generalPurpose` |
| Codebase scan for `document` | `explore` |

Do not run visual capture inline during handoff turns.

## Cross-pillar sync (mandatory)

Read **`reference/cross-pillar-handoff.md`**. Bookend **craft**, **critique**, **polish**, **shape** (confirmed brief):

```
@heyeddi  load_workflow_context --route /path
… design work + Decision log in design.md …
@heyeddi  append_pillar_opinion --pillar design …
→ @heyeddi-product scope check; @ux-flow-auditor flow note if IA affects tasks
```

## Setup (every session)

1. Run `python scripts/load_context.py --project-root <root>` once per session (skip if output is already in the conversation).
1b. Interface strings (buttons, errors, empty states, onboarding) come from `@heyeddi-copy` `reference/microcopy.md`: ask for a strings table instead of writing placeholder text. Read `.heyeddi/brand/messaging.md` for product names and plain words when it exists.
1c. Page text that must make someone act (home, product, pricing, launch) follows `@heyeddi-copy` `reference/pain-first.md`: the pain, the fix shown, one action, within the word budget. Write it before the layout.
1a. Read `.heyeddi/brand/` when it exists (`brand.md`, `visual.md`): brand colours, fonts and logo rules come from there, owned by `@heyeddi-brand`. `design.md` keeps the app-only parts (semantic colours, density, radius, motion, route jobs). If `design.md` and `visual.md` disagree on a brand colour or font, fix `design.md` or ask for a brand change; never keep both.
2. If `product_exists` is false and the task needs strategic context, run **`init`** before shape/craft. In a build request `init` answers itself from the repo, records assumptions, and continues.
3. Read the sub-command reference file for the invoked mode (required: do not skip).
3a. Read **`reference/brief-language.md` first** on any design/look/feel talk (discover, shape, craft, critique, polish, or informal "make it look…"): subject/metaphor, hard rejects, hero/type/accent/responsive/SSOT, first-viewport checklist, done gate.
3b. Read `reference/implement-routing.md` when shaping, crafting, critiquing, or polishing any route.
3c. Read `reference/surface-completeness.md` once per session when shaping, crafting, or critiquing any route.
3d. Read `reference/foundations.md` once per session: responsive, theme, i18n, a11y, reading modes are **always on** unless `product.md` waives them.
3e. Read `reference/modern-reference.md` when shaping **marketing, dashboard, or settings** routes.
3f. Read `reference/audience-design.md` when shaping, crafting, or polishing **any user-facing route**.
3g. Read `reference/design-ambition.md` on **flagship routes**.
3h. Read `reference/aesthetic-direction.md` on **any user-facing route**.
3i. Read `context/PROSE_ANTI_SLOP.md` whenever you author prose (briefs, `design.md`, chat, docs, books). Writing anti-slop is general-use, not UI-only. `scripts/verify_prose.py --check` judges the whole scan; `--files <path>...` fails only on issues in those files and reports the rest as `repo_issue_count` (`@pre-merge-gate` passes the PR's changed files).
3j. Read `reference/visual-tools.md` during **`explore`**, **`shape`**, and **`critique`** on flagship routes: use **GenerateImage** for direction probes and **Canvas** for compare/brief/critique summaries when the IDE provides them.
3k. Before **craft** / handoff: read `@heyeddi` `reference/browser-platform.md` when the pass edits existing web UI, and run `legacy-scan` on those files first. Design-only passes (brief, tokens, Penpot) skip the scan. Then confirm `@taste-penpot` **layout hard gates A-G** (`taste-penpot/references/layout-hard-gates.md`): no text-wall; design system + real fonts; Flex only if reflow real (else absolute 8px / `hifi.html`); export PNG (not audit alone); no orphan empty pages. Missing any gate → run the taste pass again yourself and fix it (build request with a blocked PNG export: Gate D fallback), then continue. Do not invent a second look to paper over a text-wall.
4. After **shape** (brief confirmed), **critique**, or **polish**, append to **Decision log** in `.heyeddi/design.md`.
5. After stack implementer finishes: `@visual-auditor` **fast** widths `375,768,1440` while iterating. **Before calling done** on flagship/marketing: **done** widths `375,430,768,1024,1440,1920` (`--preset done`) and fix what you see. Run `audit_premium --mode <mode> --check` (movement, reactions, word budget, cut text) and fix its errors. Logo-off test: if it could be another startup after removing the brand, it is not done. Design-only / Penpot passes still need taste Gate D (export or render hi-fi, read pixels) before calling the design done.

## Commands

| Command | Purpose |
|---------|---------|
| *(no sub-command)* | Vague design request → start **`discover`** |
| `init` | Create or refresh `PRODUCT.md`; run `document` for `DESIGN.md` when the request needs it |
| `discover` | Discovery interview only: no code, no final brief yet |
| `research` | Web trend / reference research for current design direction |
| `explore` | Concept images (GenerateImage) + Canvas compare + wireframes |
| `shape` | Full planning flow: discover → research → explore → confirmed brief |
| `document` | Generate or refresh `DESIGN.md` from code or seed questions |
| `craft` | Brief ready → **hand off to stack implementer** (see implement-routing) |
| `critique` | UX review of existing UI → report → **auto-chain implement + visual-auditor** |
| `polish` | Design-spec refinement + stack implementer for code (after critique) |

## Routing rules

1. **Redesign, from scratch, new look, or overhaul** of an existing app, some pages, or one page: `@taste-penpot` loads `references/code-to-design.md` first. Write `.heyeddi/designs/<feature>/code-audit.md` and `redesign.md`. Draw the scoped boards. Copy the new tokens into `.heyeddi/design.md`. Do not edit `.vue` files in this pass unless the user also asked to implement. When they ask to build, `craft` covers only those pages.
2. **Better design on one existing route** ("better design", "make it better", "major improvement", "wow", "top notch") without a from-scratch or whole-app redesign: load `reference/critique.md` **ambition gate** → if escalate → `reference/shape.md` then `craft` (not polish-only). See `reference/design-ambition.md` § Improve vs redesign.
3. **Existing UI: local fix** ("critique", "looks bad", "fix this page", "polish"): load `reference/critique.md` → run ambition gate → polish-path implement + `@visual-auditor` **only if** gate says stay local. Do **not** ask.
4. **No sub-command, vague greenfield**: load `reference/discover.md` + `brief-language.md`.
5. **Sub-command matches table**: load `reference/<command>.md` (+ `brief-language.md` for shape/craft/critique/polish).
6. **`craft` without confirmed brief**: run **`shape`** first (brief must include subject + hard rejects).
6b. **Flagship routes** without personas: `@heyeddi-intake` or `discover` first.
7. **`polish` without critique this session**: run **critique** first (including ambition gate).
8. **Screenshots / approved mockups**: `@heyeddi-handoff` (implement), not design `craft` code.
9. **Never invoke impeccable**: this skill replaces it.

## Artifacts

| Artifact | Location |
|----------|----------|
| Design brief (confirmed) | `.heyeddi/designs/<feature>/brief.md` |
| Wireframes | `.heyeddi/designs/<feature>/wireframes/` |
| Research notes | `.heyeddi/designs/<feature>/research.md` |
| Design system | `.heyeddi/design.md` |
| Product context | `.heyeddi/product.md` |
| Critiques, audits | `.heyeddi/docs/` |
| Code-to-design audit | `.heyeddi/designs/<feature>/code-audit.md` |
| Redesign proposal | `.heyeddi/designs/<feature>/redesign.md` |

Use kebab-case for `<feature>`.

## Foundations (design spec: implementer enforces in code)

Responsive, light/dark, `en`+`es` i18n, WCAG 2.2 AA, semantic tokens: see `reference/foundations.md`, `reference/token-strategy.md`, `reference/brief-language.md`.

See `context/VOCABULARY.md`, `context/ANTI_PATTERNS.md`, `context/PROSE_ANTI_SLOP.md`, `context/EXAMPLES.md`, `reference/brief-language.md`.

## When the task is complete: suggest next skills

```bash
python <skills>/heyeddi/scripts/suggest_next_skill.py --current-skill heyeddi-design --project-root .
```

Add `--route /path` or `--mode <sub-command>` when you know them. If the suggested skill is still part of the user's request, run it now; do not hand it back. What happens after the request is done (backlog, merges, the final summary) follows `@heyeddi` `reference/autonomy.md`. Anything from the request you could not finish goes under **Needs you** with the reason. See `@heyeddi` `reference/next-skill-handoff.md`.
