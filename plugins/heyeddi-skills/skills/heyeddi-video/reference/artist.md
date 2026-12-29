# The artist pass: draft, then ink

Used by `heyeddi-video` and by `heyeddi-images` for anything drawn: characters, animals, objects, scenes, mascots, illustrations, icons with a subject. It does not apply to type-and-layout kinds (poster, quote, stat, chart, diagram), where the layout lint is the check.

## Why code art looks like a draft

Code reaches for circles, rectangles and straight lines, one flat colour each, one line width. A human artist also starts there. It is the thumbnail and rough stage. Then they stop using the ruler: they redraw each form by hand, ink the outline with a line that changes weight, add shade and light, and finish with texture. Code art that skips those stages looks like a rough, and no amount of extra detail on top of circles fixes that.

So the work is split into two passes with different jobs. The first pass decides. The second pass redraws.

## The stages

| Stage | What a human does | What you do in code | What you open |
|-------|-------------------|---------------------|---------------|
| 1. Brief | Reads the request, asks, collects reference | Fill `art/BRIEF.md` (`artist.py init <project>`). Ask for a missing fact instead of guessing it. | The brief |
| 2. Thumbnails | Three tiny silhouettes, picks one | Three outlines at 100 px, solid black. Pick the one you can name with no label. | One sheet with all three |
| 3. Rough | Loose shapes for pose, proportion, light | Circles, rectangles and lines are allowed here. Put the head, torso, limbs and the main prop where they go. Mark the light direction with one arrow or one shade patch. | The rough at full size |
| 4. Redraw | Traces over the rough with real forms | Replace each primitive with a shaped path: `Ink.blob` for an organic round, `Ink.closed` through points for a form, `Ink.wobblePoints` for an edge that was straight. The rough stays on a hidden layer to trace over. | The rough and the redraw side by side |
| 5. Ink | Inks the outline with a brush pen | `Ink.stroke` for every contour and inner line: heavy on the outer contour, half that inside, a quarter for detail. Lines taper. Corners do not meet in perfect points. | The ink at 100% |
| 6. Colour and shade | Flat colours, then shade and light on top | `Ink.ramp(colour)` gives highlight, light, base, shade, deep. Shade goes on the side away from the light, a highlight on the side toward it, a soft cast shadow on the ground. | The coloured piece |
| 7. Finish | Texture, edge, spot highlights, a flaw or two | `Ink.defs()` for a rough edge or paper grain, `Ink.hatch` for shade lines, one off-centre detail. | 100% and 25% |
| 8. Review and improve | Steps back, flips the canvas, tells the truth, fixes the worst thing, looks again | The loop below: measured checks, then a written review, then fix, at most three rounds. | The final, next to the rough |

Two passes at least: a rough you can open, and an ink you can open. A single pass that goes from nothing to a final is the failure this skill exists to stop.

## The review and improve loop (stage 8, with a limit)

A piece you would not sign is not delivered as done. After the first full render:

1. **Measure.** `artist.py lint`, `compare` and `render-check`, and `study.py compare` when a reference was studied.
2. **Review in writing.** `review.py rubric --kind character` (or poster, logo, chart, card, scene, frame, general) prints the questions: idea, first look, pose and expression, silhouette, edges, words, reference, "would you sign it". Answer each from the render and a flipped sheet, not from the code. Every problem becomes a finding: `blocker`, `major` or `minor`.
3. **Record the round.** `review.py round out.png --kind character --finding "major: the figure has no pose" --finding "minor: tail ends in a blob" --check`. It writes `out-review/REVIEW.md` and a sheet to open, ties the round to a hash of the render, and answers: exit 0 `ship`, exit 1 `improve`, exit 2 `stop`. `artist.py review <art folder>` does the same for a folder of art.
4. **Improve.** Fix the blocking findings only, worst first. Re-render. Go to step 1 and add `--fixed "what changed"`.
5. **Limit: three rounds.** At the limit with a blocking finding still open, the answer is `stop`: deliver the piece labelled "not at the bar", list the open findings, and say what the next pass would change. A fourth round needs the person's yes (`--max-rounds`).

A round with no findings and no `--pass` is refused: a review that finds nothing has not looked. Measured checks passing is never enough to ship: they match layout and counts, not life.

## Study a reference before you draw

For a kind of piece you have not made well before, do not start from a blank canvas. If the heyeddi-brand skill is installed, follow its `reference/study-replicate.md`: measure two or three good examples with `study.py`, write down why they work, build on their structure, then `study.py compare`. The studied references are in its `reference/library/`. Without that skill, do the same by eye: for each reference write the idea, the empty space, where the weight sits, the colours and how little accent there is, then check your piece against those notes. A drawn piece with no reference behind it is the usual cause of a result that is clean and still weak.

## Two finishes: hand-inked or polished

"Ink" does not mean "looks hand-drawn". Pick the finish before the first mark and write it on the `Finish:` line of `art/BRIEF.md`. A brand that reads as precise, modern or corporate wants polished. Hand-inked suits zines, children's books, craft and warmth. When the person gave no steer, a product or company asset is polished; a story, mascot sketch or poster for a creative audience may be hand-inked. Say which you chose and offer the other.

| | Hand-inked | Polished |
|---|-----------|----------|
| Shapes | `blob`, `closed` through points, `wobblePoints` | `roundRect`, `ellipse`, exact paths, symmetry where the body is symmetric |
| Lines | `stroke` with pressure, taper and drift | one even width (`stroke-width`), round joins, or `stroke` with `clean: true` |
| Light | crescent shade, `hatch`, highlight patch | `gradient` fill from `Ink.gradient`, one soft highlight shape |
| Finish | `ink-rough`, `ink-grain`, offset print shadow | no filter except a soft contact shadow |
| Tell | varied line weight, small irregularities | consistent radii, aligned edges, nothing lumpy |

Polished comes from construction, not from turning wobble off. The same hand-placed points drawn with `clean: true` still look lumpy: a robot torso placed by eye is a wobbly rectangle. Build made things from `Ink.roundRect`, round things from `Ink.ellipse`, mirror what is symmetric, and keep one corner radius per object family. Gradient and a single contour then do the rest. The lint treats both finishes the same: it counts marks, not style.

## Rules an inker follows

1. **No perfect circle where a form is.** A head, a rock, a leaf, a cloud has a slightly uneven outline. Use `Ink.blob` with a jitter of 0.05 to 0.1.
2. **Three line weights.** Outer contour 1x, inner lines 0.5x, detail 0.25x, measured at the final size. One width everywhere reads as a diagram.
3. **Lines taper.** A pen lifts at the end. A `Ink.stroke` line is a filled outline, not a stroke, so it can be thick in the middle and a point at each end.
4. **One light.** One direction, one colour temperature. Shade and cast shadow follow it. Highlights go on the side it comes from.
5. **Three tones per form at least.** Base, shade, highlight. Shade is a cool dark, highlight a warm light (`Ink.ramp` does this), not black and white laid over.
6. **Overlap and cover.** A hand in front of a coat hides part of the coat. Shapes that only touch edge to edge look cut from paper.
7. **Asymmetry.** Faces, wings, leaves, and clothing are never mirror images. Shift one eye a little, tilt the head, make one shoulder lower.
8. **Ground it.** A soft shadow under the subject, ambient shade on the side away from the light. Something floating in white is a sticker.
9. **Silhouette first.** At 100 px as a black shape the subject must still be nameable. If not, fix the shape, not the detail.
10. **Detail goes where the eye goes.** Face, hands, the prop. Everywhere else, fewer marks, so the detail reads.
11. **Perfect straight lines are for made things.** A screen, a window, a table edge. A wobble of 0.5 to 2 px is enough on anything made by a hand or grown.
12. **Clip shade to its form.** Shade, hatching and grain go inside `<g clip-path>` made with `Ink.clip`, so they cannot spill past the outline.
13. **Palette from the brand.** When `.heyeddi/brand/visual.md` exists and the heyeddi-brand skill is installed, colours come from it. Shade and highlight come from `Ink.ramp` on those colours, not new hues.

## Toolkit: `scripts/ink.js`

Plain JS, no dependencies, no network. `artist.py init <project>` copies it next to `index.html`; load it with `<script src="ink.js"></script>`. Same seed, same drawing.

```js
const skin = Ink.ramp('#c8956a');                    // {highlight, light, base, shade, deep, line}
head  = `<path d="${Ink.blob(200, 150, 62, 70, {seed: 5})}" fill="${skin.base}"/>`;
brow  = `<path d="${Ink.stroke([[170,118],[190,110],[210,116]], {w: 4, seed: 7})}" fill="${skin.line}"/>`;
shade = `<path d="${Ink.blob(222, 160, 40, 55, {seed: 6, rot: 10})}" fill="${skin.shade}" opacity="0.5"/>`;
lines = `<path d="${Ink.hatch(bodyPoints, {angle: 60, gap: 9})}" stroke="${skin.deep}" stroke-width="1" fill="none"/>`;
svg   = Ink.defs() + head + shade + brow + lines;    // adds filters ink-rough, ink-grain, ink-soft
```

| Function | Use |
|----------|-----|
| `stroke(points, {w, taper, pressure, wobble, tip, seed})` | A brush line through a centreline, as a closed path to fill. |
| `blob(cx, cy, rx, ry, {n, jitter, rot, seed})` | An organic ellipse as a path. `blobPoints` gives its points, to outline or shade it. |
| `contour(points, {w, seed, ...})` | An inked outline once round a closed shape, with a line weight that changes. |
| `closed(points)` | A smooth closed path through points. |
| `curve(points, step)` | Points of a smooth curve, to build your own shape. |
| `roundRect(x, y, w, h, r)`, `ellipse(cx, cy, rx, ry)` | Exact shapes for the polished finish. |
| `gradient(id, hex, {angle, strength})` | A `<linearGradient>` for a form, light to shade. |
| `clip(id, d)` | A `<clipPath>` from a shape, for shade and hatching to sit inside. |
| `wobblePoints(points, amp, seed)` | Moves points a little so straight edges stop being ruled. |
| `hatch(polygon, {angle, gap, jitter, seed})` | Shade lines clipped to a polygon, one path. |
| `ramp(hex)` | Five tones for one colour. |
| `mix(a, b, t)` | Blend two colours. |
| `defs({prefix, rough, grain, soft, seed})` | `-rough`, `-grain` and `-soft` filters. |

Filters are static. Do not animate `feTurbulence` per frame: a render gets slow and the look flickers.

## What the review looks for

Flaws found in a first inked figure, so look for them on yours:

- A part that floats: hair, an arm or a prop that does not touch the form it belongs to.
- Shade or hatching that spills past the outline (clip it).
- A hard edge on a shadow: the filter region was too small. `Ink.defs` sets a tall one.
- Hatching at one angle, one gap and one strength all over. Hatch only the shaded side, and let the gap widen toward the light.
- Eyes level and the same size, the head upright, the shoulders even: a pose that looks stamped. Tilt one thing.
- A face with a lopsided egg shape: a jitter above 0.08 on `blob`, or too few points. Use `n` 12 and jitter 0.03 to 0.06 for a head.
- A letter or a straight limb with a scalloped edge: `pressure` is too high for its width. Keep it under 0.1 for a letter and under 0.15 for a limb.
- A form seen through another: a layer drawn with opacity below 1 over a form with an outline. Use opacity 1 for any layer that covers something.
- A box that reads as a jar: its top face is too tall. Keep the top under a third of the front height.
- Lines that all end in the same point. Vary `taper` and `seed` per stroke.

Composition flaws, found by measuring the first character piece against the grid (`brand.py grid --size WxH` if the heyeddi-brand skill is installed; otherwise margins of 9% and lines at 38.2% and 61.8%):

- The focal point on the exact centre of both axes. Move it to a golden or third line.
- A fifth or more of the canvas empty floor or sky doing nothing. Move the camera closer or the horizon up.
- Two figures on one baseline, upright, with straight arms: bend the elbows, lean one figure, change one scale or height.
- A speech tail that points into a face. It points at the head from the side, above the eyes.
- A lockup where the mark almost touches the wordmark: keep a gap of at least the E's stroke width times 2.
- A concept nobody asked for. A logo or mascot idea you made up is a proposal: name it as one, and ask what the mark should say.

## By subject

- **Logo.** A logo is read at 32 px and printed in one colour, so it has few marks: lint it with `--min-shapes 12`, not the illustration default of 25. Make two versions: the inked badge (outline, shade, glint) for large use, and a flat one (one or two colours, no hatching, no filter) that still reads small. Letters are strokes from `Ink.stroke` with `pressure` under 0.1, or the type is set in a real font; a hand-wobbled letter looks like a mistake at small size. Never ship a logo as cleared: no search for similar marks was done.
- **Character.** Head is a blob with a jaw, not a circle. Eyes: white shape with a lid line, iris, pupil, one highlight. Brows and mouth are tapered strokes. Hair is 6 to 20 tapered strokes with a shade mass under them. Hands are simple, with a clear thumb. Clothing: two or three fold lines at joints, shade on the side away from the light.
- **Animal.** Draw the skeleton line first (spine, limbs), then mass around it. Fur is edge strokes and a few inner strokes, not texture over the whole body.
- **Plant.** One main curve, leaves along it at changing angle and size, a vein line per large leaf, shade on the underside.
- **Object.** Straight edges are fine for a made thing: wobble 0.5 px, add a bevel highlight on the lit edge, a contact shadow.
- **Scene.** Three depth layers. Far layers: lighter, less contrast, fewer lines. Near layers: darker, more lines. The subject sits in the middle layer.

## For video

- **Key poses first.** Draw and ink the two or three poses that tell the story, then tween between them. Do not ink every frame.
- **Rig once, ink once.** A character is a function that returns inked SVG, with a part per moving group (see `cartoon.md`). Ink each part before wiring the pivots. Inking after rigging moves joints.
- **Ink the held poses most.** Motion hides detail, a held frame shows all of it. Open a frame at the end of each hold.
- **Line boil is a choice.** If the style wants a hand-drawn shimmer, redraw the strokes with a new seed every 2 to 3 frames at 24 fps, chosen in code, never a per-frame filter.
- **Size check.** Ink at the render size. A 3 px line at 1080p is 1 px at a 360 px preview.
- **Cost.** The rough, the redraw and the ink are three pieces of drawing code. Budget for that before the build; see the cost gate in `heyeddi-images`.

## Checking it

```
python3 scripts/artist.py init <project>
python3 scripts/artist.py lint art/rough/rough.svg --stage rough
python3 scripts/artist.py lint art/ink/ink.svg --stage ink --check
python3 scripts/artist.py compare art/rough/rough.svg art/ink/ink.svg --check
```

`lint` counts marks against fixed numbers: at least 25 marks, at most 50% circles, rectangles and lines, at least 4 paths with real detail, at least 5 fill colours or any gradient, hatching or filter, more than one line weight, some shadow or fade. `compare` fails when the ink has fewer than half again as many marks as the rough, kept the same share of primitives, or added no fills or detail paths. Both run on an SVG file, or an HTML file with inline SVG. A drawing made on a canvas or in WebGL has to be exported as SVG to be counted.

Then the pixels, when Pillow and numpy are installed (the check is skipped, with a message, when they are not):

```
python3 scripts/artist.py render-check ink.png --rough rough.png --check
python3 scripts/artist.py sheet rough.png ink.png final.png -o art/sheet.png
```

`render-check` finds the subject by its difference from the corner colour, counts the tones in it (at least 6, so a render with no shade or highlight fails even when its SVG has the right tags) and compares the 100 px silhouette with the rough's (at least 50% overlap, so the pose did not drift). `sheet` puts the images and a flipped copy of the last on one picture: open that one file. Command-line helpers, each tried on a draft and an inked figure on one machine:

- `rsvg-convert -w 1000 in.svg -o out.png` renders an SVG without Chrome. Its output scored the same tones as Chrome's under `render-check` (32 against 29), including the blurred shadow, and it failed the draft correctly. Use it for the draft stage. Speed was not measured.
- `magick montage a.png b.png -tile 2x1 -geometry 400x400+8+8 out.png` makes a side-by-side sheet; `magick in.png -resize 100x100 -colorspace Gray -threshold 90% sil.png` makes the silhouette. `artist.py sheet` does the first without ImageMagick.
- `potrace` only extracts a silhouette: from `magick in.png -colorspace Gray -threshold 80% in.pbm`, `potrace -s -o out.svg in.pbm` gives one black shape with no colour, shade or line weight. It is a clean outline to clip shade to or to ink around, not a redraw, and `ink.js` is still needed. Do not trace the finished art.

A pass on all of these is a count, not a verdict. Open the picture, at full size and as a small thumbnail.

## What this does not do

- Painterly, photographic and realistic skin, fur or light. Code inking is vector and flat shading. Say so, and offer an image model.
- Any drawing nobody has looked at. The checks are counts.
- Copying a living artist's style or a named character. Do not.
- Anything from a reference the person did not provide or that has no licence. Say what was drawn from description.
