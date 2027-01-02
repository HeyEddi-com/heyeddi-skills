# Modern reference: beyond default PrimeVue

**Date:** 2026-08-13

HeyEddi scaffolds use PrimeVue + semantic tokens. That stack is **fast to ship** but defaults to an **admin-template** look unless the designer deliberately adds depth, typography, and layout character.

Read this during **`research`**, **`shape`**, **`craft`**, and **`polish`**. Tie choices to `product.md`: do not paste trends unrelated to the product.

**Audience first:** read `reference/audience-design.md` + `product.md` **Personas** before picking references from the table below.

**Ambition:** read `reference/design-ambition.md`: impressive craft is the default for flagship routes; borrow techniques below into a **project-specific signature**, not a reusable template.

## The problem we are fixing

| Plain (avoid) | Modern (target) |
|---------------|-----------------|
| Flat white cards on gray background | Layered surfaces, subtle borders, intentional elevation |
| System font, one heading size | Distinct display + body scale, weight contrast |
| Full-width tables with no rhythm | Max-width content, bento sections, clear hierarchy |
| Generic blue primary everywhere | Brand seed + semantic roles (success/warn/muted) |
| Every page looks like `/admin` | Marketing pages feel editorial; app pages feel focused |

## Named references (what to borrow: never clone)

Use these in `research.md` and briefs as **direction anchors**. Describe *what* to borrow in one line each.

| Product | Borrow |
|---------|--------|
| **Linear** | Tight typography, dark-friendly surfaces, crisp borders, minimal chrome |
| **Vercel** | Marketing hero rhythm, gradient accents, high-contrast CTAs, generous whitespace |
| **Stripe Dashboard** | Data density without clutter, table + filter bar hierarchy, calm neutrals |
| **Raycast** | Soft radius, pill nav, subtle glass/blur on shell (web-safe fallbacks) |
| **Notion (marketing)** | Large headlines, feature grids, muted illustration placeholders |
| **Superhuman** | Confident single-column settings, strong section labels, one primary action |
| **Arc / Dia (marketing)** | Bold color blocks, personality in hero: sparingly for B2B |
| **Volta / motion-studio** | Living atmosphere, scroll-as-chapters, one thesis per viewport, `LIVE`/`LOOP` status craft, soft hairlines: **translate to calm B2B**, never clone neon dual-accent or GLSL portfolio grids |

During **`research`**, web-search 2-3 of the above plus your product category (e.g. "B2B team dashboard UI 2026").

### Calm wow (Volta → HeyEddi)

Borrow the **language**, keep HeyEddi calm and on-token (`design.md` / website `docs/design-system.md`).

| Borrow | Marketing intensity | App shell intensity |
|--------|---------------------|---------------------|
| Ambient living mesh / soft drift | Yes (`.mesh-bg--alive`) | Low / optional |
| Section thesis (one job per viewport) | Required on flagship | Page title + first actionable region |
| Status craft (`Live`, sync, stage) | Sharp chip + accent pulse | Quiet chip; no neon scream |
| One orchestrated moment | Hero atmosphere or scroll beat | Companion / spine micro-motion only |
| Dual neon cyan+magenta cyberpunk | **No** | **No** |
| Heavy canvas / shader grids in product UI | Portfolio-only if ever | **No** |

Always honor `prefers-reduced-motion` (`foundations.md`). Full translation rules: `aesthetic-direction.md` → **Calm wow for B2B**.

## Concrete techniques (PrimeVue + CSS tokens)

### Typography

```css
/* tokens.css: example semantic scale */
--font-display: var(--font-sans, system-ui);
--text-display: clamp(1.75rem, 2vw + 1rem, 2.25rem);
--text-body: 1rem;
--text-muted: var(--text-2);
```

- Page title: `--text-display`, weight 700, tight letter-spacing
- Section labels: uppercase optional, `--text-muted`, size-1
- Avoid identical `font-size` on h1 and body

### Surfaces (light + dark)

```css
.app-shell {
  background: var(--surface-1);
}
.card-elevated {
  background: var(--surface-2);
  border: 1px solid var(--border-1);
  border-radius: var(--radius-3, 12px);
  box-shadow: 0 1px 2px rgb(0 0 0 / 0.04);
}
```

- Prefer **border + subtle shadow** over heavy PrimeVue default elevation
- Override `.p-card .p-card-body` padding in scoped CSS when brief specifies rhythm

### Marketing / home pages

- Hero: headline + subcopy + **one** primary CTA + optional secondary link
- Feature row: 3 columns with icon or simple SVG, not lorem blocks
- Background: subtle gradient mesh or noise via CSS (`radial-gradient` at low opacity): not full-bleed stock photo unless brief asks
- Flagship marketing: prefer **living** mesh (slow drift) over static blur blobs; status chip may show a calm live pulse (brand accent only)

### App dashboard (TaskFlow-style)

- Header row: title + subtitle + **one** secondary action (Refresh)
- Optional **1-2** stat cards, not mandatory 3-tile KPI grid
- Table in elevated card; striped rows OK; column headers with muted color
- Banner for offline/demo state: not silent failure

### Settings

- Card stack with 16-24px gap; Save **outside** cards, right-aligned
- Inputs filled + rounded per theme; toggle in its own card section

### Motion (planned, not added at the end)

`@taste-penpot` `references/premium-finish.md` owns the rules: marketing pages have one big moment that plays by itself and a section that changes on scroll; app screens answer every hover and press.

- `transition: background 150ms, border-color 150ms` on nav items
- No gratuitous page transitions in eval turns
- Flagship: **one** ambient loop (mesh drift / status pulse) + short entrance (~0.35s); not multi-second fades or scattered polish

## Anti-slop checklist (craft / polish)

Before calling a screen done:

- [ ] Would a user confuse this with an unstyled PrimeVue demo? If yes, add hierarchy + surfaces.
- [ ] Is there one clear primary action per viewport?
- [ ] Do cards have padding ≥ 16px and visible separation from background?
- [ ] Does dark mode look intentional (not inverted gray mush)?
- [ ] Hero/first viewport is a **thesis**, not a default KPI strip + gradient (unless brief demands it). See `aesthetic-direction.md`
- [ ] Type pairing is deliberate (not Inter/Roboto/system as the whole brand)
- [ ] No decorative 01/02/03 or chrome that does not encode real structure
- [ ] Motion follows the movement table: the big moment plays by itself (marketing), every control answers (app), nothing is scattered
- [ ] Flagship marketing/app: calm-wow borrow is translated (atmosphere + thesis + status), not neon Volta clone
- [ ] Avoided generic AI look clusters unless the brief asked for them
- [ ] Decision log entry cites which reference pattern you borrowed **and this project's memorable detail + aesthetic risk** (`design-ambition.md`)
- [ ] All authored **prose** follows `context/PROSE_ANTI_SLOP.md` (no em dashes, no AI filler; not UI-only)
- [ ] `verify_prose.py --check` passes on Vue/locale/`.heyeddi` (add `--glob` if other prose paths were edited)
- [ ] Smell test: would this copy survive Slack without an eye-roll?

## When plain is OK

- Internal tools with explicit "minimal/admin" in brief
- Wireframe fidelity evals (structure over polish)
- User opts out of research in `shape`

## Related

- `reference/research.md`: synthesize trends into `research.md`
- `reference/aesthetic-direction.md`: distinctive thesis, type, motion, anti-generic-AI
- `reference/surface-completeness.md`: full states and affordances
- `context/ANTI_PATTERNS.md`: plain admin template called out
- `context/PROSE_ANTI_SLOP.md`: writing / copy anti-slop (em dashes, filler phrases)
