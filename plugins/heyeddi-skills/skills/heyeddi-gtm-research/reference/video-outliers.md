# Video outliers

Goal: find which videos beat their own account's normal result, and why. A video with 200k views on an account that gets 190k is not an outlier. One with 40k on an account that gets 2k is.

## Steps

1. Pick 5 to 15 accounts the ICP watches. Put them under `## Accounts` with the platform and why each fits.
2. For each account, open the public profile and collect at least 12 recent videos: account, URL, views, date, and the first line said or shown (`hook`). By hand, or from a `/last30days` run on the topic.
3. Save one CSV with the columns `account,url,views,date,hook`. Views may be `12,400`, `12.4K`, or `1.2M`.
4. Run `python3 scripts/outliers.py <file.csv> --factor 3 --min-posts 5`.
   - `ratio` is views divided by the account's median.
   - Accounts with fewer posts than `--min-posts` are listed under `too_few_posts` and not scored.
   - Rows with unreadable views and repeated URLs are counted under `skipped`.
5. Watch each outlier, or read its transcript when the platform shows one. Write `## Why they worked`: the hook, the first 3 seconds, the format, the one idea, the call to action.
6. Under `## Hook patterns`, name patterns that appear in 3 or more outliers. Fewer is a note, not a pattern.
7. Under `## Posts to make`, write at most 5 ideas in our own words, each with the outlier URL it came from.
8. Under `## Limits`, say how many posts and accounts the table rests on.

## Honest limits

- Views are what the page shows on the day read. Record the date.
- A small sample finds patterns that are noise. Say the sample size.
- A viral video shows what worked for that account. It does not show it will work for yours.
- Never copy a video's script, footage, or sound. Use the pattern.

Local video making is `heyeddi-video`. Posting is a person's job.
