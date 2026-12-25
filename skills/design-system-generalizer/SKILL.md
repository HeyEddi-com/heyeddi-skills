---
name: design-system-generalizer
description: Scans token and component usage patterns from a golden reference page and diffs violations on other routes. Use when spreading a well-built page's patterns across the app in PR-sized chunks.
version: 1.1.8
product-version: 3.36.1
author: HeyEddi-com
---

# Design System Generalizer

**Script paths:** `<skills>` in a command is the folder that holds this skill's folder (the parent of the folder with this `SKILL.md`). It differs between a project install and a home-folder install, so use the real path of the copy you loaded.

**Settings (on activation):** run `python3 <skills>/design-system-generalizer/scripts/_skill_settings.py --project-root .` and use the values it prints (`frontend`, `web_port`). Each comes with its source: project `stack.json`, personal `preferences.json`, git, or the default. Exit 1 means a value is invalid: fix it with `@heyeddi-setup` `write_setup.py` first.

## When to use

- One route is the "golden" reference (e.g. /settings)
- Other routes drift from tokens or component reuse
- Planning incremental migration PRs

## Instructions

1. `python scripts/scan_patterns.py --route /golden --project-root <root>`
2. `python scripts/diff_violations.py --golden /golden --target /other --project-root <root>`
3. Use `--check` on diff to exit non-zero when target has hex colors or missing route files.
4. Apply the fixes, one small PR per route (never a whole-app rewrite in one shot), until `diff_violations --check` passes on each. Stop after 3 tries on the same failure and report it under **Needs you** (`@heyeddi` `reference/bounded-waits.md`).
