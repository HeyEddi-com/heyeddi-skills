# Pain and proof library

Mined from merged PRs and releases since 2026-11-01 and from saved last30days runs (`scripts/import_signals.py`, folder ~/Documents/Last30Days). Signals are paraphrased, no handles.

## Rows

| ID | Type | Statement (job story for pains) | Source (link) | Flag (green, yellow, red) | Pillar |
|---|---|---|---|---|---|
| PAIN-01 | Pain | When an agent writes data access code, I want to know what it costs per month before merge, so I can avoid a surprise bill | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 | green | Bills nobody priced |
| PAIN-02 | Pain | When several agent sessions share one repo, I want each to touch only its own worktree, so I can trust what it commits and cleans up | https://github.com/HeyEddi-com/heyeddi-skills/pull/70 | green | Many agents, one repo |
| PAIN-03 | Pain | When an agent fixes a bug, I want a failing test first, so I can see the fix proved and not just claimed | https://github.com/HeyEddi-com/heyeddi-skills/pull/56 | green | Agents that prove their work |
| PAIN-04 | Pain | When an agent ends a run, I want the work done instead of a list of leftovers, so I can review a finished change | https://github.com/HeyEddi-com/heyeddi-skills/pull/71 | green | Agents that prove their work |
| PAIN-05 | Pain | When agents push more PRs, I want CI to keep up without a bigger bill, so I can merge the same day | https://www.reddit.com/r/vibecoding/comments/1y1y8ax/ | green | Bills nobody priced |
| PAIN-06 | Pain | When I debug production, I want the agent to read logs without asking every time, but never write, so I can move fast and stay safe | https://github.com/HeyEddi-com/heyeddi-skills/pull/81 | green | Many agents, one repo |
| OBJ-01 | Objection | Verification has not kept pace with AI-written code (public study headline on HN) | https://www.techradar.com/pro/nearly-all-software-teams-admit-to-shipping-ai-generated-code-as-study-finds-verification-has-not-kept-pace-with-that-shift | green | Agents that prove their work |
| OBJ-02 | Objection | Some builders drop skills and talk to the model directly | https://news.ycombinator.com/item?id=50366117 | green | Agents that prove their work |
| OBJ-03 | Objection | Per-minute rounding makes short CI jobs cost more than they run | https://x.com/yonasbe/status/2125714889922740584 | green | Bills nobody priced |
| PROOF-01 | Proof | `estimate_change_cost.py` prices Firestore reads, min instances, model calls, cron, CI runners and polling from the branch diff, no cloud API calls | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 , https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.8.20 | green | Bills nobody priced |
| PROOF-02 | Proof | Firestore detector fails `--check` above 1,000,000 reads a day by default | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 | green | Bills nobody priced |
| PROOF-03 | Proof | Origin story: Firestore reads ran to over 30 million a day on a barely used project, bill passed 1,000 USD | https://github.com/HeyEddi-com/heyeddi-skills/pull/60 | yellow | Bills nobody priced |
| PROOF-04 | Proof | `session_worktree.py` claim, check, handoff, list; marker in the worktree's git dir; owner, contributor, read only | https://github.com/HeyEddi-com/heyeddi-skills/pull/70 , https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.8.24 | green | Many agents, one repo |
| PROOF-05 | Proof | A CI test run from a pre-push hook inherited GIT_DIR and wrote `user.name test` into the real repo config; script now strips GIT_DIR and GIT_WORK_TREE | https://github.com/HeyEddi-com/heyeddi-skills/pull/70 | green | Many agents, one repo |
| PROOF-06 | Proof | Cheap reads on prod run without a question; `bq` with no byte cap, bucket syncs and dumps ask (`read_costly`); writes on prod stay denied | https://github.com/HeyEddi-com/heyeddi-skills/pull/81 , https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.11.0 | green | Many agents, one repo |
| PROOF-07 | Proof | Bug fixes start from a failing test; frontend bugs use Playwright with the project test login on the local app | https://github.com/HeyEddi-com/heyeddi-skills/pull/56 , https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.8.17 | green | Agents that prove their work |
| PROOF-08 | Proof | "Finish it" rule: Needs you and Next can no longer hold leftovers | https://github.com/HeyEddi-com/heyeddi-skills/pull/71 , https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.8.25 | green | Agents that prove their work |
| HYP-01 | Hypothesis | Teams running several agent sessions will adopt session markers first (planned test, not a result) | none yet | red | Many agents, one repo |
| TRAP-01 | Trap | "AI coding is the future" (fits any SaaS; no job) | none | red | none |

Note: PROOF-03 is yellow because it describes a real project's bill. Assumption: the project is HeyEddi's own. Validate: founder confirms before the LinkedIn draft goes out.

## Big 5 gaps
- Cost: PAIN-01, PROOF-01 to 03 cover cloud cost; nothing on what the pack itself costs (it is free; confirm wording).
- Problems: covered.
- Comparisons: no rows comparing against CodeRabbit, Greptile, plain AGENTS.md. Gap.
- Reviews: no user reviews or permitted quotes. Gap.
- Best-of: no "best Claude Code skills" row. Gap.
