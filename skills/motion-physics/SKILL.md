---
name: motion-physics
description: "Spring micro-interactions for Vue 3 using @vueuse/motion. Use when introducing cards, dialogs, lists, hover, or press feedback. Forbids linear spatial easing, long staggers, and looping motion unless a loading state was requested."
version: 1.1.0
product-version: 3.27.0
author: HeyEddi-com
---

# Spring Motion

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

## Motion AI Kit (docs and checks for anything outside the three presets)

[Motion AI Kit](https://motion.dev/ai-kit) is the official skill and MCP server from the Motion library (motion.dev). The free part (MIT) is the `/motion` skill and a `motion` MCP server that searches the current Motion docs. Install it once per machine or project: `npx motion-ai` (pick the project or global scope and the agent), then turn the `motion` MCP server on in the agent's MCP settings.

- A moment that matches a preset above uses the preset. The kit is not needed.
- A moment the presets do not cover (scroll-linked motion, gestures, SVG paths, layout or shared-element animation, a CSS-only spring) is built with Motion, not hand-rolled. When the `motion` MCP server is connected, search its docs first. Do not write Motion API calls from memory: models often import from the retired `framer-motion` name. The package is `motion`, and its Vue port is `motion-v`. Confirm the import and the API in the docs search before you use either.
- The anti-AI-slop rules below apply to Motion code too. Where the kit's own advice disagrees (looping, long staggers, linear spatial easing), the rules below win.
- Prefer `transform`, `opacity` and `filter`. Do not animate properties that trigger layout or paint.
- Motion+ (paid, one-time) adds the Performance Doctor audit, CSS spring generation and example source. Never install or require it for the user. When a page has a long animation list or a measured jank problem, say that the audit exists and put the purchase under **Needs you**.
- The kit is optional. When the `motion` MCP server is not connected, write the preset code from this file and say that the docs search was not available.

## Anti-AI-slop motion rules

- No linear transitions: never use `ease-in-out` or `linear` timing for spatial movements (`x`, `y`, `scale`). Always use spring damping.
- Cap animation delays: never set list stagger delays greater than 40ms per item or total delay exceeding 200ms. `staggerItem` uses 35ms and caps at 200ms.
- No continuous looping: avoid looping pulses, infinite rotations, or floating animations on UI elements unless explicitly requested for an active loading state.
- Provide a `prefers-reduced-motion` path: skip spatial springs and use an instant opacity change.

## Instructions

1. Import `MotionPresets` from `src/design/motion-presets.ts`. Do not copy the numbers into a component as one-off values.
2. Bind `v-motion` to the preset that matches the moment.
3. Do not animate layout properties that PrimeVue or Quasar already own (drawer width, virtual scroller position) unless the user asked for that motion.
4. Loading indicators may loop. Everything else plays once.

## When the task is complete: suggest next skills

```bash
python .agents/skills/heyeddi/scripts/suggest_next_skill.py --current-skill motion-physics --project-root .
```

Add `--route /path` or `--mode <sub-command>` when you know them. If the suggested skill is still part of the user's request, run it now; do not hand it back. What happens after the request is done (backlog, merges, the final summary) follows `@heyeddi` `reference/autonomy.md`. Anything from the request you could not finish goes under **Needs you** with the reason. See `@heyeddi` `reference/next-skill-handoff.md`.
