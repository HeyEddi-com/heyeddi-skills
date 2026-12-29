# Design rules the skill measures

Identity (what the brand looks like, which palette family, which mood) belongs to `taste-penpot` and `heyeddi-design`. This file is the craft underneath: rules a script can check, so nobody argues about them.

## Golden ratio (phi = 1.618)

- Every type size is a step of phi on one base unit: `--s0` is 3.8% of the height, `--s1` = s0 x 1.618, `--s2` = x 2.618, `--s3` = x 4.236, `--s4` = x 6.854, `--s5` = x 11.09. Spacing and the outer margin (`--m`, 9% of the short side) come from the same steps.
- The focal text block is centred on the 38.2% line, so the eye lands on the golden section, not the middle.
- Measured: the lint prints the ratios between the sizes it finds and says whether they are golden. Headline to subtitle should be 2.6 (phi squared).
- Limit: `data-fit` shrinks a long headline until it fits its line budget. That breaks the scale on purpose; the lint says so instead of hiding it.

## Colour (OKLCH)

- Palettes are presets or generated: `--set palette=hue:250:triadic:dark`. Hue 0-360, scheme `mono`, `analogous`, `complementary`, `split`, `triadic`, mode `dark` or `light`.
- Generated palettes fix lightness per role in OKLCH (a perceptual space), so contrast comes from lightness, not luck. Tested over every hue, scheme and mode: ink on background at least 16:1, muted text at least 4.5:1.
- 60-30-10: about 60% background, 30% secondary, 10% accent. The templates are built that way (one glow, one accent mark). This is a template rule, not measured.
- One accent family per image. A second accent hue goes in the glow, never in text.

## Layout the lint checks

| Rule | Level | Measured as |
|------|-------|-------------|
| clipped | error | text box outside the image |
| overlap | error | two text boxes intersect |
| contrast | error under 3:1, warn under 4.5:1 (3:1 for text over 5% of the short side) | text colour against the real pixels under it, rendered with the text hidden |
| margin | warn | text closer than 4% to an edge |
| small | warn | text under 2.2% of the short side |
| tight | warn | stacked blocks closer than 0.45 x the smaller font size |
| hierarchy | warn | largest size under 1.4 x the next |

Errors fail the render. Skip with `--no-lint` only for a reason you can say.

## What no script checks

Whether it is beautiful. Open the image.
