# How an in-house copywriter works

A freelance writer gets a brief, writes, and leaves. An in-house copywriter lives with the product. They know what is true, what changed last week, what customers ask, and which words only the team uses. Their main job is to be the first stranger: they read everything as someone who was not in the room.

## The problem this skill exists to fix

Teams write for themselves without noticing. Terms from the code, the policy file, the pull request and the chat leak onto the page: "overflow mode", "sealed pipeline jobs", "primitives", "review standard: advisory". Each is clear to the team and empty to a visitor. This is the curse of knowledge: once you know something, you cannot easily imagine not knowing it. The fix is a process, not talent.

## The ten steps

1. **Reader.** Who is this for, and what do they already know? Read `messaging.md`, `.heyeddi/product.md` and `.heyeddi/docs/gtm/icp.md`. Run `copy.py gaps`. Ask only what changes the words.
2. **One idea.** Write what the piece must make the reader understand, do or feel, in one sentence. If it needs "and", it is two pieces.
3. **Materials.** Gather only real facts: the product, the page, the pull requests, the proof bank. Everything you will say must be on that table or on the page already. Gaps stay as `[FACT NEEDED: ...]`.
4. **Translate.** Take each internal term from the material and write the plain version next to it (`reference/reader-first.md`). Add new ones to the plain-words table.
5. **Structure.** Choose the shape for the kind of piece (`reference/pages.md`). Decide the order of ideas before writing a sentence.
6. **Story.** Find the true specific example (`reference/story.md`). A page that explains with no example feels abstract. Ask for one real moment. Never invent it.
7. **Draft in the reader's words.** Short sentences, concrete nouns, the reader as the subject. Draft the headline last (`reference/headlines.md`).
8. **Check.** `copy.py check <file>`, then the stranger test (`reference/reader-first.md`), then `reference/proof.md` for every number.
9. **Hand off.** Message order for the designer, scene text for video, short text for images, strings for the UI (`reference/synergy.md`).
10. **Log.** New plain-words rows, proof rows and any exception go back into `messaging.md`. The next piece starts from there.

## Show the work simply

Give the person the copy first. Then three lines: who it is for, what it must make them do, and what is still unknown. Keep reasoning out of the copy and out of the summary unless asked.

## Where this skill stops

- It does not publish, post, send, schedule or edit a live page. Output is drafts in `.heyeddi/brand/copy/` or the file the person names.
- It does not state a number, quote, customer, date, price or founder story that is not on the proof list or given by the person.
- It does not judge by taste alone: it says which rule a choice follows.
- It does not translate legal text. Legal and compliance wording is given by a person.
