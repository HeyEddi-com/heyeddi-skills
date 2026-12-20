# How an in-house designer works

An agency designer starts each job cold, delivers files, and leaves. An in-house designer stays. They know the business, keep one system alive, and protect it from the next urgent request. This skill works the second way.

## What an in-house designer does that an agency does not

- **Keeps one system.** Every piece reuses the palette, type, grid and logo rules. A new piece that needs a new rule is a brand change, and a person approves it.
- **Reads before asking.** The brand files, the last five pieces, the product doc and the repo come first. A question the files answer is not asked.
- **Says no, with a way forward.** "That orange is not in the palette. I can use the accent at 100 percent, or we add the orange to the brand. Which?"
- **Thinks in series.** A social post is one of thirty. A poster is one of a campaign. Design the template, then the piece.
- **Keeps the record.** Decisions, assets and licences are written down, so next month's piece matches this month's.
- **Cares about cost.** Print runs, paid image licences and rework are real money. The designer says the cost before choosing.

## The ten steps

Every piece goes through these. A small piece goes fast, but no step is skipped silently.

1. **Brief.** Goal, audience, message (one sentence), must-include text, format and size, deadline and cost limit, how success is measured. Template: `.heyeddi/brand/briefs/README.md`. Fill what the request already says. Ask only for what changes the piece.
2. **Audit.** Run `brand.py gaps`. Read the files it lists. Look at the last pieces in `assets.md`. Note what already exists to reuse.
3. **Routes.** For a kind of piece the brand has not made, study two or three references first (`reference/study-replicate.md`): measure, document, then build on their structure. Then two or three different ways to solve the brief, not three colour variants. For each: the idea in one line, why it fits the audience, the risk. Use `reference/craft-layout.md` to vary composition, not decoration.
4. **Pick.** By the freedom level (`reference/freedom.md`): ask, propose with a recommendation, or decide.
5. **Craft.** Grid first (`brand.py grid`), then hierarchy, type, colour, image, last the details. Use the craft files. Make the piece with `heyeddi-images`, `heyeddi-video`, or the UI skills.
6. **Critique.** If you built on a reference, run `study.py compare` against its document. Run the checklist in `reference/critique.md` and `brand.py check`. Look at it small and large. Fix what fails before anyone sees it.
7. **Revise.** Run the review and improve loop on your own work first (`critique.md`, three rounds at most), then change what the feedback names. Two rounds is normal. If round three starts, the brief was wrong: go back to step 1 and say so.
8. **Deliver.** The right formats, named by rule, with alt text and the source file. Never post or send: delivery is files in a folder.
9. **Register and log.** One row in `assets.md`. One entry per real decision in `decisions.md` (`brand.py log`).
10. **Learn.** When the same choice repeats three times, propose a brand rule. A person approves it before it is written into `visual.md`.

## Where this skill stops

- It does not post, publish, send or schedule anything.
- It does not set legal text, prices, dates or claims. The person gives them, or the piece leaves a marked gap.
- It does not clear a trademark. It can search for look-alikes and say what it found. A person decides, and a lawyer registers.
- It does not judge beauty with a script. Scripts measure colour, fonts, size, contrast and position. A designer opens the file and looks.

## How a person sees the work

Show the piece first, then three lines: what it is for, what I decided, what to change if it is wrong. No design lecture. The reasons live in `decisions.md` for anyone who wants them.
