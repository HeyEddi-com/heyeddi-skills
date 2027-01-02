---
name: heyeddi
description: "ALWAYS-ON router named @heyeddi. On every invoke: first run ensure_always_on_agents (or sync) so project AGENTS.md + Cursor alwaysApply gates exist: never chat-only. Then discover skills, sync .heyeddi/, and route. Design talk goes to @taste-penpot first then @heyeddi-design. Vue UI follows @vue-design-system. @heyeddi-orchestrator is a deprecated alias. Use at every session start, on ambiguous tasks, when connecting product, UX, and design, and for 'heyeddi init', 'initialize', 'start', 'setup' or 'configure' of a project."
version: 3.16.8
product-version: 3.41.0
author: HeyEddi-com
---

# HeyEddi

**Script paths:** `<skills>` in a command is the folder that holds this skill's folder (the parent of the folder with this `SKILL.md`). It differs between a project install and a home-folder install, so use the real path of the copy you loaded.

**Settings (on activation):** run `python3 <skills>/heyeddi/scripts/_skill_settings.py --project-root .` and use the values it prints (`git.default_branch`, `git.pr_base`, `git.worktrees`, `git.worktree_root`, `frontend`, `communication.mode`, `project`, `skills`, `environments`, `deploy`, `testing`, `connectors`, `tools`, `data`). Each comes with its source: project `stack.json`, personal `preferences.json`, git, or the default. Exit 1 means a value is invalid: fix it with `@heyeddi-setup` `write_setup.py` first.

**The router.** Invoke `@heyeddi`. `@heyeddi-orchestrator` is a deprecated alias for this skill.

Routes work to the right `@skill`, refreshes `.heyeddi/`, installs **thin always-on** `AGENTS.md` + `.cursor/rules/heyeddi-always-on.mdc`, and **keeps product, UX, and design pillars in sync**.

**Every-chat policy** is delivered via those agent/rule files (not by pasting full skill bodies). This skill remains the router + sync playbook. See `reference/always-on.md` and hub `docs/always-on-skills.md`.

## Hard gate (first action, no exceptions)

When this skill is invoked (`@heyeddi`, session start, or “what should we run”), **before** answering, routing, or reading other skills:

1. Run **one** of these (project root = the workspace you are in):

   ```bash
   python <skills>/heyeddi/scripts/ensure_always_on_agents.py --project-root .
   # preferred when index/workflow may also be stale:
   python <skills>/heyeddi/scripts/sync.py --project-root .
   ```

   Fallbacks if skills live under Cursor: `~/.agents/skills/heyeddi/scripts/…` or `.cursor/skills/heyeddi/scripts/…`.

2. Confirm `AGENTS.md` and `.cursor/rules/heyeddi-always-on.mdc` exist (or `--check` passes).
3. **Only then** continue: `verify_setup`, `suggest_skills` / `load_catalog`, routing, design, etc.

**Forbidden:** Chat-only `@heyeddi` (explaining the skill, listing gates, or routing) without running a script that writes/verifies always-on files. Attaching the skill is not enough: a script must run.

## When to use

- **Every session start** on a HeyEddi project (`.heyeddi/` present or greenfield app request)
- User asks "what skills do we have?" or "which skill should handle this?"
- Before a multi-step pipeline (intake → scaffold → design → handoff → QA)
- **Design / look / polish:** `@taste-penpot` first. If no style/identity is pinned and this is not a refine of an existing `design.md` system, taste runs the **identity gate** (`references/identity-gate.md`): designer thinking (project, peers, follow vs unique) written under `.heyeddi/designs/`, clarifying questions when needed, then **3-5** What/Why/How options. In a design request it waits for the user's pick. In a build request it picks the recommended option, records why, and keeps going (`reference/autonomy.md`). Then one pass for tokens. Prefer `@heyeddi/penpot-mcp-server`: **design system first** (colours/type/fonts), then boards; Flex only if reflow is real (else absolute 8px); PNG Gate D required (`taste-penpot/references/layout-hard-gates.md` A-G). Every design also ships a moving `hifi.html`, premium by default (`taste-penpot/references/premium-finish.md`), with short copy that starts from the reader's pain (`@heyeddi-copy` `reference/pain-first.md`). Then `@heyeddi-design` records product context and **blocks handoff** on text-walls / empty phones / missing PNG. Vue implementation follows `@vue-design-system`. Do not let `@heyeddi-design` invent a second look. Never use unscoped `penpot-mcp-server` or `@penpot/mcp`.
- **Brand, logo, poster, social image, carousel, cover, print, "is this on brand":** `@heyeddi-brand` (the in-house designer). It owns `.heyeddi/brand/` and asks for missing brand facts. It makes pieces through `@heyeddi-images` and `@heyeddi-video`. App screens still go to `@taste-penpot` first; an approved brand counts as a pinned identity there, so the gate does not reopen it.
- **Website copy, product pages, headlines, UI strings, release notes, email, captions, video scripts, "this is confusing", "explain this better":** `@heyeddi-copy` (the in-house copywriter). It owns `.heyeddi/brand/messaging.md` (plain words, product names, proof bank), writes for a stranger, and hands message order and strings to `@heyeddi-brand`, `@heyeddi-images`, `@heyeddi-video` and the UI skills. It never edits a live page.
- **Redesign / from scratch:** `@taste-penpot` loads `references/code-to-design.md`, then the **identity gate** (unless the user pinned the new identity). Scope is the whole app, the named pages, or one page. The pass writes the audit and the proposal. It does not edit Vue until the user asks to build (the request was for a design, not code).
- **Any time one pillar runs**: bookend with `load_workflow_context` / `append_pillar_opinion`
- After `@heyeddi-intake`: follow `skill-routing.json` downstream

## Always-on siblings (every chat)

After routing, the working agreement is the managed `AGENTS.md` block (`templates/always-on/AGENTS.section.md`): autonomy, setup, sessions and worktrees, permissions, tests, engineering, cost, browser platform, prose, ship. Enforce it as written. Do not restate it in a skill. The gates it names: `@heyeddi-setup` `verify_setup`, `@heyeddi-local-first` `check_permission`, `@engineering-excellence` `check_engineering_plan` before code and `audit_engineering` plus `estimate_change_cost` after, `verify_prose`, `@pre-merge-gate --signoff`. Detail lives in `reference/autonomy.md` (run to completion, the only pauses, final summary) and `reference/testing.md` (test first, relevant layers). Host surfaces: `reference/host-surfaces.md`.

## Choosing a research tool or outside skill

When a request needs a tool or skill that is not a HeyEddi skill (competitor ads, market voice, video data, SEO data, OCR, price history), run `skill_packages.py tools --job <job> --md` before you pick. The catalog holds what each one is, what it costs, where to get it and when to use it. `stack.json` `tools` holds its state in this project. Use the first `ready` or `installed` tool. A tool in `not-signed-up` goes under Needs you with its link, and you use the next free one meanwhile. A paid tool or a key you do not have is never started without a yes. Env vars are reported `set` or `unset`, never read.

## Packages, other people's skills, and the project profile

The hub ships as packages (`core` is always on; `product`, `design`, `vue-ui`, `web-engineering`, `flutter`, `review`, `ci`, `ops`, `gtm`, `video` are chosen per project). At session start, and when the user asks what to install or why two skills seem to fight:

```bash
python <skills>/heyeddi/scripts/skill_packages.py recommend --md   # packages to add, overlaps, stack.json proposal
python <skills>/heyeddi/scripts/skill_packages.py overlaps --md    # who does the same job, who wins, why
python <skills>/heyeddi/scripts/skill_packages.py suggest --md     # other publishers' plugins to install next to HeyEddi (not bundled)
python <skills>/heyeddi/scripts/skill_packages.py tools --job <job> --md  # research tools and third-party skills for one job: what, cost, where to get, state here, the best pick (reference/tools.json + stack.json `tools`)
python <skills>/heyeddi/scripts/skill_packages.py connectors --md  # which business apps are configured; skills use them when connected (reference/connected-apps.md)
python <skills>/heyeddi/scripts/skill_packages.py check            # deploy / testing / environments sanity
python <skills>/heyeddi/scripts/skill_packages.py apply --write    # save proposals for keys not set yet
```

Follow `reference/skill-packages.md`. A skill from another author keeps working; where it does the same job as a HeyEddi skill, the winner is `skills.prefer`, then the always-on HeyEddi skill, then `skills.overlap_policy`. A skill listed in `skills.disabled` is never routed to. Where `stack.json` has `environments`, `deploy` and `testing`, use them: they say where code runs, how it gets there, who approves it, and which test layers run against which environment (`reference/testing.md`). Nothing here installs or deletes a skill: print the install command and let the user run it.

## Automatic `.heyeddi/` + always-on upkeep

**On `@heyeddi` itself:** use the **Hard gate** above (must run `ensure_always_on_agents` or `sync` first).

**Other HeyEddi skill tool calls** still auto-sync first:

1. **Ensures** `.heyeddi/` and refreshes `.heyeddi/skills-index.{json,md}` when missing
2. **Installs/updates** project `AGENTS.md` (managed block) and `.cursor/rules/heyeddi-always-on.mdc` (`alwaysApply: true`)

Reinstall skills (`npx skills add`) and keep working: the next tool that resolves the project root updates `.heyeddi/` + always-on files. That does **not** excuse skipping the Hard gate when the user invoked `@heyeddi` alone.

```bash
python <skills>/heyeddi/scripts/ensure_always_on_agents.py --project-root .
python <skills>/heyeddi/scripts/ensure_always_on_agents.py --project-root . --check
python <skills>/heyeddi/scripts/sync.py --project-root .
```

## Cross-pillar sync (mandatory for product · UX · design)

Read **`reference/cross-pillar-workflow.md`**.

```
init_workflow_sync                    (once per project)
load_workflow_context --route /path   (start of pillar session)
… @heyeddi-product | @ux-flow-auditor | @heyeddi-design work …
append_pillar_opinion --pillar …      (end: triggers sibling opinions)
```

## Skill discovery pipeline

```
load_catalog / suggest_skills   → auto-sync runs first
read one SKILL.md               → follow that skill's pipeline
```

If `.heyeddi/docs/intake/skill-routing.json` exists, **follow route order**.

## Init: set a project up

On `heyeddi init`, "initialize", "start", "setup" or "configure" (or when `.heyeddi/stack.json` has no `skills`, `connectors` or `data`), run one command. It does nine steps in a fixed order and reports each one: workspace, setup, skills, project, apps, data, save, docs, verify. The docs step creates the docs this project has an owner for (never overwriting) and writes `.heyeddi/docs/README.md`: which skill owns each doc, when it must change, and which data it holds.

```bash
python <skills>/heyeddi/scripts/heyeddi_init.py --project-root . --md --dry-run   # look first
python <skills>/heyeddi/scripts/heyeddi_init.py --project-root . --md             # then write
```

Before it runs, look in your own tool list for names that start with `mcp__` and match an app kind in `reference/connectors.json` (Gmail, a CRM, analytics, billing). Apps connected through a chat product are in no config file. Pass each one you find as `--connected KIND=APP`, for example `--connected crm=hubspot --connected email=gmail`. A server that needs a sign-in is not connected.

It saves only keys that are not set yet, so it is safe to run again. Apps start at `read` access and every write goes to the repo. To let a skill draft or write in an app, the user raises `connectors.<kind>.access` in `stack.json`, then you run it with `--redo-data`. Detail: `reference/init.md`.

### Keeping docs current

Every doc in `.heyeddi/docs/README.md` has an owner skill. After you run an owner skill, update its docs in the same change. Before you finish, run `docs_sync.py check`: fix what it lists as `drift`, `stubs` or `index.problems`, fill what `index.gaps` lists from the real code, and look at `maybe_stale`. After `skills.packages`, `connectors` or `data` change, run `docs_sync.py sync`. `pre-merge-gate` runs the same check. No doc is created empty: a doc that starts with `<!-- heyeddi:stub -->`, or is a generic file from an older version, is reported as a stub. Write it or delete it. How to run, test and find things lives in `stack.json` (`commands`, `testing`, `map`), which the session start prints.

## Tools

| Script | Purpose |
|--------|---------|
| *(auto)* | Every tool: `.heyeddi/` + always-on AGENTS/rule when missing/stale |
| `sync.py` | Optional full sync + workflow scaffold + always-on files |
| `ensure_always_on_agents.py` | Install/update `AGENTS.md` + Cursor alwaysApply rule |
| `write_skills_index.py` | Scan → `.heyeddi/skills-index.*` |
| `load_catalog.py` | Read cached index |
| `context_index.py` | One line per entry in `decisions.md` and the design Decision log; `--query`, `--type`, `--check` for secrets, `--hook` at session start (`reference/context-recall.md`) |
| `suggest_skills.py` | Rank skills for a prompt |
| `suggest_next_skill.py` | Next @skill + command after any skill finishes |
| `init_workflow_sync.py` | Scaffold `.heyeddi/docs/workflow/` |
| `load_workflow_context.py` | Sibling opinions + checklist for route |
| `append_pillar_opinion.py` | Log opinion; request UX/design/product response |
| `bounded_run.py` | Run a long command (tests, audit, gate, render) with a deadline; returns passed, failed, or timeout with the output tail (`reference/bounded-waits.md`) |
| `heyeddi_init.py` | `heyeddi init`: workspace, setup, skills, project, apps, data routes, save, docs, verify (`reference/init.md`) |
| `docs_sync.py` | `sync` writes the docs map and its instructions (it creates no doc); `check` lists out-of-step, generic or empty, and maybe-stale docs, plus `stack.json` index problems and gaps; `map` prints the map (`reference/init.md`) |
| `skill_packages.py` | Choose research tools by job (`tools --job`), scan every installed skill (any author), find overlaps and duplicates, recommend packages and `stack.json` blocks, check deploy/testing settings, suggest other publishers' plugins, list configured business apps, session brief (`reference/skill-packages.md`) |
| `session_worktree.py` | Mark which session owns a worktree; gate commit, merge, and delete by role (`reference/session-worktrees.md`) |
| `install_antigravity_plugin.py` | Install or check the global Antigravity plugin (`~/.gemini/config/plugins/heyeddi-global/`) with always-on rules and all 6 lifecycle hook adapters |

## When the task is complete: suggest next skills

```bash
python <skills>/heyeddi/scripts/suggest_next_skill.py --current-skill heyeddi --project-root .
```

Add `--route /path` or `--mode <sub-command>` when you know them. If the suggested skill is still part of the user's request, run it now; do not hand it back. What happens after the request is done (backlog, merges, the final summary) follows `@heyeddi` `reference/autonomy.md`. Anything from the request you could not finish goes under **Needs you** with the reason. See `@heyeddi` `reference/next-skill-handoff.md`.

## Related

- `@heyeddi-product` · `@ux-flow-auditor` · `@heyeddi-design`: three pillars
- `@heyeddi-setup`: always-on prefs hard gate (`verify_setup --check`)
- `@engineering-excellence`: always-on plan + change gates
- `reference/autonomy.md`: run the request to completion; the only pauses; one final summary
- `reference/context-recall.md`: read the project's decisions and gotchas back; record new ones
- `reference/testing.md`: test first at the layers the change can break; hosted environments: cheap reads run, costly reads ask, writes gated; `testing` and `environments` in `stack.json` name the commands and the environments
- `reference/skill-packages.md`: packages, overlaps, `skills.*` and `deploy.*` in `stack.json`, what the recommender may and may not do
- `reference/bounded-waits.md`: every wait has a deadline; PR check watchers run under `timeout`, retries stop after 3, and a timeout goes under Needs you
- `reference/session-worktrees.md`: act only on worktrees your session owns; the session marker and its roles
- `reference/browser-platform.md`: frontend and design skills load Modern Web Guidance (`legacy-scan` finds problems) and Chrome DevTools for agents. Quasar and PrimeVue stay the components. Playwright stays the screenshot tool. Localhost only.
- `@heyeddi-intake`: upstream intake
- `reference/host-surfaces.md`: prefer host plan/data/visual tools; portable degrade
- `reference/next-skill-handoff.md`: next-skill block when a pipeline task completes
- `docs/cross-pillar-workflow.md`: hub summary
- `docs/always-on-skills.md`: hub always-on policy
