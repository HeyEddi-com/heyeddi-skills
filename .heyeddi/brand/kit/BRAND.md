# HeyEddi Code Review: brand sheet

Built 2026-12-20. Replaces the "HeyEddi CI" kit (kept in `_archive-ci-name/`). The brand facts live in `.heyeddi/brand/brand.md` and stay a draft until the founder approves them. Everything is drawn by code on this machine: no image model, no upload.

## Why the name changed

The founder: buyers want review first, and "CI" is closer to GitHub Actions than to pull request review in their minds. "CI" described a different product. The name now says the job: **Code Review**.

## Say it in one line

> HeyEddi Code Review is a reviewer for every change your team makes. It reads the change, comments on the exact lines that need a look, explains a failed build and fixes what it can, and keeps builds running when your GitHub build minutes run out.

Tagline: **A reviewer for every change your team makes.**

## Words

Test every line: would someone who has never used GitHub understand it? The full table is in `.heyeddi/brand/brand.md`. The main swaps: CI, "Check" and "Spot runners" become "builds and tests", "test result" and "extra build capacity". `eddi-ci.yaml`, "policy contract" and "sealed pipeline" never appear in marketing.

## Mark and wordmark

- **What the mark means:** the red band is the line under review. The product comments on the exact lines that need a look, like a person with a highlighter. The magnifier handle is the close look. The "e" is for Eddi. The red is the red of the Hey Eddi figure.

- **Mark:** a lowercase "e" for Eddi that is also a magnifying lens, drawn the way a person would: an ink pen (one weight, round ends) draws the "e" in one stroke and the handle as a second stroke, and a red highlighter band is laid underneath, slightly tilted and a little too long. The red is the line under review. No cuts or masks. Built in `src/mark_lens.py` (the earlier cut version is kept as `src/mark_lens_v1_cuts.py`). Two weights: normal (`review-mark`, `review-icon`) and heavier for 64 px and below (`review-mark-simple`, `review-icon-simple`, favicons, the lockup).
- **Wordmark:** "HeyEddi" in ink, "Code Review" in red, Inter Black, drawn as outlines.
- **Parent brand:** the Hey Eddi figure stays the parent. The kit does not redraw it.
- **Clear space:** the height of the red bar's thickness, doubled, on every side. **Smallest:** mark 24 px, lockup 160 px wide.
- **Not trademark-cleared.** Nobody searched for look-alike names or marks. Do that before launch.

## Colour and type

| Name | Hex | Use |
|------|-----|-----|
| Ink | #111111 | text and mark on light (16.8:1) |
| Paper | #f6f1e9 | light ground, text and mark on dark |
| Dark | #161312 | dark ground |
| Red | #b75b5c | "Code Review" and large accents on light (the red of the Hey Eddi figure). 4.0:1 on paper: use it only for the logo and text of 24 px or more, never for small body text |
| Red on dark | #d98283 | the same red, lifted for the dark ground (6.6:1) |
| Muted | #5d554d / #b4aaa0 | secondary text on light / dark (6.5:1 and 8.1:1, measured) |

Inter 900 for headlines (tight, -2% tracking), Inter 700 for the rest. Licence SIL OFL 1.1.

## Claims we can make

Sources are the repo's skills (read 2026-12-20): `heyeddi-pr-review` (reads the change, comments on the exact line), `heyeddi-ci-fails` (reads a failed build, fixes what is actionable), `heyeddi-ci-runners` (extra build capacity), `heyeddi-ci-guide`, `heyeddi-ci-config`. No speed, saving, uptime or price claims: none is on record.

| Claim | Source |
|-------|--------|
| Reads each change and comments on the exact lines that need a look | pr-review skill |
| When a build breaks it explains why and fixes what it can | ci-fails skill |
| Extra build capacity takes over when GitHub minutes run out (Linux builds, private repositories) | ci-runners skill, overflow mode |
| It never merges to production for you; you say yes first | ci-guide auth matrix; ci-config rejects `auto_merge` |

Limits to keep honest: extra build capacity needs an entitled, prepaid workspace, and the skill itself says overflow "can still gap". Never write "always works".

## Files

- `logo/`: `review-mark`, `review-mark-simple`, `review-wordmark`, `review-lockup`, `review-icon`, `review-icon-simple`, each light and dark, SVG and PNG; `favicon-32/180/512.png`.
- `social/`: `og-card`, `github-social`, `linkedin-banner`, `x-header`, `post-1-review`, `post-2-broken-build`, `post-3-minutes`, `post-4-merge`, `story`.
- `video/heyeddi-code-review-film.mp4`: 23.5 s, 16:9. Drawn pictures are labelled "Illustration"; no product screen.
- `brand-routes/routes.png`: the three name routes that were compared.
- `src/`: the scripts that rebuild it all.

## Not changed (the founder decides)

The domain `ci.heyeddi.com` still appears as the URL in every image. The check names ("HeyEddi Runner: ..."), the `heyeddi-ci-*` skill names and the pack names also still say CI. A rename touches all of them.

## Credits

Inter 700/900 via @fontsource/inter 5.3.2 (OFL 1.1). Voice: Kokoro (Apache-2.0 weights), `af_heart`, made on this machine. Music: synthesised here with numpy. Sound effects: pop, click-soft, whoosh-short from the media-use set (Pixabay Content License). GSAP 3.15.1, standard no-charge licence.
