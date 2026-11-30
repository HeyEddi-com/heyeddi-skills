# Content engine playbook

Distilled from Book 03, *LinkedIn Content Engine*. One section per stage: the decision, the rules, the common mistakes, and when it is done. Files land in `.heyeddi/docs/gtm/content/`. Templates live in `templates.md`. Shipped work as a source: `shipped-to-posts.md`.

## Before you start

- Read `.heyeddi/docs/gtm/icp.md`, `positioning.md`, `offer.md`, `channels.md` and `scoreboard.md` when present. Reuse them. Do not rewrite them here; `heyeddi-gtm` owns them.
- Core files missing: build the content files anyway, mark gaps `[NEED_DATA: question]`, and say in the summary that `heyeddi-gtm` should fill the core.
- Read the product itself: README, website copy, docs, changelog. Facts come from files, PRs and releases you can link, never from memory.
- The agent drafts. It never posts, schedules, comments or replies. Posting connectors come later and stay behind a human approval.

## 1. Positioning for content (`content/voice.md`)

**Decision.** Who the posts are for and against, the category a buyer would type, how we speak about results, and which claims are banned.

**Rules.**
- Start from competitive alternatives and unique attributes (Dunford). Copy them from `positioning.md` when it exists.
- Write who it is against. Exclusions stop the drafting agent from chasing adjacent rooms and give QA a reason to reject.
- Name the category in buyer language: what a buyer types into a search box, not what impresses investors.
- Proof posture: named metrics only with a source and permission; mechanisms when no metric exists; anonymized patterns for sensitive stories; opinion marked as opinion.
- Write at least three banned claims concrete enough to fail a draft in ten seconds. "Don't overclaim" fails that test. "No unsourced percentages" passes.
- Keep a short list of words we use and words we never use. Pin one good post and one almost post.
- Decide who posts: founder profile, engineer or seller profiles, company page. Write the pillar split per author.
- Swap test: replace the product name with a competitor's. If the draft still works, it is not positioned.
- Freeze v1 for fourteen days. Disagreements go to a changelog list. A legal or compliance ban ships at once as a logged exception. A launch claim gets a dated addendum with an expiry.

**Mistakes.** Posts that could be any brand. Inflated claims with no proof posture. A vanity category that draws agencies instead of buyers. Rewriting positioning mid-batch. Adjective fog ("modern", "innovative"). Nobody owns the profile.

**Done when.** For and against are filled, the category is in buyer words, three or more banned claims and a proof posture exist, both word lists and the exemplar pair are pinned, who posts is decided, and a stranger could reject an off-brand draft using only this page. Unknowns say NEED_DATA; nothing is invented.

## 2. Audience pains and proof (`content/library.md`)

**Decision.** Which raw material drafts are allowed to use.

**Rules.**
- One row per fact, with an ID: `PAIN-`, `DESIRE-`, `OBJ-`, `PROOF-`, `HYP-`, `TRAP-`. Each row has a statement, a source you can open, and a public flag: green (public), yellow (needs approval), red (internal only).
- Write pains as job stories: "When [situation], I want to [motivation], so I can [outcome]." Hate is a mood. A lost context is a job.
- Mine real sources: sales and discovery notes, support tickets, public posts by buyers (paraphrase, no handles or screenshots without consent), win/loss notes, recorded calls, bills, dashboards, changelogs.
- In a repo, mine issues and discussions from users (pain and objection rows), the changelog, docs FAQs, and merged PRs and releases (proof rows with a link).
- Plans are `HYP-` rows. They may appear as "testing" or "planned", never as results.
- Check gaps with Sheridan's Big 5: cost, problems, comparisons, reviews, best-of. Comparisons hold most objections.
- Fifteen rows is a floor. Filter every row through for and against. Keep a few `TRAP-` rows to show what is too broad.
- Drafting uses green rows, yellow rows only with a human checkbox, red rows never.
- Keep it alive: add two rows a week, archive one that proved generic.

**Mistakes.** Rows without sources (memory is not a source). Only pains, so drafts complain and never resolve. Plans filed as proof. Quoting strangers by handle. Generic pains ("meetings are bad").

**Done when.** Fifteen or more rows across pain, desire, objection and proof; every row has a source and a flag; at least one real source mined for five rows; Big 5 gaps written down.

## 3. Pillars and formats (`content/pillars.md`)

**Decision.** Three to five recurring themes and the formats each may use.

**Rules.**
- A pillar is an audience job, not a product feature. "Pull requests that wait" holds many angles. "Skips lockfiles" holds one.
- Five rhetorical formats: story, teardown, how-to, opinion, proof. Pick by the job of the post, not by what you have not done lately.
- Platform formats say how a post travels: LinkedIn text, text plus one image, document carousel, native video, article or newsletter, X post or thread, short blog post, changelog line.
- Stress test each pillar: positioning (obeys for and against), library (three or more rows), angles (three angles without a repeated hook). Fail one: merge, feed or delete.
- Delete pillars that fit any SaaS ("leadership lessons", "mindset Mondays").
- Map at least ten library rows. Orphan rows need a pillar or deletion. A pillar with no rows needs proof or a cut.
- Each pillar lists off-limits angles, so the drafting agent does not drift politely.
- Launches ride existing pillars. They never get a pillar of their own.
- Calibrate once: file five candidate angles under pillars. Misfiles mean fuzzy definitions; fix them before drafting at volume.

**Mistakes.** Features as pillars. Twelve pillars. Format soup. A vanity pillar that earns applause outside the ICP. Pillars with no rows. A launch pillar.

**Done when.** Three to five pillars in audience-job words, two or more formats each, one example angle each, ten or more rows assigned, no "any SaaS" pillar.

## 4. Atomization (outlines)

**Decision.** Which assets become which posts, and which posts are twins to kill before drafting.

**Rules.**
- Chain: source asset → ideas → angle (who cares, what is at stake) → hook → body with proof → CTA.
- SOP: name the asset and its date; extract 8 to 15 idea bullets with no prose; drop ideas that fail positioning; assign pillar and format; write the angle; write three hooks and pick one; attach proof row IDs or mark NEED_PROOF; pick a CTA from the allowed list; read all hooks cold; hand off.
- Two posts may share a parent idea only if angle, hook and format all differ. Swapped word order is a twin.
- Pick assets that are real and dated, hold situations, objections or mechanisms, yield five angles without stretching, and have proof. A thin asset may yield one post. Atomization is a tool, not a quota.
- Rotate CTAs: comment prompt, checklist offer, "reply if you want the sheet", link to a deeper teardown, a direct ask only on proof posts that earned it.
- Stop at outlines a stranger could draft from without calling you. Unused hooks go to a hook bank. Rejected twins go to a twin graveyard with a one-line reason.
- Track outline to approved post. Twenty outlines and two approvals means the problem is upstream.

**Mistakes.** Five identical posts. Hooks without proof. Plans written as results. Every post asks for a sale. One leap from asset to ten finished posts. Calling duplication "a series".

**Done when.** Five or more distinct outlines from one real asset, each with pillar, format, proof IDs or NEED_PROOF, and CTA type; the twin rule applied.

## 5. Drafting agents

**Decision.** What a draft may say, and what stops a run.

**Rules.**
- Every run is a ticket: pillar, format, angle, proof row IDs or source URLs, banned claims, CTA type, voice version, channel. A blank field means the run does not start.
- Refuse to run when proof is missing or the pillar is not on the map.
- Load `voice.md`, `pillars.md` and two approved exemplars as files, not as a paraphrase.
- Write three hook options, then choose. A hook may only promise what the body's proof pays off.
- Output: hook options, the draft, a claim-to-proof map, and uncertainties. Keep the uncertainties visible.
- Every factual claim points to a proof ID or a source link, or is marked opinion. NEED_PROOF is a win: the system refused to lie.
- Editors may delete a claim or mark NEED_PROOF. Adding a factual claim needs a proof ID in the same edit.
- Autonomy level 0 (draft only) or 1 (propose a batch). Drafts land in `content/drafts/` with `status: draft`.
- If single-pass drafting keeps inventing, split it: a hooks pass, then a body pass bound to the same proof and allowed no new facts.
- Version the prompt pack: date, change, why (usually a QA tag pattern). Log it in `qa.md`.

**Mistakes.** A fake founder story because proof was optional. Plans leaking in as results. Generic openers with no ban list loaded. One hook. Editor-added numbers. A run with empty proof.

**Done when.** Five on-pillar drafts, each with a claim map, three hooks, no invented metric or story.

## 6. Editorial QA and voice (`content/qa.md`)

**Decision.** Pass, revise or kill for each draft, with marked edits.

**Rules.**
- Voice minimum: words we use, words we never use (brand-specific words only; the general hype list lives in the prose rules, so do not copy it into `voice.md`), short sentences, operator point of view ("I" or "we", "you" is the reader), specific falsifiable hot takes only, exemplars pinned. Run the repo's prose rules (`PROSE_ANTI_SLOP`, `verify_prose --check`) when present.
- Detectors: generic openers, no named nouns, invented vulnerability, bait questions with no thesis ("Agree?"), hashtag stuffing (default none, at most one or two), claims without proof or opinion mark, plans as results, banned words.
- Hard fails: banned claims, invented proof, unsourced metrics, plans written as results, generic openers left in, off-pillar applause bait, a claim about shipped work with no PR or release link.
- Soft fails: typos, minor tone. Mark and revise.
- The agent runs the checklist and records the result. Only a human marks `qa_passed`.
- Keep a known-bad suite of three drafts (one unsourced metric, one plan as result, one filler) that must fail every run. A gate that never fires is decoration.
- Tag every edit: generic opener, banned claim, missing proof, unsourced metric, plan as result, weak CTA, off-pillar, tone drift. The top tag each week becomes the next prompt-pack fix.
- Track approved over drafted. About half is a fair start for a new engine.
- Never sample factuality or banned claims; those stay at 100%. An AI critic is not a gate until it fails the known-bad suite every time.

**Mistakes.** Everything passes (vague checklist). Everything fails (typos treated as fabrication). Voice drifts (no exemplars). Hashtag habit. Approvals with no logged edits. "Directionally true" metrics.

**Done when.** Voice minimum and checklist written, hard fails explicit, five drafts through QA with visible edits, the known-bad suite fails, no approved draft holds invented proof.

## 7. Calendar and batching (`content/calendar.md`)

**Decision.** When drafts are made, how many, and what may be scheduled.

**Rules.**
- One factory block a week, about ninety minutes: outline (20), draft (25), QA (30), schedule from buffer (10), buffer count and top edit tag (5).
- Status chain: `idea → outlined → drafted → qa_passed → scheduled → published → measured`. Schedule only `qa_passed`.
- Buffer math: drafts per week = posts per week ÷ approval rate, plus surplus. Three posts at 50% approval needs six drafts to stay level and eight to grow the buffer.
- Buffer below the floor: pause new ideas and finish QA. Buffer at zero: skip publishing rather than ship a pre-QA draft.
- Calendar fields: date, pillar, format, channel, status, proof, owner, approver, link, notes. Mix pillars on purpose. Leave two slots a month for timely posts that still pass QA.
- One primary platform; the rest are ports with their own format rules and the same proof.
- Platform rules: use native schedulers or approved partner tools. No bots or browser extensions that automate activity. No automated replies on X.
- Engage block is separate from the factory. Handoff: the person named on the post replies, within one business day for a buyer-shaped reply, logged in a sheet, sales takes over at price, setup or call questions.
- Missed weeks: lower publish frequency before you lower standards.

**Mistakes.** Sunday-night panic with no buffer. Buffer math that ignores the approval rate. Scheduling before QA. Engaging during the factory. Conversations nobody answers. Automation that publishes.

**Done when.** A thirty-day calendar with statuses and pillar mix, a factory block, a written buffer floor with the math, the `qa_passed` rule, and a handoff.

## 8. Measure and decide (`calendar.md`, Measurement)

**Decision.** One change for the next cycle, and what to keep or kill.

**Rules.**
- Metric stack: activity (posts shipped, buffer, QA pass rate), leading quality (saves, sends, thoughtful comments, engager titles checked by hand), lagging business (replies that became conversations, signups, installs, demos tagged to a post), anti-metrics (likes outside the ICP, follower count alone).
- Tie lagging rows to the north star in `scoreboard.md` when present.
- One change per cycle. Two weeks minimum for leading metrics, longer for lagging.
- Write kill criteria while calm. Example: a format with four weeks of zero ICP comments and mostly off-ICP applause gets cut.
- Every decision edits a file: the prompt pack, the pillar map, the CTA list, or the kill list. Decisions in chat evaporate.
- Record weak numbers next to strong ones. Log every gate override with a reason.
- A wrong-room spike (big reach, off-positioning) is a warning, not a model to copy.

**Mistakes.** Impressions as the goal. Deciding on one post. Unlogged overrides. Three changes at once. Decisions left in chat.

**Done when.** A measurement table with a keep, tweak or kill flag per row, one dated change at the top, and a stranger could run the next factory block from the files without asking.
