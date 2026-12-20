# Craft: grids, proportion and placement

For static artwork: posters, social images, covers, print. For app screens, spacing and layout rules are in `taste-penpot` `references/taste-rules.md`. For what the still-image lint measures, see `heyeddi-images` `reference/design.md`. Run `brand.py grid --channel <name>` to get the numbers for a size.

## 1. Start with the grid

A grid (in Spanish, a retícula) is the invisible structure every element snaps to. It makes pieces look related without anyone noticing why.

| Grid | What it is | Use |
|------|-----------|-----|
| Margin box | An even border: 9 percent of the short side is the default here | Every piece. Nothing important outside it |
| Column grid | The margin box split into columns with gutters | Text-led pieces, posters, carousels |
| Modular grid | Columns and rows make cells | Layouts with images and text blocks, dashboards, posters with many parts |
| Baseline grid | Lines at the body line height | Anything with several text blocks, so lines align across columns |
| Hierarchical grid | A custom split from the content, not even columns | Editorial layouts. Needs a designer's eye |

Defaults: 4 columns on a phone-sized social image, 6 on a poster, 12 on a wide web banner. Gutter is half the margin. Count the columns before placing anything.

## 2. Proportion

- **Rule of thirds.** Divide the frame in thirds each way. Put the focal point on a crossing. Easy and safe.
- **Golden section.** Lines at 38.2 and 61.8 percent. A focal point on a golden crossing sits slightly closer to the middle than a thirds crossing. The still-image skill centres its main text block on the 38.2 percent line.
- **Golden ratio in type.** Each size is the last times 1.618. Headline to subtitle is 2.618.
- **Paper ratio.** The A series (A4, A3, A2) has sides in the ratio 1 to 1.414, so a piece scales to any A size without recropping.
- **Common ratios.** 1:1 (square), 4:5 (feed portrait), 9:16 (story, reel), 16:9 (video, slide), 1.91:1 (link preview).

Rule of thumb, not a law: golden and thirds both work. Pick one per piece and use it for every placement. Mixing them is what looks accidental.

## 3. Hierarchy: what is read first

A piece has one winner. Three levels at most.

1. **Primary:** the one thing to read first. The largest, or the highest contrast, or the most isolated.
2. **Secondary:** supports the primary. Clearly smaller (at least 1.4 times, the lint warns below that).
3. **Tertiary:** details, legal, URL. Smallest, quietest, still readable.

Hierarchy tools, strongest first: size, contrast, isolation (empty space around), position, weight, colour. If two items shout, one has to be quieter.

## 4. Placement

- **Focal point.** Put the primary on a thirds or golden crossing, or on the grid axis. Not floating.
- **Alignment.** Every element shares an edge with another, a column line, or the margin. Left alignment is the strongest edge. Centre works for short, formal pieces.
- **Optical alignment.** Round shapes (O, circles) overshoot a straight edge by 2 to 3 percent to look aligned. A large letter next to a margin looks indented by its side space: pull it out a little.
- **Proximity.** Related things sit close. Unrelated things sit far. Space between groups is at least twice the space inside a group.
- **Reading path.** Western readers scan from top left. A poster follows a Z (headline top left, image, call to action bottom right). A text page follows an F.
- **Logo.** One corner, always the same one in a series. Bottom left or top left is typical. Never beside the headline fighting it.
- **Safe zones.** Keep text out of the platform's own buttons and captions: a story's top 250 px and bottom 340 px, a thumbnail's bottom right corner. `brand.py grid --channel instagram-story` prints the box.

## 5. Space

- Empty space is a tool, not waste. A premium or calm brand uses more of it.
- A good start: at least a third of the piece empty. This is an assumption to test, not a rule.
- Crowded is the usual mistake. When unsure, remove an element.

## 6. Gestalt in practice

The eye groups by **proximity** (near means related), **similarity** (same size and colour means same job), **continuity** (items on a line read as a set), **closure** (a shape with a gap still reads as whole, useful in logos), **figure and ground** (what stands out against what), **common region** (a box around items groups them). Use one tool at a time. A box plus colour plus proximity for the same grouping is noise.

## 7. Balance, rhythm, unity

- **Balance.** Symmetric is calm and formal. Asymmetric balance, a big element offset by a small dark one, is livelier.
- **Rhythm.** Repeat spacing and shapes, then break the pattern once, on purpose, for emphasis.
- **Unity.** Three roles at most: one type pair, one accent, one image treatment.

## 8. Layouts that work

| Layout | Fits | How |
|--------|------|-----|
| Big type | A single strong message | One headline fills the width, a small line below, lots of space |
| Image and title | A product, a person, an event | Image takes 2 thirds, title in the clean third, over a calm area or a panel |
| Swiss grid | Information-rich posters | Strong left edge, 4 to 6 columns, size and weight for hierarchy, no decoration |
| Stat card | One number | The number is the primary at about 3 times the next size, with a one-line label |
| Quote card | A real quote | The text is the image, attribution small below. Quotes must be real and sourced |
| Carousel | A story in steps | Same grid on every slide, slide one is the hook, the last asks for one action |
| Series template | Regular posts | Fixed grid and logo place, only headline and one image change |

## 9. Print basics

- 300 dpi at final size (150 dpi is enough for very large posters seen from far away).
- 3 mm bleed beyond the trim edge. Keep text 5 mm inside the trim.
- Print is CMYK. Bright screen colours (vivid blue, green, orange) can look duller. Ask the printer for a proof for a big run.
- Rule of thumb for reading distance: 25 mm of letter height per 3 m of viewing distance.
