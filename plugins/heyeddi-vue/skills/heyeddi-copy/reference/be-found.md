# Be found, without more words on the page

Load for every public page: home, product, pricing, docs, post. A page nobody finds
helps nobody. Do this while writing, not after launch.

## One search per page

Write two lines under the four intent lines of `pain-first.md`:

```
Search:  what this reader types when the pain happens, in their words
Answer:  the one sentence on this page that answers it
```

Find the search in this order: search console data when connected, the reader's own
words in `messaging.md` or `.heyeddi/docs/gtm/icp.md`, a web search for the question
(read what the results answer). When it is a guess, mark it `Assumed:`. Never state
a search volume without a source.

## Where the words go

| Place | What it says | Size |
|---|---|---|
| `<title>` | What it is and who it is for, then the brand. Unique per page | 10 to 60 characters |
| Headline (`h1`, one) | The pain or the result. It may be bold and short | `pain-first.md` |
| Line under it | The plain name of the product type and its reader. This carries the search words | 18 words |
| Meta description | Who it is for and what they get. Not a copy of the headline | 50 to 160 characters |
| Section headings (`h2`) | Each makes sense when read alone | 6 words |
| Share card (`og:title`, `og:description`, `og:image`) | The pain and the fix, for someone who sees only the card | 1200 by 630 image |
| Picture text (`alt`, or a label on a canvas) | What the picture shows | one sentence |

The title and the line under the headline do the explaining, so the headline is free
to be memorable. Both must be true of the page.

## Readable without scripts

Headings, text, prices and links are in the HTML. Movement is added on top. Text that
exists only inside a canvas, a video or a script is invisible to most AI crawlers: put
the same words in the HTML.

## Data that describes the page

Add one `application/ld+json` block that repeats only what the page shows:
`SoftwareApplication` or `Product` for a product, `LocalBusiness` for a place,
`Organization` for a company, `Article` for a post. No price, rating, review or address
that the page does not show. Never invent one.

## What needs the owner

The canonical link, `og:url` and `og:image` need the real public address. When you do not
have it, leave them out and list them under Needs you. `example.com` never ships.
Search Console, Bing Webmaster Tools and directories are the owner's step too.

## More pages, not longer pages

List up to five questions this reader asks before paying: price, how it works, compared
with what they use now, whether it fits a case like theirs. Each one that needs more
than 40 words is a page of its own. Propose the list. Write those pages when asked.

## Never

Repeated keywords, hidden text, pages made only for search engines, fake reviews, or a
promise about ranking. New pages take weeks to show, and nobody controls the position.

## Check

One page: `@heyeddi-site-visibility` `site_audit.py --page <file> --check`.
`audit_premium.py --mode persuade` runs the same check. The whole site, with robots.txt and
the sitemap: `@heyeddi-site-visibility`.
