---
name: motion-physics
description: "Spring micro-interactions for Vue 3 using @vueuse/motion. Use when introducing cards, dialogs, lists, hover, or press feedback. Forbids linear spatial easing, long staggers, and looping motion unless a loading state was requested."
version: 1.2.3
product-version: 3.41.0
author: HeyEddi-com
---

# Spring Motion

**Script paths:** `<skills>` in a command is the folder that holds this skill's folder (the parent of the folder with this `SKILL.md`). It differs between a project install and a home-folder install, so use the real path of the copy you loaded.

Replaces generic fade and slide effects with spring physics from `@vueuse/motion`.

Do not invent transition coordinates. Use the three presets below. Shell and data components stay in `@quasar-foundation` and `@primevue-aura`. A card that grows into its detail in the same view is `@layout-morph` (Quasar `v-morph`), not a spring on position.

## When the agent activates this skill

- Introducing cards, modals, or list items to the DOM.
- Card hover states, focus depth, and button tap compressions.
- Staggering sequential data lists or dashboard panels.

## Installation

```bash
npm install @vueuse/motion
```

Register `MotionPlugin` after PrimeVue in `src/main.ts`. The bootstrap block is in `@primevue-aura`.

## Physics profiles

```ts
// src/design/motion-presets.ts (create it when missing)
export const MotionPresets = {
  // Snappy feedback for clicks, toggles, and icon buttons
  microFeedback: {
    hovered: { scale: 1.02, transition: { type: 'spring', stiffness: 400, damping: 25 } },
    tapped: { scale: 0.97, transition: { type: 'spring', stiffness: 500, damping: 30 } }
  },

  // Structural panel / dialog entry
  modalEnter: {
    initial: { opacity: 0, scale: 0.95, y: 15 },
    enter: {
      opacity: 1,
      scale: 1,
      y: 0,
      transition: { type: 'spring', stiffness: 280, damping: 22 }
    }
  },

  // Stagger helper for lists / tables
  staggerItem: (index: number) => ({
    initial: { opacity: 0, y: 12 },
    enter: {
      opacity: 1,
      y: 0,
      transition: {
        delay: Math.min(index * 35, 200), // Cap max delay to prevent slowness
        type: 'spring',
        stiffness: 320,
        damping: 24
      }
    }
  })
};
```

When a moment matches a preset, use the preset. The directive defaults apply only when none of the three presets fit:

- Interactive elements: `{ type: 'spring', stiffness: 350, damping: 25 }`
- Dialogs and overlays: `{ type: 'spring', stiffness: 280, damping: 22 }` (same as `modalEnter`)

## Motion docs (anything outside the three presets)

A moment the presets do not cover (scroll-linked motion, gestures, SVG paths, layout or shared-element animation, a CSS-only spring) is built with the Motion library, not hand-rolled. Do not write Motion API calls from memory: models often import from the retired `framer-motion` name. The packages are `motion` (vanilla), `motion/react` and `motion-v` (Vue). All are free (MIT).

Read the docs on demand with `@heyeddi` `doc_nav.py`. No MCP server and no install. It prints the part you ask for, so a 19 KB page never lands in context whole.

1. The `motion` source must be in `.heyeddi/stack.json` `map`: `{"url": "https://motion.dev/llms.txt", "about": "Motion animation library docs"}`. `doc_nav.py list` shows it. When the project uses Motion and the entry is missing, add it: that entry is also what lets `doc_nav.py` fetch from motion.dev at all.
2. Find the page: `python <skills>/heyeddi/scripts/doc_nav.py find motion vue scroll`. Add `vue` for a Vue project.
3. See what is on it: `doc_nav.py outline motion:/docs/vue-use-scroll` (headings with line numbers and sizes).
4. Read only what you need: `doc_nav.py section motion:/docs/vue-use-scroll "Usage"`, or `doc_nav.py grep motion:/docs/vue-use-scroll "offset"`. `read` prints the whole page capped at 6000 characters: use it for a short page only.
5. Take the import and the API from the page, not from memory. A page marked Motion+ (paid) is not in the free packages: do not use it.
6. The docs change. A section or grep that misses on a cached page refetches it once by itself. `doc_nav.py check` says whether the site changed since it was cached, and `doc_nav.py refresh motion` rebuilds the cache on demand (the user can ask for this too).
7. Without network, say the docs were not read and write the presets from this file.

Motion also ships an optional kit ([Motion AI Kit](https://motion.dev/ai-kit)): a `/motion` skill plus a hosted `motion` MCP server that searches the same docs. Do not install it for the user. An MCP server adds its tool definitions to every session, and the Markdown pages already give the same docs for nothing until a page is read. If the user asks for it: `claude mcp add --scope user --transport http motion https://mcp.motion.dev` (Claude Code), or add `"motion": {"url": "https://mcp.motion.dev"}` under `mcpServers` in `~/.cursor/mcp.json` (Cursor). Both take effect when the agent next reloads its MCP servers (`/mcp` in Claude Code). Motion+ (paid) adds a performance audit and example source: never install or require it; put it under **Needs you** when it would help.

The anti-AI-slop rules below apply to Motion code too. Where Motion's own advice disagrees (looping, long staggers, linear spatial easing), the rules below win. Prefer `transform`, `opacity` and `filter`. Do not animate properties that trigger layout or paint.

## Anti-AI-slop motion rules

- No linear transitions: never use `ease-in-out` or `linear` timing for spatial movements (`x`, `y`, `scale`). Always use spring damping.
- Cap animation delays: never set list stagger delays greater than 40ms per item or total delay exceeding 200ms. `staggerItem` uses 35ms and caps at 200ms.
- No continuous looping: avoid looping pulses, infinite rotations, or floating animations on UI elements unless explicitly requested for an active loading state.
- Exception: the one big moment a design brief names (`@taste-penpot` `references/premium-finish.md`) is authored for the page. It may use its own curve and length, and a slow loop when its subject is continuous (weather, a live feed). Build it exactly as the brief's movement table says.
- Provide a `prefers-reduced-motion` path: skip spatial springs and use an instant opacity change.

## Instructions

1. Import `MotionPresets` from `src/design/motion-presets.ts`. Do not copy the numbers into a component as one-off values.
2. Bind `v-motion` to the preset that matches the moment.
3. Do not animate layout properties that PrimeVue or Quasar already own (drawer width, virtual scroller position) unless the user asked for that motion.
4. Loading indicators may loop, and so may the big moment under the exception above. Everything else plays once.

## When the task is complete: suggest next skills

```bash
python <skills>/heyeddi/scripts/suggest_next_skill.py --current-skill motion-physics --project-root .
```

Add `--route /path` or `--mode <sub-command>` when you know them. If the suggested skill is still part of the user's request, run it now; do not hand it back. What happens after the request is done (backlog, merges, the final summary) follows `@heyeddi` `reference/autonomy.md`. Anything from the request you could not finish goes under **Needs you** with the reason. See `@heyeddi` `reference/next-skill-handoff.md`.
