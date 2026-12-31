# Blueprint: the written picture before the picture

A request such as "a poster for the launch" does not say where the light comes from, how the frame is cut, which colours are allowed or what the words are. When those stay unsaid, the result is decided by accident and every new try changes everything at once. A blueprint is one JSON file that says all of it. The person gives one sentence; you write the blueprint; the render follows the blueprint.

The method is the one Bria documents for its image models (short prompt, then a structured description, then a repeatable render, then one change at a time). Here it drives code renders first, and a model only when the person asked for one.

## The steps

1. **Ask.** Keep the person's words: `blueprint.py new <dir>/blueprint.json --ask "<their words>"` (add `--medium video` for a film).
2. **Expand.** Fill every field. `blueprint.py fields` lists them. Sources, in order: the person's words, `.heyeddi/brand/` (palette, type, imagery rules), the copy from the copywriter, then your own design choice. A design choice is yours to make: do not send the person a list of fields. A fact (a date, a price, a product name, a number) is never yours to make: ask for it.
3. **Check.** `blueprint.py check <file>` lists what is open. `none` is a valid answer when a field does not apply (the camera of a typographic poster).
4. **Explore.** Render small and fast: scale 1, two or three versions that differ in one group of fields, on one contact sheet. Open it.
5. **Lock.** `blueprint.py lock <file>` freezes the chosen version with its seed in `<name>.lock.json`.
6. **Render.** The final at full size comes from the locked file: `blueprint.py spec <file> > spec.json`, then `images.py make --spec spec.json -o out.png --scale 2`. A drawn or hand-written piece is built from the same fields. `make --spec` refuses a spec that leaves out a word or data parameter of the kind (`images.py kinds` lists them): otherwise the kind's sample text would be drawn. Put every one in `engine.params`, with `""` for no text.
7. **Refine.** A change request edits a copy of the blueprint, never the render by hand. `blueprint.py diff <old> <new> --check` fails when more than one group changed: change one, render, look, then the next.
8. **Deliver.** The file goes out with its blueprint and lock next to it, so anyone can make the same picture again or change one field.

## Fields

| Field | What it decides |
| --- | --- |
| `ask` | The request, word for word |
| `purpose` | Where it is used, who sees it, for how long |
| `short_description` | The whole picture in one sentence |
| `subject[]` | Each thing in the picture: `description` and `position` (words, or `[x, y, w, h]` from 0 to 1) |
| `setting` | Place, surface, background |
| `composition` | Where things sit and where the empty space is |
| `lighting` | `conditions`, `direction`, `shadows` |
| `camera` | `angle`, `lens`, `depth_of_field` |
| `style` | `medium` (photo, flat vector, ink, 3D, type) and `look` |
| `mood` | The feeling, in a few words |
| `palette` | 2 to 6 colours as `#rrggbb` |
| `text[]` | Words on the picture: `text` and `role`. Headline 8 words at most, support 12, label 6 |
| `avoid` | What must not appear |
| `size`, `seed` | Pixels, and the number that makes it repeatable |
| `engine` | `use`: `kind:<name>`, `custom`, `ink` or `model`; `params` for that engine |
| `seconds`, `shots[]` | Video only: each shot has `description`, `seconds`, `camera_move`, `action` |

Rules the check holds: no field over 30 words (a pile of adjectives does not steer a render), one headline, the shots add up to the length of the film.

## One look, many pieces

A brand is a set of values, not the sentence "make it look like us". Keep one blueprint per campaign as the base. A new piece copies it and changes `short_description`, `subject`, `text` and `size`; `lighting`, `camera`, `style`, `mood` and `palette` stay. `blueprint.py diff base.json new.json` shows that only those moved. In a film the look fields are written once and hold for every shot.

## Which engine

| The piece | `engine.use` | Then |
| --- | --- | --- |
| Poster, card, stat, quote, chart, diagram, icon, backdrop, shader, 3D object | `kind:<name>` | `spec`, then `images.py make --spec` |
| Layout no kind covers | `custom` | `images.py new`, built from the fields |
| Character, object or scene drawn in code | `ink` | The artist pass in `artist.md`; the blueprint fills `art/BRIEF.md` |
| A photograph or footage of the real world | `model` | Code cannot make it. Say so, name the cost and that it leaves the machine, and run `blueprint.py prompt <file>` only after the person says yes |

`prompt` writes one line per part in a fixed order, from the blueprint alone. It names no model and calls none.

## Not checked

- The check counts and matches; it cannot say whether the choices are good. The review loop (`review.py`) does that on the render.
- No model was called with a `prompt` output while this was written. How closely a model follows it is unknown here.
- Bria's own JSON format is not produced. The field names are close to it, not the same.
