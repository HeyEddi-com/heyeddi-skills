# Intent signals

Goal: the moments when a company is more likely to need what you sell, and where each moment shows in public. This is the method behind intent-lead tools, using free sources.

## Common buying moments

| Moment | Where it shows in public |
|--------|--------------------------|
| Hiring for the job your product replaces or helps | The company's own jobs page, public job boards, a monthly "who is hiring" thread |
| A public complaint about the current tool | Reddit, Hacker News, X posts found by `/last30days` |
| A new leader in the buying role | The company's team or news page, a public announcement post |
| A funding or launch announcement | The company's blog or press page |
| A post asking for a recommendation in your category | Reddit, X, community forums |
| A competitor's price or policy change | The competitor's pricing page and changelog, dated |

Write the ones that fit this ICP under `## Buying moments`, and the public place for each under `## Where each shows`.

## Steps

1. Pick 2 to 4 moments. More dilutes the list.
2. Run `/last30days <moment phrase>` or read the named public pages.
3. For a company: add a row to `leads/leads.csv` through `heyeddi-gtm-leads` with `signals` as `<moment> | <URL> | YYYY-MM-DD` and `signal_status=unverified` until the page is read.
4. For a person who posted: add the row through `heyeddi-gtm-outbound` with `trigger=post` and the post as `signal_url`. One person, one post.
5. List the rows handed over under `## Rows handed to leads`: count, file, date.
6. Under `## Not used`, list signals dropped and why: private, locked, older than 30 days, future dated, person research.

## Never

- Read who liked or commented on a competitor's post through a login, or build a list from it. It is private-network data and against the lead book's rules.
- Guess an email or pull one from a post.
- Send a message. Drafting is `heyeddi-gtm-outbound`.
