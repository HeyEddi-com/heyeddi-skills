# Voice and positioning for content

Version: v1, 2026-11-29. Frozen until 2026-12-13.
Core positioning: ../positioning.md (read first). ICP: ../icp.md. Both are draft v0.9 written by `heyeddi-gtm`; this file copies from them and does not overrule them.

## Who it's for
- Evidence: small teams and solo founders on Vue + FastAPI + Firebase or Flutter who ship through Cursor or Claude Code (source: ../icp.md Must-haves, README.md#L12).
- Evidence: champion is a tech lead or solo founder whose agent PRs drift from the plan (source: ../icp.md Personas).
- Assumption: readers run more than one agent session at a time on one repo. Validate: ask in replies to the session markers post.

## Who it's against
- Evidence: teams wanting a stack-agnostic skills marketplace (source: ../icp.md Disqualifiers).
- Evidence: enterprise platform teams buying a governed tool (source: ../icp.md Titles, Exclude).
- No posts for the "AI will replace developers" crowd or the "never use AI" crowd. We write for people already shipping with agents.

## Category
- Assumption: "agent workflow pack for product teams" (source: ../positioning.md Market category, not validated).
- Search words we expect: "Cursor rules", "Claude Code skills", "AGENTS.md", "AI agent guardrails". Assumption: untested. Validate: compare replies per phrase.

## Proof posture
- Mechanism first: say what the script checks and what it refuses. Every mechanism links to its PR or release.
- Numbers only when a PR or release states them, quoted as stated, with the link.
- Test counts are engineering proof, not user outcomes. Use sparingly and never as "quality" claims.
- Opinion is marked as opinion.
- No customer names or quotes: the library has no permitted rows yet.

## Banned claims
- No percentages or dollar savings unless a PR states them with a method. The only dollar figure on file is the Firestore bill in PR 60, and it is the problem, not a saving.
- No "works with any stack" or "any framework": the README says the opposite.
- No "autonomous", "hands off" or "set and forget": every skill keeps a human gate on production and posting.
- No "shipped" for anything without a release tag.
- No claim that the cost gate stops spend at runtime: PR 60 says a billing alert notifies and does not stop spend.

## Words we use
agent, session, worktree, gate, check, PR, release, read, write, budget, test first, merged, shipped (with a tag).

## Words we never use
Every word on the PROSE_ANTI_SLOP banned list (not repeated here, since listing them trips verify_prose), plus: game-changer, revolutionary, supercharge, 10x, effortless, magic, thrilled to announce, in today's fast-moving world.

## Exemplars
- Good: "A few Firestore reads ran to over 30 million a day on a barely used project. The bill passed 1,000 USD. Nothing priced the change before it shipped. Now the agent prices it on the branch." Each sentence maps to PR 60.
- Almost: "Our new cost gate saves you thousands on cloud bills." Unsourced saving, fails Banned claims line 1.

## Who posts
- Assumption: the founder posts on LinkedIn and X from a personal profile; the repo changelog is the release notes. Validate: founder confirms. Author name: [NEED_DATA: which profile posts, and does a company page exist?]
- Pillar split: founder covers all three pillars until a second author exists.
