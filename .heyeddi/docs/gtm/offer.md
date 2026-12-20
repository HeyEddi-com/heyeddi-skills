# Offer
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Buyer
Assumption: tech leads and solo founders shipping Vue / FastAPI / Firebase or Flutter apps through Cursor or Claude Code (see icp.md). Validate: first five conversations.

## Situation
Assumption: agent output drifts from the plan and the design, and review time grows with agent volume. Validate: discovery incident beat.
Evidence: strangers describe review strain under AI-generated volume (source: https://www.reddit.com/r/EngineeringManagers/comments/1xvpirz/).

## Promise
Assumption: your agents follow one pipeline from intake to merged PR, with the plan and design in the repo. Validate: one repo, one feature, before and after.

## Mechanism
Evidence: router skill, intake, design, handoff, engineering audit, pre-merge gate, PR review and respond skills sharing `.heyeddi/` (source: ./README.md#L114 catalog table, ./docs/cross-pillar-workflow.md).

## Proof
Method proof only: agent evals per skill (source: ./docs/agent-eval-results.md). No customer proof yet.
Evidence: heyeddi.com states "No invented logos, no inflated numbers." (source: https://heyeddi.com/).

## Ask
Evidence: install command on the README (source: ./README.md#L35). Micro ask: install one skill on one repo and share the first PR. Hard ask: 30-minute walkthrough of that PR.

## Risk reversal
MIT and free; skills write to `.heyeddi/` and branches; permission gate blocks git and cloud writes without a rule (source: ./skills/heyeddi-local-first/SKILL.md).

## Not for
Evidence: teams wanting a stack-agnostic marketplace, and CI-only users (source: ./README.md#L17). Assumption: teams that forbid agents from writing to the repo. Validate: discovery.

## Narrative spine
Coding agents write most of the code now, but each session starts with no memory of the plan, the design, or last week's decision. The result is drift: work that compiles and still has to be redone. Picking single skills from lists helps one step and leaves the gaps between steps. Doing nothing means the team reviews more and trusts less. HeyEddi Skills runs the whole path as one pipeline: intake writes the plan, design locks tokens, handoff builds, engineering audits, a gate checks before merge, and PR review closes the loop. Everything lands in a `.heyeddi/` folder in your repo, so the next agent and the next person read the same thing. It is free and MIT. Try one skill on one repo and judge it by the PR it produces. It is not for teams that want a framework-agnostic marketplace.

## Objections
1. "I removed my skills; the model is good enough." Assumption: models still lose plan context across sessions. Validate: ask what they redid last week.
2. "Too opinionated a stack." True: Vue, Quasar, PrimeVue, FastAPI, Firebase, Flutter. Other stacks are a disqualifier today.
3. "49 skills is too many." Start with one; the router picks the rest.
4. "Skills run scripts in my repo." Evidence: skill-security lint and a permission gate exist (source: ./README.md#L175).
5. "Who maintains this?" Evidence: one GitHub org, frequent merged PRs (source: https://github.com/HeyEddi-com/heyeddi-skills).

## Big 5 backlog
| Big 5 topic | Content task | Source |
|-------------|--------------|--------|
| Pricing and costs | What the pack costs (free) and what HeyEddi Code Review charges for | pricing.md |
| Problems | Where the pipeline breaks: stacks we do not support | icp.md |
| Comparisons | One pipeline vs a list of single skills vs no skills | positioning.md |
| Reviews and proof | How each skill is evaluated (agent evals) | ./docs/agent-eval-results.md |
| Best-of / who it's for | Best fit: Vue / FastAPI / Firebase teams using Cursor | icp.md |

## Open questions
- Which objection comes up first in real conversations? (owner: founder)
