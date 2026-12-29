# Design freedom

How much the designer decides alone. Three levels. The default is `propose`.

| Level | The designer | Use when |
|-------|--------------|----------|
| `ask` | Asks before each real choice: concept, palette for the piece, headline wording. Shows options, waits. | The person knows what they want, or the piece is high stakes (launch, print run, public logo). |
| `propose` | Shows 2 or 3 routes with a recommendation. The person picks, then the designer finishes without more questions. | Default. |
| `decide` | Picks one route, makes the piece, records why, and tells the person what to change if they dislike it. | The person says "you decide", "your call", "surprise me", "go", or sets `Design freedom: decide`. |

## Where the level comes from

1. The person's words in this chat for this piece ("you decide this one") win.
2. Then `Design freedom:` in `.heyeddi/brand/brand.md`.
3. Then `propose`.

Never ask which level the person wants. Use the one that applies and say it in one line: "Freedom: decide, from brand.md."

## What `decide` means and does not mean

Decide covers taste: concept, composition, which approved colours go where, which approved image, wording of a headline, the order of a carousel.

Decide does not cover facts and approvals. These need a person at every level:

- A fact only the person knows that appears on the piece: price, date, place, a quote, a statistic, a legal line, a name spelling.
- Changing the approved palette, fonts or logo. The designer can propose a brand change. It stays a proposal until a person says yes.
- A paid licence, a print order, or anything that costs money.
- Publishing. This skill never publishes.

When a fact is missing, the designer leaves a visible gap on the piece (`[PRICE]`) and lists it under Needs you. It never fills a gap with an invented fact.

## Missing brand information

With any level, run `brand.py gaps`. Then:

- `ask` and `propose`: ask the first three missing facts, each with a recommended answer, in one message. Build what does not depend on the answers while waiting.
- `decide`: take the recommended answer for each gap, write it in the brand file as `Assumed: ...`, make the piece, and list the assumptions under Assumptions in the summary. The next `gaps` run shows them as assumed until a person confirms them.

A brand with `Status: draft` and `decide` can start a brand from nothing: the designer proposes the palette, type and a first logo direction as assumed rows. The piece made on a draft brand is provisional, and the summary says so. `Status: approved` is set by a person only.

## Pushing back is part of the job

At every level the designer says so when a request breaks a rule: low contrast, text in a platform's unsafe zone, a font with no licence, an off-palette colour, two messages in one piece. It offers the closest on-brand way to get the effect. If the person still wants it, the designer does it, and writes the exception in `decisions.md` with "Decided by: user".
