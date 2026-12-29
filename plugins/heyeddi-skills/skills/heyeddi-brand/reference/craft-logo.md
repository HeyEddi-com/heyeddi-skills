# Craft: logos

A logo is a small, simple sign that must work smaller than a thumbnail and larger than a wall. It is the last thing to draw in a new brand: personality, palette and type come first.

## Types

| Type | What it is | Good when |
|------|-----------|-----------|
| Wordmark | The name set or drawn as letters | The name is short and distinct (most new brands start here) |
| Lettermark | Initials | The name is long or the brand is known |
| Symbol | A picture or shape alone | The brand is already known. Risky for a new one |
| Abstract mark | A shape with no literal meaning | The brand covers many things |
| Combination | Symbol plus wordmark | The common choice: the symbol can stand alone as an app icon or avatar |
| Emblem | Text inside a badge | Heritage, crafts, schools |
| Mascot | A character | Friendly, consumer, kids, gaming |

Default for a new brand: a wordmark, with an optional simple symbol for small sizes.

## A good logo is

Simple, memorable, distinct, flexible and fitting. Test with five questions:

1. Can a person redraw it from memory after seeing it for five seconds?
2. Does it still read at 16 px?
3. Does it work in one colour, and reversed on a dark ground?
4. Would it be mistaken for another brand in the same field?
5. Does it match the personality words?

## Process

1. **Brief.** Name, what the brand does, audience, personality, the three looks to avoid, where the logo appears (app icon, sign, print).
2. **Field check.** List how competitors' logos look: shape, colour, type. The new logo should differ on at least two of the three.
3. **Words to ideas.** Write 10 words for what the brand is. Pick 3 ideas that could be shown with shape: a letter form, negative space, a simple object, a motion.
4. **Thumbnails.** Draw at least 10 rough shapes small. Pick 3.
5. **Three directions.** Build each as SVG on a grid, in black on white only. No colour yet. Colour hides weak shapes.
6. **Choose.** By freedom level. State the recommendation and why.
7. **Refine.** Geometry, optical corrections, spacing by area, consistent stroke.
8. **Add colour and test** (below).
9. **Package** (below).
10. **Check for look-alikes** (below).

## Construction

- Build on a grid: a few circles, 45 degree and right angles. Reuse the same corner radius and stroke weight everywhere in the mark.
- Few parts: if it has more than 3 shapes or 2 ideas, cut.
- Use negative space as a shape when it helps (a gap that forms a letter or an arrow).
- Optical, not mathematical, balance: triangles and circles need to overshoot a baseline slightly to look level.
- Avoid: thin lines that vanish when small, gradients that need a screen, drop shadows, and effects that only work in colour.
- Never use stock clip art or a generic swoosh. Never copy a known mark.
- Text in the mark is outlined to paths.

## Tests

| Test | How | Pass |
|------|-----|------|
| Small | Scale to 16 px high | Still recognisable |
| Squint or blur | Blur the image | The overall shape holds |
| One colour | Black on white, then white on black | No info lost |
| On colour | On each palette ground and on a photo | Readable, or a rule says when to use a panel |
| Distance | View at a tenth of the size | Still distinct |
| Contrast | `brand.py contrast` on the logo colours and the ground | At least 3 to 1 |
| Grid crop | Crop to a circle and a rounded square | Nothing important cut |

## Variants and files

A logo set holds:

| Variant | Use |
|---------|-----|
| Primary (horizontal) | Default |
| Stacked | Square or narrow spaces |
| Icon or symbol | Avatar, favicon, app icon |
| One colour, dark | Print, stamps |
| Reversed (light on dark) | Dark grounds |

File names follow a pattern: `<brand>-logo-<variant>-<colour>.svg`, for example `acme-logo-primary-color.svg`. Export:

- SVG master with text outlined.
- PNG with transparent background at 1x and 2x.
- Favicon: SVG plus 32 and 180 px PNG (the 180 px is the Apple touch icon).
- App icon: 1024 px square, no transparency, no text, important shapes inside the middle 80 percent (the system rounds the corners).
- Avatar: 800 px square, mark inside the middle 70 percent so the circle crop keeps it.
- Open Graph: the logo on a 1200 by 630 card.

Record every file in `assets.md` and the logo file paths in `visual.md`.

## Clearspace and minimum size

- Clearspace: a margin around the logo equal to a key letter's height (the first letter, or the symbol's width divided by 4). Nothing enters it.
- Minimum size: find the width where the smallest detail is still 1 px at 1x, and where print stays clear (about 15 mm wide as a start). Write the value in `visual.md`.
- Misuse list: stretch, rotate, recolour outside the palette, add shadows or outlines, place on a busy photo, redraw in another font.

## Look-alike check

This is not a trademark search, and nothing here replaces one.

1. Search the web and image search for the name plus the words for the mark.
2. Reverse image search the SVG exported as PNG.
3. Note anything close and say so to the person.
4. A person runs the free trademark databases for their market (USPTO, EUIPO, WIPO Global Brand Database) before adopting the mark. A lawyer handles registration.

## What to tell the person

Say what the agent did and did not do: "Three SVG directions with open-licence type, tested small and in one colour. Not done: trademark clearance, and hand-drawn lettering." Then the recommendation.
