# Visibility report format

Write `.heyeddi/docs/gtm/site/visibility-<YYYY-MM-DD>.md`:

```markdown
# Site visibility: <site> (<YYYY-MM-DD>)

## Targets
Repo path, build command, build folder, live URLs.

## Audit before and after
| Check | Before | After |
|-------|--------|-------|
| Errors | 7 | 0 |
| Warnings | 12 | 3 |

## Indexing
`site:` search results: which pages show, which do not. Date of the search.

## AI answers
| Buyer question | Who is cited | Our page that should answer it |
|----------------|--------------|-------------------------------|

## Mentions
Counts per status, the top targets, the people to contact, and the links to the mentions and people files.

## Fixed
One line per fix with the commit or PR link.

## Left as is
Each remaining error or warning with the reason.

## Needs you
Search Console, Bing, directory listings, robots decisions.

## Re-test
The buyer questions and the date to re-run (2 to 4 weeks).
```
