# Evidence log
Status: draft v0.9 | Updated: 2026-12-12 | Owner: founder

## Claims
| Id | Claim | Source | Status | What would flip it |
|----|-------|--------|--------|--------------------|
| C1 | The pack is "battle-tested" | ./README.md#L13 | Assumption | Three external users report the same skill failing on their repo |
| C2 | One coherent pack beats picking single skills | ./README.md#L5 | Assumption | Installers keep only one or two skills after 30 days |
| C3 | A shared `.heyeddi/` workspace keeps agents and humans aligned | ./README.md#L5 | Assumption | Users ignore or delete `.heyeddi/` |
| C4 | Teams on HeyEddi or Vue + FastAPI + Firebase / Flutter are the audience | ./README.md#L11 | Assumption | Most installers run other stacks |
| C5 | heyeddi.com sells GTM, pricing, build, and sales help ("Define it, price it, build it, sell it.") | https://heyeddi.com/ | Assumption (site claim, not about this pack) | Visitors from the pack never click Hub or CI |
| R1 | last30days run "AI code review tools" (incl. on X), saved before 2026-11-29 | ~/Documents/Last30Days/ai-code-review-tools-raw-v3.md, ~/Documents/Last30Days/ai-code-review-tools-on-x-raw-v3x.md | Market signal | Next run on "agent skills" shows different talk |

| R2 | Public reports of duplicate and conflicting skills, and context spent on them (web search 2026-12-12; not a last30days run) | https://github.com/anthropics/skills/issues/189, https://claudeissues.com/issue/34122-plugin-skills-loaded-twice-from-cache-and-marketplaces-directories, https://claudeissues.com/issue/49170-bug-unnecessary-plugin-documentation-auto-loaded-at-session-start-consuming-35-c | Market signal | A last30days run on "claude code skills" shows the talk is about something else |

Assumption: no last30days run exists on the pack's own category ("agent skills", "AGENTS.md workflow"). Validate: run `/last30days agent skills for Cursor --competitors` and compare with R1.

## Conversations
| Id | Who (title, size band, how found) | Friend? | Problem in their words | Tried / paid | Ask and outcome | Hypothesis |
|----|-----------------------------------|---------|------------------------|--------------|-----------------|------------|
| (none logged yet) | | | | | | |

## Patterns
Market signals from strangers, not customer evidence:
- Evidence: an AI coding user says agents optimize locally and lose global coherence on a large project (source: https://www.reddit.com/r/ChatGPTCoding/comments/1y1p5do/the_biggest_problem_ive_found_with_ai_coding/).
- Evidence: a solo builder reports worktree sprawl across 30+ projects and 5 coding agents (source: https://www.reddit.com/r/ChatGPTCoding/comments/1y6qp2v/1_year_of_solobuilding_with_ai_left_me_with_30/).
- Evidence: people ask how to stack AI dev tools across prototyping, coding, and context to spend less time fixing agent mistakes (source: https://www.reddit.com/r/ChatGPTCoding/comments/1y21n1i/how_are_you_stacking_your_ai_dev_tools_across/).
- Evidence: a thread asks what breaks in code review under AI-generated volume (source: https://www.reddit.com/r/EngineeringManagers/comments/1xvpirz/).
Assumption: none of these is a pattern for this ICP yet. Patterns need three or more independent conversations. Validate: log eight conversations.

- Evidence: people share a community check for skill name clashes, which shows the problem is felt enough to get a tool (source: https://skills.sh/plinde/claude-plugins/check-skill-conflicts).

## Anti-signals
- Evidence: one HN user removed all skills after a model upgrade and now talks to the model directly (source: https://news.ycombinator.com/item?id=50366117).
- Evidence: a post claims Anthropic's built-in review replaces a long list of review tools (source: https://x.com/shokhkarim1212/status/2125122260348395640).

## Gate status
Conversations with ICP-fit non-friends: 0 of 8. With a real ask: 0 of 3. Positioning, packaging, and price bands stay Assumption.

## Open questions
- Who are five ICP-fit people we can talk to this week? (owner: founder)
- Which one sentence will we not say publicly yet? (owner: founder)
