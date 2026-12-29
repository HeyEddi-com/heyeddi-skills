# Reading a repo and site to draft the GTM packet

The repo and the website tell you what the product does, what it claims, and what it costs to run. They do not tell you what customers want. Draft everything you can from sources, mark the rest as an assumption, and hand the founder a short list of questions only customers can answer.

## Order of work

1. Scan sources (table below). Keep a scratch list of findings with their source path or URL.
2. Draft in spine order: motion-map, icp, positioning, evidence-log, scoreboard, offer, pricing, channels, sales-spine, cadence, ai-policy. Then one-pager and plan-90-day last.
3. Put every homepage, README, and deck claim about customers into `evidence-log.md` under Claims, status `Assumption`, unless a logged conversation backs it.
4. Run the stranger test on `icp.md`.
5. Collect every open question into the files' `## Open questions` sections, each with an owner.

## Where each artifact finds evidence

| Source | Look for | Feeds |
|--------|----------|-------|
| `README.md`, `docs/` intro | One-line product description, who it is for, install steps | motion-map Product, icp Product one-liner, offer Mechanism |
| Landing page hero and subhead | Promise, audience words, primary CTA | offer Promise / Ask, positioning Market category, motion-map Convert |
| Landing page sections, FAQ | Objections answered, comparisons, "who it's for" | offer Objections, Big 5 backlog, positioning Competitive alternatives |
| Pricing page, `billing/`, `plans`, Stripe price ids, paywall code | Unit, tiers, trial length, free tier, limits | pricing Unit / Packaging / Land price / Free policy |
| Signup and onboarding code, auth providers | Self-serve or sales-assisted, trial gating, required integrations | motion-map Primary motion, icp Must-haves (tech clues) |
| Integrations folder, OAuth scopes, SDK list | Systems the buyer must already use (GitHub, HubSpot, Shopify) | icp Must-haves (observable tech clues) |
| Input validation, rejected inputs, Terms of Service | What the product refuses, banned uses, resale rules | icp Disqualifiers, offer Not for |
| Infra config, LLM and API client calls, queue workers, cloud billing exports in repo | Cost drivers per unit of delivery | pricing Cost to deliver, ai-policy Cost cap |
| Analytics events, CRM or email tooling, UTM handling | What is measured today, which funnel stages exist | scoreboard Definitions, Napkin math |
| Blog, changelog, docs site, social links, marketplace listings | Channels in use, publishing rhythm | channels Now / Next, motion-map Secondary motion |
| Contact form, demo booking, support inbox config | Reply paths that need a response promise | channels Response promise, cadence Handoff promises |
| Testimonials, logos, case studies on the site | What the site claims as proof | offer Proof (as a site claim), evidence-log Claims |
| Prompts, agent configs, scheduled jobs that send messages | Existing AI uses and how autonomous they are | ai-policy Autonomy dial, Human gates |
| `.heyeddi/` existing docs (product, design, engineering) | Personas, prior decisions, budgets. Skip when missing | icp Personas, scoreboard, ai-policy |
| Package registries and listings (npm, PyPI, skills.sh, marketplaces, GitHub stars and release downloads) | Public adoption counts and where people install from | scoreboard Lag measure and Definitions, channels Now |
| No telemetry or analytics in the code | Nothing is measured in the product yet | scoreboard Definitions (`unknown` plus how to start measuring), Open questions |

If a page is not reachable or no site exists, say so in Open questions. Do not reconstruct it from memory. When the site belongs to a parent company and has no page for this product, use the README and docs as the product's public copy, and list "no product page" as an Open question.

## Evidence and Assumption lines

Use exactly these two prefixes at the start of a line or table cell.

```text
Evidence: <what the source shows> (source: <repo path, path#Lnn, or URL>)
Assumption: <claim>. Validate: <cheapest test with real customers or data>
```

Rules:
- Cite repo files with a path that contains a slash (`./README.md`, `src/billing/plans.ts#L12`), a packet file with its row (`evidence-log.md#V3`), or a full URL, so the checker can see the source.
- `Evidence:` means the fact was observed in a named source. It records what the source says, not whether customers agree. "Evidence: homepage claims teams save 5 hours a week (source: https://example.com/)" is correct. The underlying claim still goes in `evidence-log.md` as `Assumption` until a stranger confirms it.
- `Assumption:` covers anything not observed: who the buyer is, what they feel, why they buy, which motion works, any rate or target. It always ends with `Validate:`.
- A logged conversation in `evidence-log.md` can back an Evidence line: `(source: evidence-log.md#V3)`. Only the founder adds conversations.
- Numbers: copy them only from a source. Otherwise write `unknown`. Never estimate a conversion rate, win rate, price, or customer count.
- Quotes: never write a customer quote. Copy a testimonial only verbatim from the site with its URL, labeled as a site claim.
- Dream and trap examples, revisit dates, owners, targets, and discount depth are founder decisions. Leave a clear default ("founder sets") and an Open question.
- Inference from code is still an assumption about the market. "The code only supports GitHub" is Evidence. "So the ICP is teams on GitHub" is a must-have backed by that Evidence. "So they are frustrated with review wait" is an Assumption.

## The stranger test for the ICP

Can a competent stranger, with public information and allowed tools, build a list of fitting accounts from `icp.md` without asking the founder?

Run it as the agent:
1. For each must-have, signal, and disqualifier, write how a stranger would check it from outside: a search query, a public page, a marketplace filter, a careers page, a tech-detection clue. If you cannot write a check, the line fails.
2. Rewrite failing lines into observable ones ("values quality" becomes "repo has CI config and required reviews on main"), or move them to Open questions.
3. Check the minimum: three or more must-haves, two signals, two disqualifiers, titles to include and exclude.
4. Describe five fitting account types and three rejects by their observable traits. Do not name real companies as customers or prospects; the founder names dream and trap accounts.
5. Write the result under `## Stranger test`: how many lines pass, what you removed, what still needs the founder.

The real test is still human: the founder hands the card to someone outside the founding story and asks for five fits and three rejects. Record that as an Open question until it happens.

## Hand-back to the founder

End with a short list, grouped by artifact, of what only customers or the founder can answer: where the last five wins came from, eight stranger conversations with three real asks, dream and trap examples, the WIG target, the price if none is published, the weekly review slot. They go into days 1-30 of the plan, beside the first channel test and the cadence.
