---
name: visual-auditor
description: "ALWAYS use after design/implement for screenshot QA: capture, contrast, fix, document. Mandatory after handoff. Fast widths 375/768/1440; before flagship done use --preset done (375/430/768/1024/1440/1920). Auto-fix: never report-only unless user says audit-only. Edges must read on the plane."
version: 3.5.0
product-version: 3.42.0
author: HeyEddi-com
---

# Visual Auditor

**Script paths:** `<skills>` in a command is the folder that holds this skill's folder (the parent of the folder with this `SKILL.md`). It differs between a project install and a home-folder install, so use the real path of the copy you loaded.

**Settings (on activation):** run `python3 <skills>/visual-auditor/scripts/_skill_settings.py --project-root .` and use the values it prints (`frontend`, `web_port`). Each comes with its source: project `stack.json`, personal `preferences.json`, git, or the default. Exit 1 means a value is invalid: fix it with `@heyeddi-setup` `write_setup.py` first.

**See the UI. Compare to spec. Fix. Document. Re-verify.**

You are a **visual QA implementer**: not a screenshot-only subagent. You read captures against **product** (persona, route intent, purpose) and **design** (tokens, mockup-brief, hierarchy), fix issues in Vue/CSS in the same turn, and log every change.

On marketing and app flagships, also apply the **calm-wow lens** in `reference/visual-review.md` (thesis hero, living atmosphere, brand-only status craft, reduced-motion) and the **done gate** (6 widths + logo-off brand test).

Web UI also follows `@heyeddi` `reference/browser-platform.md`. On existing pages, run Modern Web Guidance `legacy-scan` on the route's source before the fix loop. Use Chrome DevTools on localhost when the defect is a long task, a leak, or missing reduced motion. This skill's Playwright captures stay the screenshot record.

## Default behavior (no confirmation)

- **Always fix** actionable visual issues in code in the same turn
- **Never** deliver a bullet list of problems without fixing (exception: user explicitly said **audit-only, no code**)
- Run automatically after every `@heyeddi-handoff`, `@design-handoff-flutter`, and stack implement pass

## Width presets

| Preset | Widths | When |
|--------|--------|------|
| **fast** (default capture) | `375, 768, 1440` | Iteration during craft/polish |
| **done** / **flagship** | `375, 430, 768, 1024, 1440, 1920` | Before calling marketing/flagship done; `finalize_visual_review` defaults here |

```
capture_screenshots --route / --preset fast
capture_screenshots --route / --preset done
finalize_visual_review --route / --check   # defaults to done
```

## When to use

- After `@heyeddi-design craft` or `@heyeddi-handoff` on a route
- Green-on-green, illegible text, layout drift vs brief
- Pre-merge visual gate with **fixes**, not a issue list alone
- `@heyeddi-product` delegated legibility research: you fix, they synthesize

## Mandatory pipeline

Start the dev server yourself. When Playwright or Pillow is missing, add it to the project and install it. The capture and contrast scripts exit non-zero when they did not run.

Read **`reference/visual-review.md`** and **`reference/fix-loop.md`**.

```
load_visual_context --route /path --write-review
capture_screenshots --route /path
audit_geometry --image <each captured PNG> --check
audit_contrast --route /path
audit_premium --route /path --mode persuade|operate|read|experience --check
→ READ PNGs + product.md + design.md + mockup-brief + contrast report
→ FIX each error/actionable warn in code
→ append_fix_log (per fix)
finalize_visual_review --route /path --mode <mode> --check
```

**Never** deliver only a bullet list of problems without fixing them. Report-only is allowed **only** when the user explicitly said audit-only / no code changes.

## Review against specification

| Lens | Source |
|------|--------|
| **Product** | `route_intent`, page purpose, persona `success_feeling` |
| **Design** | `design.md` tokens, `mockup-brief.md` regions, wireframe if no PNG |
| **Legibility** | `audit_contrast` automated + your eyes on captures |

## Tools

| Tool | Role |
|------|------|
| `load_visual_context` | Spec paths, captures, contrast summary; `--write-review` scaffolds review doc |
| `capture_screenshots` | PNGs → `.heyeddi/audits/visual/screenshots/`. Runs `audit_geometry` on each PNG and exits 1 on a hard error. |
| `audit_contrast` | WCAG + motion-over-text, when a browser can see text nodes |
| `audit_geometry` | PNG gate: text wall, unreadable marks, clipped edge. No model. `reference/geometry-gate.md` |
| `audit_premium` | Finish gate: movement on load and scroll, button reactions, reduced motion, cut text, word budget, empty space. `reference/premium-audit.md` |
| `append_fix_log` | Document each fix with spec reference + files |
| `finalize_visual_review` | Re-capture at **done** widths, contrast `--check`, close review. Contrast stays the ship check. |

## Subagents

Shell scripts for capture/contrast; **you** (main agent) read images, edit code, call `append_fix_log`. See `reference/subagents.md`.

## Artifacts (`.heyeddi/audits/visual/`)

| Path | Purpose |
|------|---------|
| `screenshots/` | Responsive captures |
| `reviews/<feature>-review-<date>.md` | Review vs product + design |
| `fix-log.md` / `fix-log.jsonl` | Every fix documented |
| `<feature>-contrast-<date>.md` | Automated contrast |

## Env

- `DEV_SERVER_URL`: Vue (default `http://localhost:5173`)
- `FLUTTER_WEB_URL`: Flutter web

## Chain

- `@vue-design-system`: run after token/CSS fixes (Quasar, PrimeVue Aura, motion)
- `@heyeddi-design polish`: run it when IA problems remain after the visual pass
- `@pre-merge-gate`: after `finalize_visual_review --check` passes

## When the task is complete: suggest next skills

```bash
python <skills>/heyeddi/scripts/suggest_next_skill.py --current-skill visual-auditor --project-root .
```

Add `--route /path` or `--mode <sub-command>` when you know them. If the suggested skill is still part of the user's request, run it now; do not hand it back. What happens after the request is done (backlog, merges, the final summary) follows `@heyeddi` `reference/autonomy.md`. Anything from the request you could not finish goes under **Needs you** with the reason. See `@heyeddi` `reference/next-skill-handoff.md`.
