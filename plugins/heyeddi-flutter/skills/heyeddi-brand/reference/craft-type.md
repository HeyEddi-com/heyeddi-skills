# Craft: type and lettering

Type is half of how a brand sounds. For app type roles and the UI scale, see `taste-penpot` `references/taste-rules.md`. This file covers posters, social, covers, logos and print.

## Type, lettering and calligraphy are different jobs

| Job | What it is | Used for |
|-----|-----------|----------|
| Typography | Arranging existing letterforms (a font) | Almost everything |
| Lettering | Drawing the letters for one use | Logos, a poster title, a book cover |
| Calligraphy | Writing letters with a tool | Invitations, one-off art |

An agent does typography well. For lettering, it can start from an open-licence font, outline it, and adjust shapes and spacing by hand in SVG. That gives a distinct, ownable wordmark but it will not match a skilled lettering artist. Say that when offering it.

## Choosing a typeface

Match structure to personality. Type has a mood before it has a message.

| Family | Looks like | Feels |
|--------|-----------|-------|
| Old-style serif (Garamond, Georgia) | Soft contrast, angled stress | Warm, literary, trusted |
| Transitional or Didone serif (Baskerville, Bodoni) | Sharp contrast, vertical stress | Elegant, fashion, editorial |
| Slab serif (Rockwell) | Thick rectangular serifs | Sturdy, friendly, industrial |
| Grotesque and neo-grotesque sans (Helvetica, Inter) | Even stroke, neutral | Modern, plain, corporate |
| Geometric sans (Futura, Poppins) | Circles and straight lines | Clean, young, confident |
| Humanist sans (Gill Sans, Source Sans) | Calligraphic shapes | Friendly, readable |
| Monospace | Every letter the same width | Technical, honest, developer |
| Script and display | Decorative | Short uses only: a name, a title |

Test: set the brand name in the candidate at large size and at 12 px. It must stay legible and keep its personality.

## Pairing

- Two families at most. Often one family in two weights is enough.
- Pair for contrast in structure (a serif heading with a sans body), not for near-matches (two similar sans fonts look like a mistake).
- Match proportions: similar x-height and similar width so they sit well together.
- Give each a job: one for display, one for reading. Never swap them mid-piece.
- Check the font has every character the copy needs. For Spanish: ñ, á, é, í, ó, ú, ü, ¿, ¡. For other languages, check the language.

## Licence first

- Use fonts with the SIL Open Font Licence (Google Fonts, Fontsource, League of Moveable Type) unless the person has paid for another. Free to download is not the same as free for commercial use.
- Write the family, weights, source URL and licence in `visual.md` and in `assets.md`.
- Logos: convert text to outlines (paths) so the file does not depend on an installed font.
- Do not use a font whose licence you could not read. Say it is unverified.

## Scale

A type scale is a fixed set of sizes where each is the last times a ratio. It keeps pieces coherent.

| Ratio | Name | Use |
|-------|------|-----|
| 1.125 | Major second | Dense UI |
| 1.2 | Minor third | Text-heavy pages |
| 1.25 | Major third | Most app screens |
| 1.333 | Perfect fourth | Editorial, web marketing |
| 1.5 | Perfect fifth | Bold marketing |
| 1.618 | Golden ratio | Posters and social images (what `heyeddi-images` uses) |

`brand.py grid` prints the six poster steps for a size. Headline to subtitle should be 2.6 times.

Size floors: body text on a screen at least 16 px. Text in a social image at least 2.2 percent of the short side (about 24 px on a 1080 px image). Print body 9 to 11 pt. Legal text may be smaller but must stay readable.

## Setting the text

| Setting | Guideline |
|---------|-----------|
| Line length | 45 to 75 characters for reading (about 66 ideal). 20 to 40 on a poster or social image |
| Line height | Body 1.4 to 1.6 times the size. Display text 0.95 to 1.15. Long lines need more |
| Tracking (letter spacing) | Large display: slightly negative (about −1 to −3 percent). All caps and small text: positive (about +5 to +12 percent for caps) |
| Alignment | Left aligned, ragged right, for reading. Centre only for short, formal text up to 3 lines. Justify only with hyphenation and wide columns |
| Case | Sentence case reads fastest. All caps for a short label only, with added tracking |
| Weight | Two or three per piece. Heavier for the primary, regular for the rest |
| Numerals | Tabular (equal width) in tables. Lining in headlines. Old-style in running serif text |
| Emphasis | Use the real italic or bold of the family. Never fake it by slanting or smearing |
| Widows and orphans | Avoid a last line of one word. Rebreak or edit the copy (ask first) |
| Line breaks in headlines | Break by meaning, not by width: "Make it / on brand", not "Make it on / brand" |

These are rules of thumb. They are defaults to test against the actual piece.

## Kerning and spacing

- Kerning is the space between a specific pair of letters. Fonts ship with kerning, but check display sizes and logos by eye. Common problem pairs: AV, AT, To, Ty, LT, P., r,.
- Spacing by area: two straight stems (HI) need the most space, a straight and a round (HO) less, two rounds (OO) less, a diagonal next to a round the least. Equal area between letters, not equal distance.
- Check by blurring the image: if some letters pair into dark blobs and others leave holes, the spacing is uneven.
- In SVG, set `letter-spacing` and use `dx` per glyph, or outline and nudge paths.

## Lettering, step by step (for a wordmark)

1. Pick the base font from the personality table. Open licence.
2. Set the name in it large. Look for the three letters that define the look (often the first, one with a distinct feature, the last).
3. Choose one change that makes it ownable: a cut terminal, a ligature, a shared stroke, an altered counter, one letter replaced by a symbol. One, not five.
4. Outline to paths. Adjust the shapes. Keep stroke weight and contrast consistent across letters.
5. Space by area. Blur test.
6. Test small (16 px high), one colour, reversed, on a photo.
7. Save the SVG master with text outlined. Record the base font and its licence.

## Accessibility

- Contrast: see `craft-color.md`.
- Long all-caps, long italics and light weights on busy backgrounds reduce readability for everyone and most for people with dyslexia or low vision.
- Do not put essential text only in an image on the web. Add alt text or real text next to it.
