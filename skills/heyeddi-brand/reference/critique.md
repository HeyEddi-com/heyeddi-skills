# Critique: check the piece before anyone sees it

Run this on every piece, in this order. Scripts measure. A person looks. Do both.

## Measured (run these)

| Check | Command | Pass |
|-------|---------|------|
| Colours and fonts are in the brand | `brand.py check <file> --check` | no off-palette colour, no off-type font, near misses fixed |
| Palette pairs reach contrast | `brand.py contrast` | text pairs 4.5 to 1 (3 to 1 for large text) |
| Positions fit the grid and safe zone | `brand.py grid --channel <name>` | text inside the safe box, margins at least the margin value |
| Structure against a studied reference | `study.py compare <reference.md> <render>` | each measure inside its limit, or a written reason for the difference |
| Still image layout | `heyeddi-images` lint (runs on `make`) | no errors |
| Web page screenshot | `visual-auditor` | no errors |

`brand.py check` reads text files: SVG, HTML, CSS. For a PNG or a video frame, check the source file it came from.

## Judged (open the file and look)

Score each: pass, fix, or not sure. Fix before showing.

1. **One message.** Say it in one sentence. If it needs "and", it is two pieces.
2. **Hierarchy.** Squint. The first thing seen is the intended one. Three levels at most.
3. **Five-second test.** Show a stranger for 5 seconds. They can say what it is and what to do.
4. **Name-swap and logo-off test.** Cover the logo. Could this be another brand? If yes, the type, colour or image treatment is too generic.
5. **Thumbnail test.** View at about 200 px wide. Still clear?
6. **Alignment.** Every element shares an edge. Nothing is almost aligned.
7. **Space.** Nothing is crowded. When unsure, remove something.
8. **Type.** At most two families and three weights. Line breaks follow meaning. No widows. Spacing is even when blurred.
9. **Colour.** The accent is under a tenth of the area. Meaning does not rely on colour only. Check greyscale.
10. **Image.** Follows the recipe. Licence recorded. Text has a calm area.
11. **Truth.** Every number, date, quote and claim has a source from the person. Nothing invented. Gaps are marked.
12. **Platform.** Size, safe zone, file type and file size match the channel.
13. **Accessibility.** Alt text written. Text contrast measured. Motion (video) has no flashing.
14. **Consistency.** Put it next to the last three pieces. It looks like the same brand.

## If it fails your own review

Do not deliver it as finished. Fix the worst finding, render again, review again, at most three rounds. With the heyeddi-video skill installed, `review.py round <png> --kind poster|logo|chart|card` records each round, builds the sheet and refuses an unchanged render; without it, write the rounds in a `REVIEW.md` beside the piece. At the limit, deliver it labelled "not at the bar" with the open findings.

## What to report

A pass says what was checked: "`brand.py check` clean, contrast 8.2 to 1, 14 of 14 judged." A fail says what was fixed. Anything not checkable (print colour, trademark, a font licence the agent could not read) is listed as not verified.

## Revision limit

Two rounds of changes is normal. At round three, stop and re-read the brief. The problem is usually the brief, not the layout.
