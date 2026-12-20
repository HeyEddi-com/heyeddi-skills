# Study, document, replicate

The method for anything new. A good designer does not invent a poster, a logo or a layout from nothing: they look at work that already succeeds at the same job, find out why it works, write that down, and build the new piece on the same structure with their own content. This file is that method, with a tool that measures the parts a number can tell.

## When to use it

- A kind of piece the brand has not made yet (a poster, an app icon, a data card, an explainer frame).
- A look the person names ("like Swiss posters", "like this one") or a competitor's look they want to meet or avoid.
- Your own result is correct and still looks weak. Measure it against something that does not.
- At `decide` freedom, pick the references yourself. At `propose`, bring two or three and say why. At `ask`, ask the person for one they like. See `freedom.md`.

## The four steps

1. **Pick two or three references for the same job.** Same kind of piece, different solutions. Check `reference/library/` first: what has been studied is already there. Sources: the person's own examples, museum and archive collections, public-domain or openly licensed work. Record where each came from.
2. **Analyse.** `python3 scripts/study.py measure <image> --text` prints composition and colour facts. Then look at it yourself and answer the questions below. The numbers say what is there; only you can say why it works.
3. **Document.** `python3 scripts/study.py document <image> --name <name> --source "<who, what, when>"` writes `.heyeddi/brand/references/<name>.md` with the measured block and a section of questions to answer in writing. The file keeps numbers and notes, never the picture, so copyrighted work is not stored.
4. **Replicate and verify.** Build the new piece on the documented structure with the person's content and the brand's colours and type. Then `python3 scripts/study.py compare .heyeddi/brand/references/<name>.md <your render>`. A measure outside its limit is a question: a deliberate break you can explain, or a mistake to fix. Log what you replicated and why with `brand.py log`.

## What is measured

| Measure | What it tells you | Limit in `compare` |
|---------|------------------|--------------------|
| `negative_space` | How much of the picture is the field it sits on. Strong work is often emptier than a first draft. | 0.15 |
| `colours`, `top_share` | How many colours carry weight and how much the biggest covers. | 2 colours, 0.15 |
| `centroid_x`, `centroid_y` | Where the visual weight sits, 0 to 1. | 0.12 each |
| `vertical_thirds_mass` | How much weight sits in the top, middle and bottom third. | not compared, read it |
| `left_alignment` | Share of content rows that start at one left edge. | 0.25 |
| `mirror_similarity` | How symmetric it is. | 0.15 |
| `detail` | Share of pixels on an edge: busy or reduced. | 0.04 |
| `contrast` | Darkest to lightest of the palette, compared as a share of the larger. | 0.35 |

`compare` takes a reference document or an image. It compares structure, not taste. A piece that matches everything can still be dull; a piece that differs on purpose can be better. Say which, in the note.

## What to write about each reference

The questions in the generated document are the work. Answer all of them in plain sentences:

1. The idea in one line.
2. What is looked at first, second, third, and what makes it so (size, contrast, position, colour, isolation).
3. Why this composition: what the empty space does, where the weight sits and why, what is aligned.
4. Why these colours: roles, how little of the accent there is.
5. How type makes hierarchy: sizes, weights, tone, place; how many faces.
6. The one rule it breaks on purpose, and what that buys. Good work usually keeps a rule almost everywhere and breaks it once.
7. What to replicate (structure) and what not to copy (the artwork, the maker's hand).

## What the first studies showed

From `reference/library/`, measured with the tool and read by eye. These are three examples, not a law.

- **One idea, said once.** Der Film is a word. Seconds is a box with a figure in it. The IBM mark is one cutting rule repeated. None needs a second idea.
- **Empty space is the main tool.** The Der Film poster is 85% empty field; Seconds is 58% paper. The first draft of most pieces has less.
- **Weight sits low or off-centre, close to a golden or third line.** Der Film's visual weight sits at 64% of the height (the golden line is 62%), with 61% of the weight in the bottom third. Not exactly on a line: near it, and moved by feel.
- **Few colours, and the accent is small.** Three colours plus a red used for facts, under 1% of the area. The accent is rare, so it reads.
- **One shared edge.** Every small line in Der Film starts at one left edge, a column line the large word ignores on purpose.
- **Form from contrast, not outline.** In Seconds the shapes are separated by thin gaps of paper. In IBM the form is the cut. Outlines and gradients are not required for form.
- **One deliberate break.** A cropped word, a lid at an odd angle, a figure that breaks the box. One, not five.
- **A break must still read.** Der Film crops a word the viewer already knows. A copied crop on a new word ("Ship" cut to "hip") fails. Before keeping a break, read the piece cold: every word and shape must be understood without the reference.
- **A strong figure carries the idea.** Chat Noir is one black figure on two thirds of the height, a halo, a lettering column beside it, a band it sits on, and one red repeated three times. The figure touches the words once, which ties picture and text.
- **Typefaces: one.** Hierarchy came from size and tone.

## About the golden ratio

Use thirds and golden points as places to put the main weight and test a result against, not as a proof. Claims that famous logos were built from golden-ratio circles are widely disputed, and designers such as Steven Heller and Paula Scher have said so. Grids drawn over a finished logo after the fact prove nothing. Our measurements agree with the cautious reading: strong work lands near these points, not on them. `study.py measure` reports the distance to the nearest point so you can see it.

## Limits

- The tool reads pixels. It cannot read meaning, type quality, wit, or whether the idea is good.
- It reads one image. Judge a system (a set of pieces, an identity) across several images.
- Sample size matters: three references describe three designs. Study more before writing a rule from them.
- Replicate structure. Do not copy someone's artwork, lettering or hand, and do not imitate a living artist's style so closely that the piece reads as theirs.
- Needs Pillow and numpy. Without them the tool says so and the written analysis still works.
