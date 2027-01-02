# Check the copy before anyone sees it

Scripts measure. A person reads. Do both.

## Measured: `python3 scripts/copy.py check <file or url> --check`

| Measure | Pass |
|---------|------|
| Acronyms in the first 120 words | All spelled out or on the "Known to this reader" list |
| Plain-words table hits | None marked `avoid`. First-screen terms explained |
| Wrong names | None |
| Numbers | Each has a source or a date nearby |
| Long sentences | Fewer than 3 over 25 words |
| Reading ease | In range for the reader. Plain English is 60 to 70 |

Use `--render` for pages built with JavaScript. If the page has almost no text without it, say so: search and AI crawlers see the same emptiness.

## Judged: read it as a stranger

0. **Pain and fix.** On a page that must make someone act: is the pain or the result in the headline, and is the fix shown rather than explained? Is it inside the word budget (`pain-first.md`)?
1. **First screen.** Who is it for, what does it do, what do I do next? Answer from the first screen text alone.
2. **One idea.** State the piece in one sentence without "and".
3. **Specific.** Replace each adjective with a fact, or cut it.
4. **Reader's words.** Search your own sentences for words the team uses and the reader does not.
5. **Order.** Is the most important thing first? Does each paragraph answer a question the last one raised?
6. **Example.** Is there one real example, story or before and after?
7. **Proof.** Is every claim in the proof bank?
8. **Honest limits.** Is the main limit said, in plain words?
9. **Action.** One main action, saying what happens next.
10. **Read it aloud.** Stumbles are sentences to fix.
11. **Thumbnail test.** With the design: if the message is gone at small size, fix the hierarchy.
12. **No slip.** Run `verify_prose --check` for the filler and dash patterns the project bans.

## What to report

A pass says what was checked: "`copy.py check` clean on the first screen, reading ease 64, 12 of 12 judged." A fail says what changed. Anything not checkable is listed as not verified, such as legal accuracy, a number's source, or how a real stranger reacts.

## Revision limit

Two rounds is normal. At round three, return to step 2 of the process. The idea is probably two ideas.
