# Motion map
Status: draft v0.9 | Updated: 2026-12-12 | Owner: founder

## Product
Evidence: "HeyEddi's open agent toolkit for Cursor: free, public, and opinionated. Product intake, design, engineering, QA, PR review in one coherent pack, with a shared `.heyeddi/` workspace" (source: ./README.md#L5).
Evidence: the hub now ships its skills as 12 packages (a core spine, product, design, Vue UI, web engineering, Flutter, review, CI, ops, GTM, video, plus an umbrella) so a person can install one job instead of the whole pack (source: ./packs/, ./skills/heyeddi/reference/packages.json).
Evidence: the router can list every installed skill from any author, find the ones that overlap, and propose a project setup (source: ./skills/heyeddi/scripts/skill_packages.py).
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
Assumption: lead with the skill doctor, a free standalone check (`skill_packages.py overlaps`) for anyone whose agent loads duplicate or conflicting skills, then offer the packages as the fix. Time box: 45 days. Validate: count people who run it and ask what they installed next.
Assumption: founder-led content from shipped work (posts from merged PRs, via `heyeddi-gtm-content`). Time box: 60 days. Validate: install or star change in the week after each post.
Evidence: no blog post on heyeddi.com covers the skills pack; posts cover AweList, Wispstat, Doomsday Box (source: https://heyeddi.com/blog).

## Not this quarter
1. Paid ads. Reason: message not proven with strangers. Revisit: day 90.
2. Paid tier or license for the pack. Reason: the pack is MIT and free; revenue question belongs to HeyEddi Code Review and Hub. Revisit: day 90 (founder sets).
3. Outbound to companies. Reason: no named ICP accounts or evidence yet. Revisit: after 8 stranger conversations.
4. Stack-agnostic rewrite. Reason: README says the pack is not a stack-agnostic marketplace. Revisit: next quarter.

## Reality check
Evidence: saved research found the GitHub repo listed with 0 stars and 38 merged PRs on 2026-11-28 (source: https://github.com/HeyEddi-com/heyeddi-skills, last30days run).
Assumption: there are fewer than five external users today, so the motion is a hypothesis. Validate: count distinct non-founder issue authors, installs on skills.sh, and marketplace imports.

## Elevator answer
Open agent skills for Cursor and Claude Code that run product, design, engineering, QA, and PR review as one pipeline in your repo, with a shared `.heyeddi/` folder so agents and people work from the same plan. Free and MIT.

## Open questions
- Is the doctor allowed to be the front door, with the pack as the second step? It reaches every Claude Code and Cursor user with many skills, not only Vue and Firebase teams. (owner: founder)
- Where did each known user first hear of the pack? (owner: founder)
- Is the pack a product on its own or the top of the funnel for HeyEddi Code Review and Hub? (owner: founder)
- Should heyeddi.com get a Skills page? It has none today. (owner: founder)
