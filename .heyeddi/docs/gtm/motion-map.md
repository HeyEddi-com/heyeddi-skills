# Motion map
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Product
Evidence: "HeyEddi's open agent toolkit for Cursor: free, public, and opinionated. Product intake, design, engineering, QA, PR review in one coherent pack, with a shared `.heyeddi/` workspace" (source: ./README.md#L5).
Evidence: registry lists version 3.13.0 with 49 skills; the README status line still says v3.12.0 and 42 skills (source: ./skills-registry.json, ./README.md#L7).
Evidence: MIT license (source: ./LICENSE).

## Four jobs
| Job | One sentence | Owner |
|-----|--------------|-------|
| Attract / find | Evidence: listed on skills.sh and as Cursor Team Marketplace plugins (source: ./README.md#L104, ./.cursor-plugin/marketplace.json). | founder |
| Engage / convince | Assumption: developers try one skill (handoff, PR review, engineering audit) from the catalog before installing the pack. Validate: ask the next five installers which skill they installed first. | founder |
| Convert / capture | Evidence: install is one command, `npx skills add HeyEddi-com/heyeddi-skills -a cursor -y --skill '*'` (source: ./README.md#L35). | founder |
| Deliver / expand | Assumption: promise kept = an installed repo has a `.heyeddi/` workspace and one merged PR that went through the pipeline within a week. Validate: ask three installers to show the PR. | founder |

## Primary motion
Assumption: product-led (open source, self-serve install through skills.sh and marketplaces). Validate: tally how the last five known users found the pack.

## Secondary motion
Assumption: founder-led content from shipped work (posts from merged PRs, via `heyeddi-gtm-content`). Time box: 60 days. Validate: install or star change in the week after each post.
Evidence: no blog post on heyeddi.com covers the skills pack; posts cover AweList, Wispstat, Doomsday Box (source: https://heyeddi.com/blog).

## Not this quarter
1. Paid ads. Reason: message not proven with strangers. Revisit: day 90.
2. Paid tier or license for the pack. Reason: the pack is MIT and free; revenue question belongs to HeyEddi CI and Hub. Revisit: day 90 (founder sets).
3. Outbound to companies. Reason: no named ICP accounts or evidence yet. Revisit: after 8 stranger conversations.
4. Stack-agnostic rewrite. Reason: README says the pack is not a stack-agnostic marketplace. Revisit: next quarter.

## Reality check
Evidence: saved research found the GitHub repo listed with 0 stars and 38 merged PRs on 2026-11-28 (source: https://github.com/HeyEddi-com/heyeddi-skills, last30days run).
Assumption: there are fewer than five external users today, so the motion is a hypothesis. Validate: count distinct non-founder issue authors, installs on skills.sh, and marketplace imports.

## Elevator answer
Open agent skills for Cursor and Claude Code that run product, design, engineering, QA, and PR review as one pipeline in your repo, with a shared `.heyeddi/` folder so agents and people work from the same plan. Free and MIT.

## Open questions
- Where did each known user first hear of the pack? (owner: founder)
- Is the pack a product on its own or the top of the funnel for HeyEddi CI and Hub? (owner: founder)
- Should heyeddi.com get a Skills page? It has none today. (owner: founder)
