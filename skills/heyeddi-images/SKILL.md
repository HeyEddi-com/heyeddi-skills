---
name: heyeddi-images
description: "Makes finished still images from code, locally, with HyperFrames: posters, social cards, stat and quote cards, diagrams, charts from real data, app icons, shader art, lit 3D objects, backdrops, and hand-written HTML/SVG/canvas/WebGL stills. Checks the token cost first and says so when a model call would be cheaper. Use when asked to generate, draw, render, or mock up an image, poster, cover, card, chart, icon, or texture with code. Not for photographs or painterly art of real scenes (use an image model) and not for posting."
version: 0.6.0
product-version: 3.37.0
author: HeyEddi-com
---

# HeyEddi images

The finished PNG on this machine is the output. Same engine as `heyeddi-video`, one frame instead of a film. Posting is not part of this skill.

**On brand:** when the project has `.heyeddi/brand/`, its palette, type and logo rules win over this skill's defaults. If the heyeddi-brand skill is installed, it runs first: `brand.py gaps` for missing facts, `brand.py grid --channel <name>` for the numbers, `brand.py css` for the palette, and `brand.py check <svg or html>` after the render. This skill's own lint still decides clipping, overlap and pixel contrast. The words on the image come from the copywriter when the heyeddi-copy skill is installed (a headline of at most 8 words, a support line of at most 12). If the text does not fit, shorten it, never shrink the type.

## Blueprint first: one sentence in, a finished image out

The person gives one sentence. They do not pick a kind, a palette, a font or a size: you do. Before the cost gate, write the blueprint with `python3 ../heyeddi-video/scripts/blueprint.py` and follow `heyeddi-video/reference/blueprint.md` (in the sibling skill):

1. `blueprint.py new <dir>/blueprint.json --ask "<their words>"`, then fill every field: purpose, subject, setting, composition, light, camera, style, mood, palette, words, size, seed and the engine (`kind:<name>`, `custom`, `ink` or `model`). Palette and type come from `.heyeddi/brand/` when it exists. Design choices are yours; a missing fact is a question.
2. `blueprint.py check`, then explore at scale 1: two or three versions that differ in one group of fields, on one contact sheet.
3. `blueprint.py lock` the one that works. The final comes from the locked file: `blueprint.py spec <file> > spec.json`, then `images.py make --spec spec.json -o out.png --scale 2`.
4. A change request edits a copy of the blueprint: `blueprint.py diff old.json new.json --check` allows one group of changes per render.
5. Deliver the PNG with its blueprint and lock file. The same file and seed give the same pixels.

A series (a campaign, a set of social images) shares one base blueprint: only `short_description`, `subject`, `text` and `size` change between pieces.

## Cost gate (first, every time)

Code is cheaper than a model only when the same code makes many images. One-off art in hand-written code costs far more tokens than a model prompt: a detailed portrait drawn in code measured about 21,000 tokens, a model prompt is a few hundred.

1. A blueprint whose engine is a kind (`python3 scripts/images.py kinds`) goes straight to `make`. About 2,000 tokens with one look at the result.
2. Anything else: run `python3 scripts/images.py plan custom --code-bytes <planned size> --views 3`. Exit 3 means tell the user the estimate in one line and offer a model first. Build custom code only when the user still wants it, or when code is the point: exact text, real data, a template used again, no network, a repeatable file.
3. Never match words in the request to decide. The plan measures sizes.

## Anything drawn: draft, then ink

A subject drawn in code (character, animal, object, mascot, scene, illustration) comes out as circles, rectangles and one flat colour each: a rough, not a finished picture. Do not ship the first pass. Work as an artist and an inker would: a rough you open, then a redraw with real forms, tapered line work and light. The stages, the rules, the `ink.js` toolkit and the checks are in `heyeddi-video/reference/artist.md`; read it before the first mark. Posters, quotes, stats, charts and diagrams are layout work and skip this.

1. `python3 ../heyeddi-video/scripts/artist.py init <project>` writes `art/BRIEF.md` and copies `ink.js` into the project. Fill the brief: a missing fact is a question, not a guess.
2. Draw the rough, render it, open it. Then redraw and ink it, render, open it again.
3. `artist.py lint <svg> --stage ink --check` and `artist.py compare <rough> <ink> --check` must pass. They count marks against fixed numbers; they cannot say whether it looks good, so open the PNG.
4. Review and improve, at most three rounds: `artist.py review --rubric` lists the questions; `artist.py review art --finding "major: ..." --check` records a round and says ship, improve or stop. Never deliver a piece you would not sign as finished: at the limit, label it "not at the bar" and list what is left.
5. Cost: the draft and the ink are two drawings. Plan with `images.py plan custom --ink` so the estimate counts both.

## Before the first image

1. Needs the `video` package (`heyeddi-video` next to this skill) for Chrome, the lock and telemetry off. Then once per machine: `python3 scripts/images.py setup` (fonts and three.js into `~/.cache/heyeddi-video/images`; licences: OFL fonts, MIT three.js).
2. Read `reference/image-types.md` for what each kind is for and what code cannot do.

`scripts/` paths are relative to this skill's folder: use the absolute path from elsewhere.

## Make a named kind

```
python3 scripts/images.py make poster -o out.png --set title="Ship small" --set palette=paper
python3 scripts/images.py make chart  -o out.png --set 'data=[{"label":"W1","value":12}]' --set unit=%
python3 scripts/images.py make icon   -o out.png --set glyph=spark --transparent --scale 2
```

- Kinds: poster, card, stat (one big number), quote, diagram (boxes and arrows from your nodes), chart, icon, backdrop, shader (aurora, plasma, marble), scene3d (knot, sphere, ico, torus). Palettes: ember, ocean, paper, forest, rose, or generated: `--set palette=hue:250:triadic:dark`. Fonts: inter, fraunces, space-grotesk, instrument-serif, jetbrains-mono. `images.py kinds` lists every parameter.
- `--scale 2|3` exports at more pixels (checked at 3200x1800 from a 1600x900 page). `--transparent` gives a PNG with alpha (checked).
- Same parameters give the same pixels.

## Hand-written image (after the cost gate)

1. `python3 scripts/images.py new <parent> <name> --size 1600x900`, edit `index.html`.
2. Fonts and libraries are copied into the project. No CDN, no Google Fonts.
3. `python3 scripts/images.py shot <project> -o out.png --size 1600x900`.

## Design checks (measured, not opinion)

`make` runs a layout and colour lint before it renders: clipped or overlapping text, margins, minimum size, spacing, hierarchy, and contrast measured on the real pixels under each text block. Errors fail the render. Type sizes follow the golden ratio and palettes can be generated in OKLCH. Rules and numbers: `reference/design.md`. Identity and mood stay with `taste-penpot` and `heyeddi-design`.

## Review and improve (every image, three rounds at most)

Every image goes through `python3 ../heyeddi-video/scripts/review.py`, not only drawn ones: posters, cards, charts, icons, textures, key frames. A passing lint says the layout is clean, not that the piece is good.

1. `review.py rubric --kind poster|logo|chart|card|character|scene|frame|general` prints the questions for that kind.
2. Open the render and the sheet it builds (full size, 25% and flipped). Answer every question from what you see.
3. `review.py round out.png --kind poster --finding "major: ..." --check` records the round: exit 0 ship, 1 improve, 2 stop.
4. On `improve`, fix the blocking findings, render again (an unchanged file is refused), review again.
5. At round three with a blocking finding open, deliver it labelled "not at the bar" with the open findings. Never present a piece you would not sign as finished.

## Look

A passing command does not show how it looks. Open the PNG every time. Defects that passed an early size-only check: a chart whose script failed (the title still drew), a hard line across an icon, a headline jammed against its subtitle. The lint now catches the third kind; it cannot say whether the image is good. Several images: build one contact sheet and open that once.

## Truth rules

- Text and numbers on the image come from the person, the repo, or their data. A chart draws exactly the data given.
- Anything you invent or imitate is labelled on the image. A code-drawn portrait "after" a painting says so.
- Code cannot make a photograph. Do not promise one. Say which parts code drew.
- Local only: no upload and no `hyperframes` commands that leave the machine (`video.py` refuses them; never pass `--describe`). No image model unless the person asked for one and was told it costs money and leaves the machine; then `blueprint.py prompt` writes the prompt and the person picks the model. This skill calls none.

## Not checked

- shader and scene3d need WebGL. A GPU is used when present; without one Chrome falls back to software and renders slowly. Both were checked only on this machine's hardware GPU.
- Path tracing is not part of a kind. A hand-written scene can use the `hyperframes` `path-tracing.md` reference, untested here.
- The diagram lays out by the column and row you give. It does no automatic layout and no edge routing around boxes.
- Sizes above 8000 px a side are refused.
