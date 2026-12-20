# Visual identity

Colours, type, logo and image style. Hex codes are checked by `brand.py check`. A person approves every row.
Design decisions that are only about the app interface (semantic colours, density, radius, motion) live in `.heyeddi/design.md`.

## Palette

| Role | Name | Hex | Use |
|------|------|-----|-----|
| background | Paper | #f6f1e9 | Assumed: light ground, and the mark on dark |
| background-dark | Dark | #161312 | Assumed: dark ground |
| ink | Ink | #111111 | Assumed: text and the mark on light |
| primary | Ink | #111111 | Assumed: logo and headlines |
| accent | Red | #b75b5c | Assumed: the highlighter band only; sampled from the Hey Eddi figure. Contrast on paper 4.0, so logo and text of 24 px or more only |
| accent-dark | Red on dark | #d98283 | Assumed: the same accent lifted for the dark ground, contrast 6.6 |
| muted | Muted | #5d554d | Assumed: secondary text on light, 6.5 |
| muted-dark | Muted on dark | #b4aaa0 | Assumed: secondary text on dark, 8.1 |

Proportion: about 60 percent background, 30 percent secondary, 10 percent accent.

## Type

| Role | Family | Weights | Source and licence |
|------|--------|---------|--------------------|
| heading | Inter | 900 | Assumed: SIL OFL 1.1, file in fonts/ with the licence |
| body | Inter | 700 | Assumed: SIL OFL 1.1, file in fonts/ with the licence |

Scale for stills: golden ratio steps (see `heyeddi-images`). Scale for app screens: `.heyeddi/design.md`.

## Logo

Logo files: .heyeddi/brand/kit/logo/review-lockup.svg
Clearspace: the red band's thickness, doubled, on every side
Minimum size: Assumed: 32 px high for the mark (the e reads at 32, not at 16); 15 mm in print
Variants: primary, stacked, icon, one colour, reversed
Never: stretch, recolour outside the palette, add shadows, place on a busy photo without a plain panel

## Imagery

Photos: none. Assumed
Illustration: drawn in code, always labelled Illustration when not a real screen. Assumed
Icons: one stroke weight, round caps, as in the mark. Assumed
AI images allowed: no. Assumed

## Accessibility

Text and background pairs reach WCAG AA (4.5 to 1 for body text, 3 to 1 for large text) unless a person waives it here.
