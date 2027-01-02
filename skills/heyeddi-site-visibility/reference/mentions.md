# Getting mentioned

A mention is another website naming the brand. Assistants answer "what is the best X" mostly from other people's pages, so your own site alone is not enough.

## What the evidence says

Treat all of it as correlation from companies that sell SEO or AI-visibility tools. None of it proves that adding a mention causes a citation.

- [Ahrefs, 75,000 brands](https://ahrefs.com/blog/ai-brand-visibility-correlations/) (2025-12): brand mentions on YouTube and across the web went with AI visibility far more than backlinks did.
- Google's May 2026 spam policy counts manipulating its AI answers as spam. Self-ranking "best of" pages and bought mentions are the examples reported.
- The [US FTC rule on reviews](https://www.federalregister.gov/documents/2024/08/22/2024-18519/trade-regulation-rule-on-the-use-of-consumer-reviews-and-testimonials) bans fake reviews and undisclosed insider reviews. Paid or gifted mentions must be disclosed.

## Skip free backlink lists

Videos and posts share lists of sites where anyone can add a "dofollow" link: profiles, directories, bookmarking sites. Do not work through them.

- [Google's spam policies](https://developers.google.com/search/docs/essentials/spam-policies) name low-quality directory and bookmark links, optimised forum links, and automated link creation as link spam.
- A profile you made yourself is not another site mentioning you.
- List a site only when buyers use it, or when it showed up in the searches below. Then fill in the profile properly.

## 1. Find the targets

1. Take the buyer questions from the pipeline. Add `best <category>`, `<competitor> alternatives`, `<competitor> vs`, `<problem> how to fix`, and `site:reddit.com <problem>`, `site:youtube.com <category>`, `site:github.com awesome <category>`.
2. Search each. Save every result URL to one file, one per line. Note which URLs came from which question.
3. Search the brand name too: those are the mentions you already have.
4. Run `mention_check.py`. Pass each other seller whose pages showed up with `--rival-domain`: their own lists are not targets. Competitor names are matched with their capitals, so write them as the companies do.

A search tool that refuses a site (Reddit often does) leaves a hole. Write that site under not checked and give the owner the query to run by hand.

A page that answers several buyer questions is worth more than one that answers one.

## 2. Work the results, easiest first

| Status | What to do |
|--------|------------|
| `unlinked` | Thank the author and ask for a link. They already know you. |
| `gap`, kind `list` | Ask to be added. Send what they need: one-line description, price, what you do that the listed ones do not, a free account to test. For an `awesome` list, follow its contributing file and draft the pull request. |
| `gap`, kind `review-or-directory` | The owner creates the profile, then asks real users for honest reviews. No reward tied to the rating. |
| `gap`, kind `article` | Write to the author with something new for that article: a number, a comparison, a correction. |
| `gap`, kind `community` | The owner answers the question with real help and says "I build <name>". Read the community's rules first. No new accounts made to promote. |
| `gap`, kind `video` | Offer the creator access and a demo script. A paid video is labelled as paid. |
| `encyclopedia` | Do not write your own Wikipedia page. It needs independent sources first. |
| `unread` | Open it by hand before deciding. |

Check each `unlinked` hit by eye: a common word can match a brand name.

Before you rank a target, check that people read it: stars and last update for a GitHub list, date and author for an article. A list with one star goes last, even when it accepts anyone.

With a URL only, there is no site repository: put the report where the owner can open it and never write it into another project's `.heyeddi/`.

## Find the people

Behind each page is someone who can mention you: a blogger, a magazine writer, a newsletter author, a video channel. `mention_check.py` lists them under `people`, with only the contacts their own page publishes.

Then search for people your buyer questions did not reach:

- `<category> newsletter`, `<category> blog`, `<category> podcast`
- `<problem> "written by"`, `<category> magazine`
- `"write for us" <category>`: sites that accept guest articles
- `<competitor> review`: people who already review this kind of product

Add their article URLs to the file and run the check again.

Keep a person only when all of these are true:

1. They published on this niche in the last 12 months. You read that piece.
2. Their readers include your buyers.
3. They publish a way to be contacted, or a contact page for their publication.

Write them to `.heyeddi/docs/gtm/site/people-<YYYY-MM-DD>.md`: name, publication, the article and its date, why it fits, the published contact, and `UNKNOWN` for what you did not find. These are personal data: git-ignore the file in a public repository, and remove anyone who asks or is in `leads/suppress.csv`.

Never guess an email address, buy a list, take an email from GitHub, or send the same message to many people. Each draft names their article and says what you add to it.

## Allies: write about each other

Another small company that sells to the same buyers and does not compete with you has the same problem. You can help each other with real work:

- a guide that solves one buyer problem with both products
- a guest article on each other's blog
- an episode on their podcast, or a joint talk or webinar
- an integration, with a page about it on both sites

Find them in the tools your buyers already use next to yours, and in `<tool> integrations` searches. Ask only when you have used their product and would recommend it without anything in return.

Do not swap bare links. [Google's spam policies](https://developers.google.com/search/docs/essentials/spam-policies) name excessive link exchanges, and partner pages that exist only to cross-link, as link spam. Say on the page that the two of you are partners, and mark a paid or traded link `rel="sponsored"`.

## 3. Make things people want to mention

Asking only works on pages that exist. These create new ones. Pick what the product can honestly support.

1. **A number nobody else has.** Measure something from your own product or a public dataset, publish the method and the data.
2. **A free tool.** A calculator or checker for the buyer's problem, usable without signup.
3. **An honest comparison page.** Say where the competitor is the better choice. Do not rank yourself first on a page you present as neutral.
4. **An open-source piece.** A library, action or template that gets listed and linked on its own merit.
5. **Your own videos.** Show the problem and the fix, with the brand in the title and description. `@heyeddi-video` makes them.
6. **Show up where writers look.** Podcast guesting, conference talks, and answering journalist requests.
7. **Partners.** Integrations get a page in the partner's docs or marketplace.

## 4. Who sends it

This skill lists targets and people, and writes drafts. `@heyeddi-gtm-outbound` drafts the one-to-one messages, `@heyeddi-gtm-content` writes the pieces in section 3. A person sends, posts, and submits.

## 5. Measure

Re-run in 4 to 8 weeks with the same file plus new search results. Compare the counts and re-ask the buyer questions. AI answers change between runs, so ask each one several times before calling it a change.
