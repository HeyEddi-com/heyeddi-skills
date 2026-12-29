# Reader first: write for someone who was not in the room

## The stranger test

Do this before and after every draft. `copy.py check` gives you the first-screen text.

1. Read only the first screen: the headline, the line under it, the first button. About 120 words.
2. Answer three questions from that text alone, without any outside knowledge:
   - **Who is this for?**
   - **What does it do, in words I already know?**
   - **What do I do next?**
3. If any answer is "I would have to guess", the first screen fails. Fix it before polishing anything else.
4. Ask someone who did not build it to do the same, when a person is available. One real stranger beats ten checks.

## Jargon: three kinds

| Kind | Example | What to do |
|------|---------|-----------|
| Inside words | "overflow mode", "sealed pipeline jobs", "primitives" | Replace with what happens: "When your GitHub minutes run out, jobs move to our servers." |
| Trade words | ATS, CI, runner, ICP, PR | Spell out on first use, or skip if this reader surely knows them. List them under "Known to this reader" |
| Coined words | "Forge", "Project Showcase", "operating spine" | Use only after the page has said what the thing is. Otherwise say what it is |

Rules:
- A name for a thing comes after the thing is explained, never before.
- One name per thing, always. Do not cycle: "review", "scan", "pass" for the same step confuses people.
- A code-style word (`runs-on`, `eddi-ci.yaml`) belongs in docs, not in a hero. If it must appear, show what it does first.
- Say what happens, not what the feature is called. "Findings point to a file and line" beats "Proof or silence".

## The plain-words table

`messaging.md` keeps a table: term, plain words, action (`explain`, `avoid`, `ok`). The copywriter builds it by reading the product's pages, docs, pull requests and config names and listing every word a newcomer might trip on. A person corrects it. `copy.py check` uses it to flag misses.

## Names

Write each product and the company the same way everywhere. "Hey Eddi" and "HeyEddi" on the same site look like two companies. The `Names` table lists the right form and the forms never to write. `copy.py check` flags them.

## Sentences

- One idea per sentence. About 12 to 18 words on average. Over 25 words, split it.
- Subject, then verb, then what happens. "The review cites the file and line." not "Citation of file and line is provided by the review."
- Active voice. The reader or the product does things.
- Concrete nouns. "Pull request" over "change". A number over "fast".
- Cut hedges and warm-up lines. Start with the point.
- Use the reader's own words. Read forum posts, support questions and reviews (`heyeddi-gtm-research` collects them) and copy their phrases, not ours.

## Reading level

`copy.py check` prints a reading score. Flesch ease of 60 to 70 is plain English. A technical page for developers can be lower, but sentence length should still stay near 15. The score does not measure clarity. It catches pages that are heavy by length and word size.

## Explain, then name, then detail

For anything new, in this order:
1. What it does for the reader, in one plain sentence.
2. A concrete example.
3. The name, if it helps them find it again.
4. The detail, for those who want it, one click further.

## Honest limits

Say what the product does not do yet, plainly, near the claims it limits. "Not answered yet: macOS runners" is honest, and it works better in plain words ("Mac and Windows jobs stay on GitHub for now").
