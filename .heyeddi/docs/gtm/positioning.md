# Positioning (Dunford canvas)
Status: draft v0.9 | Updated: 2026-11-29 | Owner: founder

## Competitive alternatives
- Assumption: do nothing; prompt the agent and fix the output by hand. Validate: ask "what did you do after the last agent PR you had to redo?"
- Evidence: some users drop skills entirely and talk to the model directly (source: https://news.ycombinator.com/item?id=50366117).
- Evidence: hand-picked lists of skill repos for Claude Code, Codex, and Cursor circulate on X (source: https://x.com/itsharmanjot/status/2126252764619816982).
- Evidence: single-purpose skills such as a security audit skill are promoted as add-ons (source: https://www.instagram.com/reel/DgBf21hyPhC/).
- Evidence: AI code review products compared for coding agents: CodeRabbit, Greptile, Qodo, Cursor Bugbot, Copilot (source: https://x.com/grok/status/2117093047808688616).

## Unique attributes
- Evidence: one pack from intake to PR review with a routing skill (`heyeddi`) and a pipeline map (source: ./README.md#L117, ./skills/heyeddi/SKILL.md).
- Evidence: shared `.heyeddi/` workspace in the repo for product, design, and engineering docs (source: ./docs/heyeddi-folder.md).
- Evidence: opinionated component stack (Quasar, PrimeVue Aura, Vue 3) (source: ./README.md#L122).
- Evidence: permission gate for git and cloud writes (source: ./skills/heyeddi-local-first/SKILL.md).
- Evidence: agent evals per skill (source: ./docs/agent-evals.md).

## Value
Assumption: agents ship work that matches the plan and design the first time, so fewer redo PRs. Validate: count redo PRs before and after install on one repo.

## Who cares most
Assumption: small teams on Vue / FastAPI / Firebase or Flutter who already ship most code through agents. Validate: which segment keeps the pack installed after 30 days.

## Market category
Assumption: "agent workflow pack for product teams" rather than "skills collection". Validate: which phrase gets more replies in five one-to-one notes each.

## Open questions
- Which alternative do people who uninstall go back to? (owner: founder)
- Is HeyEddi CI the reviewer in this story, or a separate product? (owner: founder)
