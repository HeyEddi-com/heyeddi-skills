# Growth playbook

Distilled from Book 06, *Secret Growth Lessons*. One section per chapter: the decision, the rules, the common mistakes, and when it is done. Files land in `.heyeddi/docs/gtm/growth/`. Templates live in `templates.md`. The codebase audit for activation: `activation-audit.md`.

## Before you start

- Read `.heyeddi/docs/gtm/icp.md`, `positioning.md`, `offer.md`, `scoreboard.md` and `channels.md` when present. Reuse them. `heyeddi-gtm` owns them; this skill adds growth files and flags gaps.
- Read the product: README, routes, onboarding code, pricing page, analytics calls, website copy. Claims about the product come from code and files you can cite (`path:line`).
- Unknowns get `[NEED_DATA: question]`. A file with labeled holes is usable. A file with invented answers is not.
- The agent may draft, compare and score. The human picks the north star, the beachhead, the primary channel, and which bets run.

## 1. Outcomes and north star (`growth/north-star.md`)

**Decision.** The one outcome, the north star that predicts it, and two or three weekly inputs.

**Rules.**
- Separate inputs (dials you move this week), outputs (artifacts: runs, posts, emails, reviews) and outcomes (retained revenue, activated teams, reduced churn).
- One north star. At most three primary inputs. Each input has an owner. An input with no owner does not move.
- Demote vanity in writing: list the output counts the team will stop celebrating, and why.
- Fit the metric to the motion: product-led weights self-serve activation and retention; sales-led still needs an activation definition; a hybrid picks one north star both sides serve.
- Write the anti-gaming definition before the temptation. "PRs reviewed" is easy to inflate; "reviewed ready PRs merged" is not.
- For an AI product, put cost per useful unit on the tree next to the inputs.
- Check the repo: can the north star and inputs be computed from events or tables that exist today? List what is missing.
- Test the tree on someone outside: from the tree alone, can they decide whether a proposed project ships?

**Mistakes.** Output counts as identity. Only a lagging annual number. Twelve priorities. A north star copied from a podcast. Two scoreboards in a hybrid.

**Done when.** Outcome, north star with a precise definition, two or three owned inputs, a demoted vanity list, and a note on which numbers the code can measure now.

## 2. Positioning and category (core `positioning.md`)

**Decision.** Why a buyer picks this over the named alternative, including doing nothing.

**Rules.**
- Positioning lives in the core `positioning.md`. Do not write a second one. If it is missing or lacks alternatives, flag it for `heyeddi-gtm` and note the gap in `growth/wedge.md`.
- Alternatives before adjectives (Dunford): status quo always counts. "We have no competitors" is blindness.
- "Best in world for ___" must be narrow enough to be true.
- Category words are hypotheses. The buyer's own phrase beats a whiteboard name.
- Position on value delivered now, never on features planned.
- Run the alternatives workshop: five things buyers do instead, why they stay, why they switch. Finish the line "Status quo wins when ___."
- Check the four layers agree: homepage, product copy (onboarding, empty states), sales and outreach, content. In the repo, compare the landing page hero and the first onboarding screen. Contradictions are findings.
- Shelf test: can a stranger sort the product against a named alternative in sixty seconds?

**Mistakes.** No competitors. Feature laundry lists. Naming a category before the canvas. "AI" as a substitute for a reason. Proof that would not survive a customer call. Roadmap bait.

**Done when.** Named alternatives with stay and switch reasons, a narrow best-in-world line, buyer words, and the layer check written down.

## 3. Wedge and beachhead (`growth/wedge.md`)

**Decision.** The narrow first segment and use case, and what you refuse.

**Rules.**
- Wedge test, all four: a specific user with acute pain; reachable through a channel you can win; proof you can be best in world narrowly; a natural expansion adjacency.
- Slice by segment, geography, category or surface until the data can be complete for one place.
- The say-no list is mandatory. Each item is a feature or segment someone will ask for in the first week.
- Expansion: two adjacencies that share buyers, workflow or data. Define "earned expansion" in numbers (users, activation rate, support load).
- Before an off-wedge deal or feature: shares the acute pain? best in world without melting the roadmap? builds density? opens a named adjacency? If any answer needs a new use case, refuse.
- Log every exception: date, owner, why, what you refuse next time.
- In the repo, check scope creep: features, settings or routes that serve no beachhead job are say-no candidates.

**Mistakes.** Endless custom work. A niche with no channel. "We'll expand later" with no adjacency. A copied beachhead. A TAM slide used as a beachhead. Exceptions without logs.

**Done when.** A brief with beachhead, acute pain, channel, narrow best-in-world, a say-no list, two adjacencies with numbers, the four tests passed or failed, and one written refusal.

## 4. Activation and time to value (`growth/activation.md`)

**Decision.** The behavior that counts as activation, the path to it, and the one friction to kill this cycle.

**Rules.**
- Activation is a behavior that predicts retained value. Account created, OAuth connected and tour complete are paperwork.
- Time to value (TTV) runs from signup or a qualified start to the activation behavior. Instrument three timestamps: start, first key action, activation.
- Trace the real path in the code (`activation-audit.md`): routes, walls, required inputs, waits, empty states, emails.
- Kill one friction per cycle. Remeasure TTV and activation with the same definition.
- Common kills: value before the login wall; opinionated defaults instead of settings; a template or sample instead of a blank slate; the payoff number early instead of in a tab; refuse input that cannot produce value.
- A friction kill decided at design time is still a bet until remeasured.
- Read cohorts by start week, not averages. TTV down with activation flat means you shortened paperwork.
- Concierge is allowed: run the activation event by hand for a small cohort and log each stumble.
- PLG: self-serve reaches activation without a call. Hybrid: sales sells the same activation event self-serve delivers.

**Mistakes.** High signup, low retention. Pride in the onboarding tour. An AI chatbot on a dead path. TTV unknown. Five friction kills at once. Redefining activation downward.

**Done when.** One behavior sentence, a path with counted steps and `path:line` evidence, TTV measured or marked unknown, the events list with gaps, and one friction named for this cycle.

## 5. Retention and habit loops (`growth/loops.md`)

**Decision.** The core loop, which loops are compensating, and the top leak to fix.

**Rules.**
- Core loop: core action → value experienced → reason to return → optional growth spillover. Ask where it leaks.
- Name the core action in one verb phrase. Events that do not touch it are decorations.
- Compensating loops keep the system alive through human effort (support, success calls, manual review). Name them, budget them in hours, never call them product-led growth.
- Growth loops count only when the product surfaces naturally through use (a guest sees it work, a teammate is added). Bribed invites are coupons.
- Write three leak hypotheses specific enough to be wrong. Rank by severity times frequency times how directly it kills the core action. Fix one per cycle.
- Match habit timing to how often value appears. A monthly product does not need a daily metric.
- Retention curve: cohorts by start week, share doing the core action each later week. Falling to zero means no habit. Flattening means a core group returns.
- In the repo, find return cues: digest emails, notifications, reminders, scheduled jobs. Check whether they tie to the core action.
- Champion risk is a leak. A paused project is a decision: reason, owner, revisit date.

**Mistakes.** A viral loop before a core loop. Feature spam covering weak value. Undefined "engagement". Forced invite spam. Blaming sales for product leaks. Calling white-glove work PLG.

**Done when.** Core action, loop diagram, compensating loops with hours, three leak hypotheses ranked, one leak with an owner, and a cohort curve or a note that the data is missing.

## 6. Channel strategy (`growth/bets.md`, Channels)

**Decision.** At most two primary channels for ninety days, with kill criteria and a not-yet list.

**Rules.**
- Read `channels.md` first. Add the growth view here; do not fork the core file.
- Channel-product fit (Balfour): the channel reaches the beachhead with a message that matches positioning, and the product can absorb the users without breaking TTV or support.
- Fuel a channel that already shows signal before inventing a new one. A new channel is research.
- Score candidates on reachability, message testability, activation readiness and brand risk. Low activation readiness blocks paid.
- Write the kill line before starting: "under N installs per M replies after one retune". Retune once, on one variable.
- The not-yet list is explicit. Promote from it only at a scheduled review.
- Paid waits until activation is defined and measured. CAC payback = CAC ÷ (monthly revenue per customer × gross margin after model costs).
- Channels are a system: content warms outreach, activation quality makes paid cheaper, outreach into a dead path is a leak.
- Automate the first touch at most. A human answers the second message.

**Mistakes.** Channel FOMO. Content with no ICP. Outreach forever without an activation fix. No kill criteria. Paid before the landing page sells activation. Spray called diversification.

**Done when.** One or two primaries with a reason, kill lines and a review date, a not-yet list, and interplay notes.

## 7. Scaling constraints (`growth/bets.md`, Scale checklist)

**Decision.** What breaks at 10x, and which volume you refuse until it is fixed.

**Rules.**
- Score readiness 1 to 5 for: cost under load, readiness gates, supply, key-person heroics, support load, data quality, brand, compliance, onboarding. Add infrastructure, billing or security when relevant.
- AI bills per call. Put cost per useful unit on the tree and watch it weekly.
- Set budget alerts at a number that would change a decision. An alert that always fires or never fires is not a control.
- Write readiness gates as numbers before launch.
- When supply breaks, change the offer to what you can deliver and tell the waitlist.
- Heroics: name uncommitted or undocumented work and date the handoff.
- Hire when a motion is repeatable and limited by hours, not when metrics are a mystery.
- Write a stop-the-bleed paragraph for a 5x week: who halts what, who triages support for 48 hours, what customers hear, which experiment rolls back, which cost alert fires at what number.
- In the repo, check rate limits, queue limits, cost guards on model calls, and error handling on signup.

**Mistakes.** Spike, then churn. Sellers hired into an unclear motion. A compliance surprise. Ungated automation that damages the brand. Every row scored 4 for a green slide.

**Done when.** Every class scored with evidence, top two risks with owners and dates, the stop-the-bleed paragraph with a cost number, and the refused volume written.

## 8. AI bets and the memo (`growth/bets.md`, Bets and Rejects)

**Decision.** Which one or two bets to fund, with appetite and a kill rule, and which bets to reject in public.

**Rules.**
- List at least eight bets, including the cool ones that move no input.
- Score 1 to 5: impact (moves a named input = 5, maps to vanity = 1), cost (cheap to build and run, model cost included = 5), risk (low ethics, brand, compliance risk = 5). Total = 2 × impact + cost + risk.
- Readiness gate: if dependencies (list quality, offer, activation) are not ready, the bet waits whatever its score. Ties go to lower risk and higher readiness.
- Every funded bet has an appetite (a time box), a kill rule written before it starts, an owner, and a review date.
- Next to each top bet: build, buy or wait.
- Publish rejects in the same table: "We will not build ___ this quarter because ___ is not on our tree."
- Re-rank when an experiment lands, TTV moves, or the wedge shifts.
- Ethics bind: no fabricated personalization, no terms-of-service workarounds, human gates before irreversible actions, least privilege for agents.
- The memo is the nine parts in one place: metric tree, positioning, wedge, activation, loop, channels, scale checklist, AI bets, missing effects. The growth files are the memo; link them from `growth/north-star.md`.
- Missing effects: name the effect you lack (density, liquidity, activation, proof, distribution, habit), the ethical twin you will run, its kill criteria, and three refusals (fake users, regulator evasion, forged credentials at minimum).

**Mistakes.** AI-first as identity. The autopilot poster first. No explicit rejects. An aspiration collage with no kill criteria. Borrowed stories with no transfer note. Ignoring model cost when ranking.

**Done when.** Bets ranked with scores, one or two funded with appetite and kill rule, at least one cool bet rejected in writing, and a teammate can repeat the north star, wedge, top bet, missing effect and one refusal.
