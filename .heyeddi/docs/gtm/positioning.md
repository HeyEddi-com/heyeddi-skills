# Positioning (Dunford canvas)
Status: draft v0.9 | Updated: 2026-12-12 | Owner: founder

## Competitive alternatives
- Assumption: do nothing; prompt the agent and fix the output by hand. Validate: ask "what did you do after the last agent PR you had to redo?"
- Evidence: some users drop skills entirely and talk to the model directly (source: https://news.ycombinator.com/item?id=50366117).
- Evidence: hand-picked lists of skill repos for Claude Code, Codex, and Cursor circulate on X (source: https://x.com/itsharmanjot/status/2126252764619816982).
- Evidence: single-purpose skills such as a security audit skill are promoted as add-ons (source: https://www.instagram.com/reel/DgBf21hyPhC/).
- Evidence: AI code review products compared for coding agents: CodeRabbit, Greptile, Qodo, Cursor Bugbot, Copilot (source: https://x.com/grok/status/2117093047808688616).

- Evidence: users report duplicate skills in the context window when two plugins ship the same skills (source: https://github.com/anthropics/skills/issues/189).
- Evidence: users report plugin skills loaded twice from the cache and marketplaces folders (source: https://claudeissues.com/issue/34122-plugin-skills-loaded-twice-from-cache-and-marketplaces-directories).
- Evidence: a community skill checks for name clashes between local and plugin skills (source: https://skills.sh/plinde/claude-plugins/check-skill-conflicts).

## Unique attributes
- Evidence: the inventory reads project, user and plugin skill folders, groups skills by the job they do, and names a winner for each overlap with the rule that decided it (source: ./skills/heyeddi/scripts/_overlap.py, ./skills/heyeddi/reference/capabilities.json).
- Evidence: installable in parts: 12 packages with declared requirements, each also published as a Claude Code plugin (source: ./packs/, ./.claude-plugin/marketplace.json).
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
Assumption: a second candidate is "skill doctor and setup for coding agents", which a person with 50 or more skills can say in one breath. Validate: send five people each phrase and compare replies.
Assumption: "agent workflow pack for product teams" rather than "skills collection". Validate: which phrase gets more replies in five one-to-one notes each.

## Open questions
- Which alternative do people who uninstall go back to? (owner: founder)
- Is HeyEddi Code Review the reviewer in this story, or a separate product? (owner: founder)
