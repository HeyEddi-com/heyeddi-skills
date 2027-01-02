# Pages and pieces: the shape of each

Choose the shape, then write. Every piece answers: who is this for, what does it do, what do I do next.

## Home or product page

Pages that must make someone act follow `pain-first.md`: the pain, the fix shown
working, one action, and a word budget. The list below is what a page may contain. Most
pages need five of these, not eleven. Cut every item that answers no real worry.

Order, top to bottom:
1. **Headline and one line** (`headlines.md`). Who it is for and the result.
2. **Main button** and a quiet second one.
3. **Proof near the top:** a number with its source, a quote, or "used by" with permission. One line.
4. **The problem** in the reader's words, one or two short sentences. Skip it when the headline already says it.
5. **How it works:** three steps, one sentence each, with a picture.
6. **A worked example** or before and after (`story.md`).
7. **What you get:** four to six items, each a result, not a feature name.
8. **Price in plain terms**, or the link to it, with what is free.
9. **Honest limits:** what it does not do yet.
10. **Questions people ask,** five at most.
11. **The same main button.**

A page that starts with status chips, settings or internal labels fails the stranger test. Put those in the product, not the hero.

## Multi-product site (company home)

- One sentence on what the company does, and the same sentence in the page title.
- Group products by the job they do for the reader, not by their internal status. Show status as a short plain tag: "Available now", "In beta", "Coming soon".
- Each product card: what it is in one plain sentence, who it is for, one link.
- Do not promise a theme ("define, price, build and sell") unless every card shows it. Otherwise say plainly that the company makes several products and consulting.
- An about page or section: who is behind it, why, and what you will not do. Ask for it (`story.md`).

## Pricing page

- Say who each plan is for, in plain words.
- Show what is free, what is paid, what it costs for a typical customer (an example with numbers).
- Say what happens when money or limits run out.
- Compare to alternatives only with sources (`proof.md`).
- Say what is not included.

## Docs and how-to

- Title says the task: "Run your first review".
- Steps are numbered, one action each, with the expected result after each.
- Code and file names appear here, with a plain line before each ("This file sets your review rules").

## Release notes and changelog

Written for the user, not the team.
- Start with the change in the user's terms: "Reviews now wait for your tests to pass."
- Then why it matters, then how to use it.
- Link to the pull request for those who want detail.
- No internal ticket names or module names.

## Pull request description (outward-facing)

What changed for a person, why, how to check it, and what could break. See `reference/synergy.md`.

## Email

- Subject: the reader's benefit or question, under 50 characters.
- First line: why this email, for this person, now.
- One idea, one button. Plain text first, then design.
- Never claim a relationship that does not exist. The sender's name and address are the sender's own.

## Social caption

- First line is the hook, and it must work as a preview. Before the "see more" cut it needs the idea.
- One idea. A real fact or example. One action.
- Platform voice follows `.heyeddi/product.md`. Hashtags: a few relevant ones, not a block.
- The design piece (`heyeddi-brand`) carries the visual. The caption does not repeat the image text.

## Video script

- 130 to 150 words a minute spoken, so a 30-second video is about 70 words.
- Hook in the first 3 seconds: the result or the problem. Never the logo.
- One idea. Each scene has one sentence on screen and one spoken line.
- On-screen text is shorter than the voice, never the same text.
- End with one action. Give the scenes to `heyeddi-video` as a list: scene, spoken text, on-screen text, seconds.

## Text inside images

- A headline of at most 8 words, readable at thumbnail size. Smaller lines at most 12 words.
- Give `heyeddi-images` the exact strings. Check line breaks by meaning.

## Alt text and captions

- Alt text says what the image shows and why it is there, in one sentence, for a person who cannot see it. Not "image of".
- Decorative images get empty alt text.
- Video gets captions that match the speech.

## About page, bio and one-liners

- One-liner: "[Product] helps [who] [do what], so they [result]." Then rewrite until it sounds like a person.
- Bio: who, what you do, one proof, one way to reach you.

## Error, empty and success messages

See `reference/microcopy.md`.
