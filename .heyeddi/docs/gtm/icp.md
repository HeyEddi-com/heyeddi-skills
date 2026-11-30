# ICP card
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Product one-liner
Evidence: open agent toolkit for Cursor covering intake, design, engineering, QA, and PR review with a shared `.heyeddi/` workspace (source: ./README.md#L5).

## Must-haves
- Evidence: uses Cursor or Claude Code (install targets `-a cursor` and `--agent claude-code`) (source: ./README.md#L35, ./README.md#L53).
- Evidence: Vue + FastAPI + Firebase and/or Flutter app stack (source: ./README.md#L12). Stranger check: `package.json` with `vue`, `pyproject.toml` with `fastapi`, `firebase.json`, or `pubspec.yaml` in a public repo.
- Evidence: code on GitHub with pull requests (PR review and respond skills use `gh`) (source: ./docs/pr-workflows.md).
- Assumption: team of 1 to 10 builders shipping with agents daily. Validate: ask installers team size.

## Signals
- Assumption: repo has an `AGENTS.md`, `.cursor/rules/`, or `.claude/` folder committed recently. Validate: fit rate of accounts found this way.
- Assumption: public posts about coding agents breaking coherence across a large project. Validate: reply rate to one-to-one notes on those posts.
- Evidence: strangers describe agents losing global coherence on a year-long project (source: https://www.reddit.com/r/ChatGPTCoding/comments/1y1p5do/the_biggest_problem_ive_found_with_ai_coding/).

## Disqualifiers
- Evidence: teams wanting a stack-agnostic skills marketplace (source: ./README.md#L17).
- Evidence: CI-only needs go to the sibling `heyeddi-ci-skills` pack (source: ./README.md#L18).
- Assumption: teams that ban agents from writing to the repo. Validate: ask in discovery.

## Titles
Include: founder, solo developer, tech lead, staff engineer, design engineer.
Exclude: procurement, enterprise platform teams buying a governed tool.

## Examples
Dream (3): Assumption: founder to name. Validate: founder lists three.
Trap (3): Assumption: founder to name. Validate: founder lists three.

Fitting account types (by observable traits, no names):
1. Solo founder with a public Vue + FastAPI repo and an `AGENTS.md`.
2. Two to five person agency shipping Firebase apps, repos with `.cursor/rules/`.
3. Flutter studio with FastAPI backends and PR review on GitHub.
4. Design engineer posting Cursor screenshots of Vue + PrimeVue work.
5. Open source maintainer of a Vue app whose PR count rose with agent use.

Rejects:
1. React + Next.js shop with no Vue or Flutter.
2. Enterprise team on GitLab or Bitbucket only.
3. Teams asking for a hosted no-code agent builder.

## Personas
| Role | Titles | Situation | Open with |
|------|--------|-----------|-----------|
| Champion | tech lead, solo founder | Assumption: agents ship code that drifts from the design and the plan. Validate: discovery incident beat | Last agent PR you had to redo |
| Economic buyer | founder | Assumption: pays nothing for the pack; time is the cost. Validate: ask what they pay for agent tools today | Hours lost to agent cleanup |
| Blocker | security lead | Assumption: wary of skills that run scripts. Validate: ask in discovery | Evidence: skill-security lint exists (source: ./README.md#L175) |
| User | developer, designer | Assumption: wants one install, not 49 choices. Validate: first-skill question | One command install |

## Stranger test
Result: 4 of 4 must-haves have an outside check (agent config folders, stack files, GitHub PRs); team size is checkable only roughly from contributors. Signals: 2 of 2 checkable by public search. Disqualifiers: 2 of 3 checkable from stack files; "bans agents" needs discovery. Removed: "values quality" (not observable). Still needs the founder: dream and trap accounts, and a human stranger test.

## Open questions
- Which three users are perfect fits and which three wasted time? (owner: founder)
- Hand this card to someone outside the company for five fits and three rejects. (owner: founder)
- Is the Vue / Flutter stack a must-have or a current limit you plan to drop? (owner: founder)
