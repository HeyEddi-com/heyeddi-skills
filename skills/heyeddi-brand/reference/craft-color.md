# Craft: colour

Colour is the quickest sign of a brand. For app semantic colours (success, error) and tokens, see `heyeddi-design` and `aura-design-tokens`. Palettes for stills use OKLCH in `heyeddi-images`. This file covers choosing a palette, using it, and printing it.

## Structure of a brand palette

| Role | Count | Job |
|------|-------|-----|
| Background | 1 or 2 | The ground. Often a near-white or a near-black, tinted toward the brand hue |
| Ink | 1 or 2 | Text on the background |
| Primary | 1 | The colour people remember. Logo, headlines, main action |
| Secondary | 0 or 1 | Supports the primary |
| Accent | 1 | One small thing per piece that must be seen |

Neutrals are free. Beyond neutrals, use at most 3 hues. More hues make the brand look like a template.

## 60-30-10

About 60 percent background, 30 percent secondary or primary, 10 percent accent. It is a template rule that keeps pieces calm. The accent used on more than a tenth stops being an accent.

## Choosing the hue

Meaning differs between cultures and industries. Treat these as starting points to test with the audience, not facts.

| Hue | Often signals | Watch for |
|-----|---------------|-----------|
| Blue | Trust, calm, tech | The default of every bank and SaaS, so it blends in |
| Green | Growth, health, money, nature | Many shades read as "eco" or "finance" |
| Red | Energy, urgency, appetite | Reads as an error in an app |
| Orange and yellow | Friendly, optimistic | Poor contrast with white text |
| Purple | Premium, creative | Overused in AI products |
| Black and white | Precise, premium, plain | Needs strong type and space to avoid looking empty |

Look at what competitors use. To stand out, pick a hue they do not use. To be read as a member of a category, stay close to it. Say which is the aim.

## Harmony schemes

Pick hues by angle on the colour wheel.

| Scheme | Hues | Feel |
|--------|------|------|
| Mono | One hue, varied lightness | Calm, safe |
| Analogous | Neighbours (within 30 degrees) | Harmonious |
| Complementary | Opposites (180 degrees) | Strong contrast, use the second as the accent |
| Split | One plus the two beside its opposite | Contrast with less tension |
| Triadic | Three at 120 degrees | Playful. Keep two quiet and one loud |

## Contrast

- WCAG 2 minimums: 4.5 to 1 for body text, 3 to 1 for large text (24 px or 18.66 px bold) and for interface parts, 7 to 1 for the stricter AAA level.
- `brand.py contrast` prints the ratio for every palette pair.
- Text on a photo needs a plain panel or an overlay. Check the real pixels under the text, as the `heyeddi-images` lint does.
- Do not use colour as the only signal. About 1 in 12 men are red-green colour blind. Check the piece in greyscale.
- Dark mode: do not invert. Lighten the primary, darken the ground, and recheck contrast.

## Tints and shades

Build steps of lightness from the primary (50 to 900). Keep hue steady and change lightness, and slightly lower chroma at the extremes. OKLCH makes steps look even. A tint that has to carry text goes through the contrast check.

## Gradients

A gradient between two close hues looks rich. Between distant hues it turns grey in the middle. Interpolate in OKLCH, keep both ends in the palette, and use it as a ground, not on text.

## Print

- Screens are RGB. Print is CMYK. Vivid blues, greens and oranges lose punch in CMYK.
- For a print run, write CMYK values next to each hex in `visual.md`. Marked `Assumed` until the printer proofs them.
- Large dark areas: ask the printer for a rich black. Do not use the value from a web page.
- A spot colour (Pantone) is exact but costs more. Use only for a core brand colour on large runs.
- Always ask for a proof on a big run.

## Rules for the designer

- Never use a colour that is not in `visual.md`. Run `brand.py check` on SVG, HTML and CSS.
- A new colour is a brand change. Propose it, with the contrast and the reason, and wait for a yes.
- A near miss (a hex a few steps off a palette colour) is drift. Fix it.
