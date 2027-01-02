# Pain first, few words

Load for any page that must make someone act: home, product, pricing, launch,
campaign. People scan a page. They do not read it. Each screen gets one idea.

## Intent, before a word is written

Write four lines. Every string on the page must serve one of them.

```
Reader:  one kind of person, in one moment ("dentist's receptionist, Monday 8am, phone ringing")
Pain:    what goes wrong today, and what it costs them (money, time, face)
Fix:     what is different with the product, as something they can see
Action:  the one thing they do next
```

Find the pain in this order: the reader's own words in `messaging.md` or
`.heyeddi/docs/gtm/icp.md`, the persona's worry in `.heyeddi/product.md`, public
quotes from `@heyeddi-gtm-research`, then what the product visibly removes. When
it is inferred, mark it `Assumed:` and list it. Never invent a quote, a customer
or a cost.

## The order on the page

1. **Pain or result** in the headline. One of them, not both.
2. **Fix** in one line under it. It says what the product is and who it is for, in the
   words that person types into a search (`be-found.md`).
3. **Show it.** The product doing the fix, moving. This replaces the explanation.
4. **Proof.** One true fact with its source. No proof yet: leave it out.
5. **Action.** The same button as at the top. No sign-up address yet: the button opens
   the working sample on the page, and the missing link goes under Needs you.

Each later section answers one worry, in the same shape: the worry as a short
heading, the answer as a picture or a working piece, one line of text.

| Say | Not |
|---|---|
| "Four no-shows. Again." (clinic reminders) | "Better operations for your clinic" |
| "See who has not paid before you ship." (invoices) | "Powerful payment insights platform" |
| "Send your first reminder" (invoices) | "Get started" |

(Invented products. The left column names a moment the reader has lived. The right
column fits any company. Do not reuse these lines or their shape: find this reader's
own moment.)

## Word budget

| Piece | At most |
|---|---|
| Headline | 8 words |
| Line under it | 18 words |
| First screen, all text to read | 30 words, never over 45 |
| Section heading | 6 words |
| Any block of text | 25 words, never over 40 |
| Whole landing page | 450 words |
| Button | 4 words |

On 12 product sites measured in January 2027, half had 28 words or fewer to read on
the first screen, and only one had more than 45. The check leaves out navigation,
tables, buttons and form labels. It counts other text inside a product picture.

Over the budget: cut in this order. Repeats of the heading. Adjectives. Anything
the picture already shows. The second example. Detail a buyer needs later goes to
the docs, a pricing page or an expandable question, never into smaller type. Never add
text to this page for search engines: a question that needs a long answer gets its own page.

## Honest pain

- Name the situation, never the person. "Two bookings, one room" is fine. "You are
  disorganised" is not.
- No false urgency, no fear the product does not remove, no cost without a source.
- If the product only fixes part of the pain, say which part.
- App screens do not sell. There, pain first means: say what is wrong and what to
  press (`microcopy.md`).

## Check

1. Read only the headings and buttons. Is the story complete?
2. Cover the picture. Is the pain still clear? Cover the text. Is the fix still visible?
3. Swap in a competitor's name. If it still works, name a more exact moment.
4. Draft file: `copy.py check <draft> --short --check`. Built page:
   `visual-auditor` `audit_premium.py --mode persuade --check` counts the words on screen.
