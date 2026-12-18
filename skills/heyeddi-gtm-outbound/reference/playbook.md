# Outbound playbook

Source: GTM Book 05, *Outbound*. Distilled for an agent that researches and drafts into `.heyeddi/docs/gtm/outbound/`. The agent drafts. A named human approves and sends every message by hand. The agent never sends an email, DM, WhatsApp, Telegram or SMS message, never places a call, never signs up for or buys a tool, list or credit.

## Before any step

- Read `.heyeddi/docs/gtm/icp.md` and `.heyeddi/docs/gtm/offer.md` first when they exist. Then `positioning.md`, `scoreboard.md`, `channels.md`.
- If `icp.md` or `offer.md` is missing, stop and route to `heyeddi-gtm`.
- When `leads/leads.csv` exists (from `heyeddi-gtm-leads`), start the list from its reviewed rows above threshold. Do not rerun lead research here.
- Record the recipient's region on every row. The law follows the recipient, not the sender.
- Legal notes below are a dated summary (checked November 2026), not legal advice. Check current rules before any send.

Order: math and offer, triggers and list, research table, tool map, messages, sequence, deliverability, phone and WhatsApp (optional), social and DMs, events, reply ops and the final gate.

## 1. Outbound math and offer

**Decision.** Whether the offer and list can reach the goal at realistic rates, and what the single ask is.

**Rules.**
- Order: offer clarity, then list quality, then enrichment and AI. Never AI copy, spray, buy more sends. Volume is a multiplier; it does not fix a broken numerator.
- Model one cohort of 50 sends from send to win: reply rate, positive share of replies, meeting, opportunity, win, deal value. Add a pessimistic case. The book's base assumptions (2% reply, 50% positive, 40% to meeting, 50% to opportunity, 25% win) are illustrative; replace them with measured rates after the first cohort.
- Write the denominator next to any reply rate (sent or delivered). Published benchmarks differ by more than ten times because they divide by different things.
- A 50-message cohort is a learning cohort. Judge it on reply content, objections and fit, not pipeline.
- Count every cost: tools, data, AI calls, human review minutes, and reputation. Set a weekly budget, an alert that would actually fire, and a named person who stops the run.
- Mark each cell assumption or measured. A teammate should be able to set next week's send cap from the sheet alone.
- The offer names who, the pain, the artifact they get, and one ask. The artifact is something usable without a call: a checklist, teardown, calculator, audit of one thing.
- Promise debt: if the artifact behind the ask does not exist today, the ask does not ship. When delivery slips, change the offer or pause.
- One ask per message, easy to answer on a phone.
- Manual baseline: about 25 messages written by hand to clear fits before any automation. If 25 careful messages get no positive reply, fix the offer and list, do not scale.
- Never raise an assumed rate because the target needs it.

**Mistakes.** High sends, no meetings, more sends. No positive-share row. Two asks. Review time and AI cost left out.

**Done when.** `outbound/economics.md` has base and pessimistic cohorts, costs with a real alert, the offer statement, and confirmation the artifact exists. Three ICP people said whether they would reply.

## 2. Triggers and list quality

**Decision.** Who is on a 50 to 100 row slice, and why each one makes sense this week.

**Rules.**
- Fit says who. A trigger says why now. Every trigger needs a source (URL, or where and when you met) and a date.
- Trigger types, safer to riskier: hiring and role changes; company changes that connect to the offer; weak public presence (strong for local offers); public professional posts with URL stored; community contact; event contact. Private life and anything from anonymous reviews are never triggers.
- Community contact counts only when a real exchange happened and you were in it. Same server membership is not contact. Store community, channel, date and link. Read the community's rules first. Move to a private message only when invited. Never export a member list.
- Bridge every trigger to the offer in one sentence. If the bridge needs invented pain, drop the trigger.
- Ring search: work one ring at a time, from closest outward (for example own building, nearby, city, state, other fitting states, other fitting countries). Stop at the end of a ring and report. A human opens the next ring. Record ring and region on every row.
- Allowed sources: web search, company websites, official business directories, public professional posts, licensed data the team already has. No login as anyone, no scraping behind a login, no tool that automates a social network. Where a fact lives only on a social network, a human looks it up.
- Clean before clever: trigger, suppress, filter, dedupe, spot-check, research.
- Write includes and excludes with equal care. Every line verifiable from outside. Test the table with a stranger on five rows.
- Suppress: customers, open opportunities, competitors, investors, employees, existing relationships, do-not-contact and unsubscribes, anyone contacted recently by any person or tool. Suppress early and again before enrollment. Refresh on a schedule.
- Dedupe by domain (account suppression) and by person (send suppression).
- Spot-check at least 20 rows by hand with written fit notes. Keep a reject log. After a month, the top three reject reasons become filters and new refuse lines.
- Insight library: code themes from lawful public reviews and posts (pain, trigger, outcome, objection), count them, map frequent themes to angles. Use themes, never reviewers. Never try to identify an anonymous reviewer.
- Insight cards hold theme, evidence type, angle, bridge, do-not rules, and a door. Door A is approved for cold outbound. Door B is content only. Never mix doors.
- Floor: 10 insight cards before automated drafting. Below it, write by hand.

**Mistakes.** Fit without a trigger. Membership treated as contact. No suppress list. Pride in list size. No region on the row. Quoting individuals from reviews.

**Done when.** Every row has a dated trigger with a source and a region. Customers, agencies and investors are off the slice.

## 3. Research without a vendor

**Decision.** Which columns run on which rows, and where each row stops.

**Rules.**
- Waterfall, not stack: suppress, verify identity, firmographic fit, role, contactability, triggers and signals, personalization evidence, stop. Any reject skips every later stage.
- Suppress runs first because it is free. Verify identity next: the domain resolves and is not parked, the person exists at the source URL.
- Never run contact lookup, signals or evidence on a row rejected at the first four stages.
- Email status: `valid` continues. `catch-all` or risky is UNKNOWN for cold email, or goes in a small capped test batch. `invalid` drops the email; the row may still be reachable on another channel but must not pretend to be emailable.
- Contact data is only what the person or company publishes. No guessed patterns.
- No message copy inside the research table. Research and copy live in separate files.
- Every field has provenance. A boolean signal with no URL is a rumor column.
- Re-check any role older than 30 days before the row enters a sequence.
- Map every column to a decision: reject, continue with UNKNOWN, or spend more. A column with no decision is deleted.
- Drill: break a fit filter in a copy and confirm later stages do not run. "Prefer not" is not a stop; write "reject".
- Put the UNKNOWN rate next to the hit rate so nobody optimizes fill alone.
- Vendor-free version: a spreadsheet (prospects, rings, runs tabs), a research agent filling it from public pages and official directories, and a human reading every row past the fit stage.

**Mistakes.** Model calls on rejects. Paid lookup before the free suppress check. Catch-all treated as verified. Fifty columns, no lift. Copy in the research table.

**Done when.** `outbound/research-table.md` lists stages with stops and a spend cap. Three sample rows show where they stopped. Zero invented emails or numbers.

## 4. Tool categories

**Decision.** Which category does each job, which risk is accepted, which is refused.

**Rules.**
- No product names. Judge whatever is on sale by category.
- Five ways a tool hurts: terms-of-service bans (on your account), stale data, reputation, cost, lock-in.
- Data and enrichment: speed and coverage; bad at freshness and triggers. Use only after free waterfall stages, on survivors, with source and date stamped. Never let it guess an email.
- Sequencers: good at remembering follow-ups and stopping on reply. Must read the shared suppression list before every enrollment, stop on any reply on any channel, respect the daily cap per mailbox. Many lookalike domains to dodge limits is refused.
- CRM, including a spreadsheet: one record per person with every touch. A sheet with people, suppression and runs tabs is enough at about 50 one-to-one messages a week. Move off it when several people edit the same rows, rows are too many to scan, or history no longer fits.
- Deliverability checkers: keep authentication checks, placement tests and postmaster dashboards. Warm-up is optional and slow, never the plan; it cannot fix a bad list.
- Dialers: hand dialing only, from your own number, to people with a trigger. No autodialers.
- Social and DM automation: refused outright. The agent researches and drafts; a person sends.
- Event tools: for choosing where to go and whom to meet. An attendee list is not consent.
- DIY scripts, tool servers and agent skills: own the lock-in. Give the agent draft-only tools for anything prospect-facing. A skill is instructions, not a lock; pair it with a hard tool limit and a human reader. Test on a copy with your own address as the only recipient.
- Every prospect-facing tool reads one suppression list.

**Mistakes.** Buying data before the ICP exists. Warm-up as the plan. Extensions that send on social networks. An agent with a send tool.

**Done when.** `outbound/tool-map.md` lists each job, its category, the risk accepted and the risk refused. Nothing automates a social network or messaging app.

## 5. One-to-one messages

**Decision.** Which architecture each row gets, and whether the batch may advance.

**Rules.**
- One-to-one means one person. Swap test: swap name and company with another row. If it still works, it is a template; do not present it as personal.
- Four modules: hook, relevance, proof, ask. Swap modules by angle; keep evidence limits.
- Architecture A, problem, proof, ask: category framing for thin evidence. Never claims this reader has the problem without a stored signal.
- Architecture B, signal, offer: allowed only when the row has `signal_url`.
- Architecture C, artifact, ask: proof is something the reader can use now. No fake peers or invented case studies.
- Chooser: `signal_url` present allows B; else `theme_id` present gives A with that theme's hook; else A role-only or C. No field, no architecture.
- Shared context from the ring ("also in this city") only when `ring` and city fields are stored. Never invent a place, event or mutual friend.
- Field-or-cut: any relevance clause that cannot point at a stored field is deleted.
- Length: under about 120 words for email; under 300 characters for LinkedIn, X, WhatsApp and DMs. Shorter is usually better. Read aloud on a phone and cut where breath runs out.
- One ask. Not an ask plus a fallback. Pick the smallest ask that moves things forward.
- Every first message carries an opt-out line in the reader's language, and a sender line (name, company, city; postal address where the law requires it).
- Evidence hierarchy, safest first: role and company context; observable business trigger with URL; public professional post with URL; mutual context a human really knows (rarely automated); private life (never automated).
- Read-aloud test: if you would be uncomfortable reading it to the prospect with your CEO present, do not automate it.
- Allowed evidence fields are published at the top of the research table. Prompt and QA use the same list. Keep evidence small: booleans, short strings, URLs.
- Forbidden to invent: hobbies, family, health, podcasts, events, mutual friends, "saw you at", private life, anonymous-review content, unverified emails presented as known, results, customers or percentages.
- Every draft returns `evidence_used` and `personalization_claimed`. A row with no role or company returns `skip`.
- Freeze each architecture with an owner, required fields and five good human-written examples. Keep a shared denylist of phrases.
- Hard fails: fabrication, personal claim with empty `evidence_used`, creep, missing opt-out, more than one ask, off-ICP row. Soft fails: tone, length, weak hook, denylist phrase.
- QA: auto-checks on 100% of drafts. A human reads every draft at 25. Larger batches: human samples at least 20% plus every flagged draft. Any hard fail in the human sample holds the whole batch; fix the cause, regenerate, sample again. The 80% pass bar is for soft quality only, after zero hard fails. A failed draft never sends.
- Batches of 25. Fifty drafts means two QA'd batches.
- If batches keep hard-failing, drop personalization and send clean Architecture A drafts.

**Mistakes.** A merge with a first name called personal. A call request stacked on a resource. "Make it more personal" with no field limits. One pass rate mixing fabrication and tone.

**Done when.** `outbound/architectures.md` is frozen. Two QA reports show zero hard fails and a soft pass rate at or above 80%.

## 6. Sequences and stop rules

**Decision.** How many touches, on which channel, and what stops them.

**Rules.**
- A sequence is a promise about when you stop. Few touches, each with a job. No touch without a stated job.
- Default: message 1 on day 0; one follow-up, same channel and thread, only after 7 or more days of no reply, carrying new proof or the artifact; an optional third touch around day 14 that asks permission to close. One follow-up per person, ever, is the stricter default.
- Best channel per person, not every channel. Email first when an address is published. A social message where the person talks about work. WhatsApp, Telegram or SMS only when the business clearly invites it.
- One stop rule for every touch, channel and tool: stop on any reply, bounce, unsubscribe or "no", spam complaint, booked meeting or manual removal. Out-of-office pauses.
- After the last touch, suppress for 90 days (or the team's policy). A "no" is suppressed for good, on every channel.
- Three human branches: positive (named human replies and books), objection (edited prepared answer, objection logged), referral (human writes to the referred person, naming who referred). Everything else is an automatic outcome.
- The agent drafts the first touch. Everything after a reply belongs to a human.
- One shared suppression list, one named steward, a written source of truth synced on a schedule.
- Enrollment checklist: passed fit, passed suppression in the last 24 hours, has the fields its architecture needs, from a QA'd batch with zero hard fails, legal basis recorded for its region.
- A named human owns positive replies the same business day. Respect quiet hours.

**Mistakes.** A breakup email followed by more mail. Two tools with no shared suppression. Per-touch stop conditions. A "no" that stops one channel.

**Done when.** `outbound/sequence.md` has the channel rule, touches, the single stop rule, suppression periods, branches, steward and reply owner.

## 7. Reputation and deliverability

**Decision.** Where mail sends from, how much per day, and when sending pauses.

**Rules.**
- Every mailbox provider, carrier and platform keeps a score. It drops on complaints, bounces, sudden volume and failed authentication. Copy cannot fix a low score.
- All senders (large providers' published rules, February 2024): SPF or DKIM (set up both), valid forward and reverse DNS, TLS, spam rate below 0.3% (aim below 0.1%), well-formed messages.
- Bulk senders (about 5,000 or more a day to personal accounts at one large provider): both SPF and DKIM, DMARC published (`p=none` allowed), From domain aligned with SPF or DKIM, one-click unsubscribe plus a visible link, unsubscribes honored within 2 days.
- Set up SPF, DKIM and DMARC even at 50 messages.
- Provider sending limits are ceilings, not targets. Your cap is a small fraction, set by capacity to reply.
- Cold email goes from a domain or subdomain you can afford to damage, never the domain that carries invoices and customer mail. Authenticate it the same way and point its site at the real one. One separate domain is safety; many lookalike domains is bulk in disguise. Very small personal volume from the main mailbox can be fine; decide and write it down.
- Daily cap per mailbox: no more new people per day than you can answer by hand the same day.
- Ramp: a handful of new people a day, hold for a week, raise only if bounces and complaints stay at zero. No jumps.
- Best warm-up: use the mailbox for real conversations for a couple of weeks before anything cold.
- Send only to verifier-valid or self-published addresses. If bounces on one send day exceed 2%, stop and re-verify the batch (a working rule, not a provider limit). A hard bounce on a published address usually means the person left; mark it, do not retry.
- A complaint rise or reply drop with no copy change is a reputation warning: pause, check authentication and the postmaster dashboard, check what changed in the list.
- Day 0 checks: test message shows SPF, DKIM and DMARC PASS; postmaster dashboard set up; opt-out tested and honored same day; cap written; bounce rule written with a named owner.
- Legal floor by recipient region: US (CAN-SPAM: no B2B exception, honest headers and subject, ad identification, postal address, opt-out working 30 days and honored within 10 business days). Canada (CASL: consent; implied consent from a conspicuously published business address only with no refusal statement and role relevance; keep a dated screenshot; unsubscribe honored within 10 business days). EU and UK (GDPR legitimate interest needs a written balancing test; Article 14 notice at the latest at first message; objection honored at once; national ePrivacy rules may require consent). Mexico (LFPDPPP 2025: published privacy notice linked in messages; ARCO rights). The agent may fill the table; a human decides the basis.

**Mistakes.** Sending before authentication passes. A provider ceiling read as a target. Warm-up as a fix for a stale list. A jump from five to five hundred. No region or legal basis on the row.

**Done when.** `outbound/deliverability.md` has the domain decision, authentication result, cap and ramp, bounce rule and owner, and a legal basis per region in the slice.

## 8. Phone, WhatsApp and SMS

**Decision.** Whether to use these channels at all this cohort. "No" is a fine answer.

**Rules.**
- Assume permission is needed. Strongest to weakest: they asked; they gave the number for this purpose; the business publishes the channel as its contact method (an invitation about its business, not marketing consent); a directory or database number (not permission).
- Consent log: name, number, region, what they agreed to, how, when, source. No "how" means no consent.
- US: autodialed or prerecorded calls and autodialed texts to mobiles need prior consent; AI voices count as artificial; telemarketing to homes only 8 a.m. to 9 p.m. local; do-not-call requests honored immediately; check the national registry. No marketing texts without written consent.
- Mexico: phone numbers are personal data under the LFPDPPP; "no me vuelvas a escribir" is an opposition, suppress the same day. Check the REPEP before marketing calls or texts; registration applies 30 days after it is made; express consent to your business overrides it. A business owner's number may be a personal mobile.
- WhatsApp business messaging needs opt-in to the named business. Its terms forbid bulk messaging, auto-messaging and unofficial automation.
- Phone: dial by hand from your own number, business hours in their time zone, only with a trigger and a published business number or a request. One call. No recorded pitch.
- Call script: who you are, why them, a way out before any ask, one ask, and "no" ends it and goes on the do-not-call list before hanging up.
- WhatsApp: one hand-typed message from your own business account, under 300 characters, no links in the first message, who you are and why, the opt-out line. Stop at the first "no" and at no reply.
- SMS rarely.
- The agent finds published numbers, checks the do-not-call lists it is given, and drafts. It never calls or sends.

**Mistakes.** Directory number as consent. Unofficial gateways on a throwaway number. Links in the first WhatsApp. A "no" that stops the call but not the WhatsApp.

**Done when.** Every number planned for contact has a consent or invitation entry in `outbound/consent-log.csv`.

## 9. Social and DMs

**Decision.** Public reply or DM, and who sends.

**Rules.**
- Platform terms (checked November 2026): LinkedIn forbids bots, scripts, extensions and automated messaging, connecting, commenting and scraping. X forbids bulk or automated unsolicited DMs and automated replies to keyword searches. Communities set their own DM and promotion rules. Read them before posting.
- Every social message is drafted by the agent and sent by a person by hand. No extensions, no cloud browsers logged in as the user, no "stay under the limits" tools.
- Start in public: a useful reply to the post, addressing the problem, not the person's life.
- Move to a DM when they replied and the thread needs more room, they asked for a DM, or the trigger is specific to them and the platform is where they talk about work. Not because DMs get opened more.
- A first DM: trigger with where you saw it, one line on what you do that fits, one ask, a way out. Under 300 characters.
- Connection requests: no note, or a note with no pitch.
- Communities: be a member first, pitch only where the rules allow, DM only after a real exchange, never pull a member list, disclose that you build the product.
- Daily limit: no more DMs than you can write by hand from a checked trigger and answer the same day.
- Log DMs in the same sheet as email. The one stop rule covers DMs.

**Mistakes.** Automated replies to keyword searches. A pitch in a connection note. DMs after scraping a member list.

**Done when.** `outbound/dm-log.md` lists each message with platform and trigger URL. Zero messages sent by any tool.

## 10. Events

**Decision.** Which room, whom to meet, and who gets a follow-up.

**Rules.**
- Pick rooms where the ICP goes to learn. Speaker lists are a trigger source.
- Before: goal as a number of real conversations (three is a good night), up to five named people with triggers, organizer rules read, one existing artifact, a one-line answer that leads with the problem. Do not message the attendee list.
- During: ask about their work first, listen for the trigger, offer the artifact only when it fits, ask permission and which channel. A business card is permission to follow up on what you discussed, not to enroll in a sequence. Take notes right after.
- After: within 24 hours, on the chosen channel only, name what they said, deliver what you promised, at most one ask, the opt-out line. Then the same sheet and stop rule; one follow-up at most. Nobody you did not talk to gets a message.
- Hosting a small event (6 to 12 people from inner rings) is the strongest move. Invite one by one; ask at sign-up whether and how to follow up.

**Done when.** `outbound/events.md` has the plan, notes, and a follow-up list with channel and consent per person.

## 11. Reply ops and the final gate

**Decision.** What each reply means, what to learn, and whether a batch may go out.

**Rules.**
- Reply classes: positive (named human, same day), soft yes (dated follow-up), objection (edited answer, logged), referral (human writes, names referrer), negative (suppress every channel the same day; legal outer limits are 10 business days in the US and Canada, 2 days for bulk unsubscribes), out of office (pause), noise (weekly review).
- Objections are product research. Keep a shared objection document tied to what the product really does.
- One-variable experiments. Pre-register hypothesis, population, metric, hold-constants, guardrail (unsubscribes, complaints) and stop N before the first send. Test A against B only among rows with a signal; rows without one get A and sit outside the test.
- Fifty sends cannot crown a winner. The book's power math: about 1,140 sends per arm to detect 4% against 2%, about 430 per arm for 10% against 5%. Report what fifty can show: objections, misreads, who replies.
- Log losses and gaps next to wins.
- Final gate, signed by a named human approver: zero hard fails in both QA batches; one ask, opt-out and sender line in every first message; no terms-of-service circumvention and nothing automated on social or WhatsApp; suppression applied; SPF, DKIM, DMARC pass; cap far below the provider limit and bounce rule written; opt-out honored same day on every channel; postmaster dashboard set up; legal basis per region; consent logged for phone and WhatsApp; stop rule and shared suppression in every tool; the artifact exists today; at least ten drafts read by the approver, risky ones first.
- The agent never approves itself and never sends.
- Weekly reply review, 30 minutes: tag the backlog, harvest objections, one message fix, check guardrails, track same-day reply misses.
- When asked for ten times the volume: show the experiment log and approval record. The next cohort gets a new hypothesis, a written stop N, fresh rows from the next ring and the same gate. Parking the motion with a written reason is a valid decision.

**Done when.** `outbound/reply-ops.md` has the taxonomy, the pre-registered experiment and the signed approval record. The capstone folder holds economics and offer, trigger list and slice, research map and insight cards, tool map, architectures and QA reports, sequence, deliverability and legal basis, consent log and call script if used, DM log, event plan, experiment log and approval.
