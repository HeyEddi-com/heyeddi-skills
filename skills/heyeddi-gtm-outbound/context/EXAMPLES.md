# Examples

## Request

"Message the people complaining about slow CI on Reddit and X."

## Do

Take the posts from a `/last30days` run, keep only public ones, add one row per person with `signal_url`, `trigger_date`, and region. Draft one Architecture B message per row in `outbound/drafts/<batch>.jsonl`, run `check_messages.py --check`, write the QA report, and hand the batch to the person who sends.

## Don't

Reply to every commenter in the thread, guess their work emails, or send anything.
