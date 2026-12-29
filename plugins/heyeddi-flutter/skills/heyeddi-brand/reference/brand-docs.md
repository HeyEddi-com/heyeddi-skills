# The brand folder and who owns what

`.heyeddi/brand/` is the brand's memory. `brand.py init` creates it from templates and never overwrites a file.

| File | Holds | Written by |
|------|-------|-----------|
| `brand.md` | Name, what we do, audience, personality, looks to avoid, approver, freedom, status | A person, or the designer as `Assumed:` lines |
| `visual.md` | Palette table, type table, logo rules and files, imagery style, accessibility floor | A person approves each row |
| `channels.md` | Channels, sizes, templates, series rules | The designer, confirmed by a person |
| `assets.md` | Register of approved files with source and licence | The designer |
| `references/<name>.md` | A studied design: measured structure and the designer's notes on why it works. No images. | The designer |
| `decisions.md` | Why each real decision was made, and what was left out | The designer (`brand.py log`) |
| `briefs/` | One brief per piece | The designer |
| `../product.md` | Voice and tone (already exists in HeyEddi projects). Linked, not copied | Product skills |

## One owner per topic

The design skills already in the hub cover the app interface. This skill covers the brand and static artwork. The split:

| Topic | Owner | Where it lives |
|-------|-------|----------------|
| Brand facts: who, personality, palette, type, logo, imagery, channels | `heyeddi-brand` | `.heyeddi/brand/` |
| Voice and tone | product skills | `.heyeddi/product.md` |
| App look: which options to offer for a new UI look | `taste-penpot` identity gate | `.heyeddi/designs/<feature>/` |
| App tokens, semantic colours, density, radius, motion, route jobs, personas | `heyeddi-design` | `.heyeddi/design.md` |
| App spacing scale, UI type ratio, UI contrast table | `taste-penpot` `references/taste-rules.md` | skill |
| Still-image lint (clipping, overlap, contrast on pixels), phi scale, OKLCH palettes | `heyeddi-images` | `reference/design.md` of that skill |
| Screenshot QA of web pages and user flows | `visual-auditor`, `ux-flow-auditor` | `.heyeddi/docs/ux-flows/` |
| Making stills, videos | `heyeddi-images`, `heyeddi-video` | their skills |

## When two files disagree

1. The brand file wins for colours, fonts, logo and personality.
2. `design.md` wins for things only a screen needs: semantic colours (success, error), density, radius, motion.
3. If `design.md` uses a brand colour or font that differs from `visual.md`, that is a bug. Fix `design.md`, or ask a person to change the brand. Do not leave both.

## The identity gate and the brand

`taste-penpot` opens an identity gate when no look is pinned. An approved brand (`Status: approved` with a palette and type table filled) counts as pinned: the gate is skipped and says so in one line. When the gate does run and a person picks an identity, the palette and type are also written to `visual.md` as `Status: draft`, so the app and the posters do not drift apart.
