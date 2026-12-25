---
name: primevue-aura
description: "PrimeVue with the Aura preset for dense Vue 3 data grids, filters, complex form controls, and overlays. No Tailwind. Use for DataTable, TreeSelect, menus, badges, and the Quasar plus PrimeVue bootstrap order."
version: 1.0.5
product-version: 3.36.1
author: HeyEddi-com
---

# PrimeVue Aura

**Script paths:** `<skills>` in a command is the folder that holds this skill's folder (the parent of the folder with this `SKILL.md`). It differs between a project install and a home-folder install, so use the real path of the copy you loaded.

High-density data, advanced filtering, complex form controls, and contextual menus styled with PrimeVue's Aura preset. No Tailwind.

Application frames, drawers, and native shells belong to `@quasar-foundation`. Token names belong to `@aura-design-tokens`. Motion belongs to `@motion-physics`.

## When the agent activates this skill

- Building data grids, sorting, row expansion, virtual scrolling, and column filters.
- Multi-tiered menus, tree-select dropdowns, cascade selects, and date or time range pickers.
- In-app modals, floating tooltips, and popovers that require refined styling.
- Scaffolding `vite.config.ts` and `src/main.ts` for a Quasar plus PrimeVue app.

## Installation

```bash
npm install vue quasar @quasar/extras primevue @primevue/themes @primeuix/themes primeicons @vueuse/motion
npm install -D vite @vitejs/plugin-vue @quasar/vite-plugin sass-embedded
```

## Hybrid harmony setup

Quasar's CSS resets load first. PrimeVue Aura loads second so its components keep their styling. The `@project-engineering` Vue scaffold already has this setup. In an app without it, add:

```ts
// vite.config.ts
import { defineConfig } from "vite";
import vue from "@vitejs/plugin-vue";
import { quasar, transformAssetUrls } from "@quasar/vite-plugin";
import { fileURLToPath, URL } from "node:url";

export default defineConfig({
  plugins: [vue({ template: { transformAssetUrls } }), quasar()],
  resolve: { alias: { "@": fileURLToPath(new URL("./src", import.meta.url)) } },
});
```

`sass-embedded` compiles `quasar/src/css/index.sass`. Mirror the `@` alias in `tsconfig` `paths`.

```ts
// src/main.ts
import { createApp } from "vue";

// 1. Quasar core and icons load FIRST to apply the base resets
import { Quasar, Dialog, Notify, BottomSheet, Morph } from "quasar";
import "@quasar/extras/material-icons/material-icons.css";
import "quasar/src/css/index.sass";

// 2. PrimeVue and the Aura preset load SECOND to win on components
import PrimeVue from "primevue/config";
import Aura from "@primevue/themes/aura";
import "primeicons/primeicons.css";

// 3. Motion engine
import { MotionPlugin } from "@vueuse/motion";

import App from "@/App.vue";
// 4. Token bridge (see @aura-design-tokens), after both libraries
import "@/styles/tokens.css";

const app = createApp(App);

app.use(Quasar, { plugins: { Dialog, Notify, BottomSheet }, directives: { Morph } });

app.use(PrimeVue, {
  theme: {
    preset: Aura,
    options: {
      prefix: "p",
      darkModeSelector: ".dark-mode",
      cssLayer: false,
    },
  },
});

app.use(MotionPlugin);
app.mount("#app");
```

A brand color goes through `definePreset(Aura, ...)` from `@primeuix/themes`, as the scaffold does.

`cssLayer: false` is required so Aura wins over Quasar resets on PrimeVue components. Dark mode uses the `.dark-mode` class from `@aura-design-tokens`.

## Component responsibility

Use PrimeVue for these primitives:

| Component category | PrimeVue primitive | Rationale |
|--------------------|--------------------|-----------|
| Data presentation | `<DataTable>`, `<Column>`, `<TreeTable>` | High-density layout, virtual scroll, multi-sort, Excel-like filtering. |
| Complex pickers | `<MultiSelect>`, `<TreeSelect>`, `<CascadeSelect>` | Chip badges, grouped hierarchies, inline search filtering. |
| Context controls | `<TieredMenu>`, `<ContextMenu>`, `<Breadcrumb>` | Precision desktop menus with sub-menu flyouts. |
| Status and metric badges | `<Tag>`, `<Badge>`, `<ProgressBar>` | Consistent typography and semantic tone indicators. |

Also use PrimeVue for form fields inside data-dense screens (`InputText`, `Select`, `DatePicker`, `Password`) when the control is not a Quasar shell primitive. Do not restyle them with Tailwind. Do not wrap them in Quasar `q-input` when PrimeVue already owns the field.

Card body content goes in `<template #content>`.

## Instructions

1. Confirm the surface is data, a complex control, or an overlay. Shell chrome stays Quasar.
2. Import components from `primevue/<lowercase name>`, for example `primevue/datatable` or `primevue/treeselect`. The unstyled entry is not used; Aura is the preset.
3. When the PrimeVue MCP server is connected, confirm props there before inventing them.
4. After the view exists, load `@motion-physics` for row and dialog entry. Do not add PrimeVue's default CSS transitions for spatial movement.
5. Surfaces and text use `var(--app-*)` from `@aura-design-tokens`, which read `--p-*`.

## When the task is complete: suggest next skills

```bash
python <skills>/heyeddi/scripts/suggest_next_skill.py --current-skill primevue-aura --project-root .
```

Add `--route /path` or `--mode <sub-command>` when you know them. If the suggested skill is still part of the user's request, run it now; do not hand it back. What happens after the request is done (backlog, merges, the final summary) follows `@heyeddi` `reference/autonomy.md`. Anything from the request you could not finish goes under **Needs you** with the reason. See `@heyeddi` `reference/next-skill-handoff.md`.
