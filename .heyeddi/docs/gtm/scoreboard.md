# Scoreboard
Status: draft v0.9 | Updated: 2026-12-12 | Owner: founder

## WIG
Assumption: reach N repos outside HeyEddi that run the pack weekly by 2027-02-27. N: unknown (founder sets). Validate: baseline from the active-repo count below.

## Lag measure
Active external repos (definition below). Baseline: unknown. Target: unknown (founder sets). Deadline: 2027-02-27.
Evidence: the repo collects no telemetry; skills.sh install counts come from the Vercel CLI (source: ./README.md#L109).

## Lead measures
1. Stranger conversations held per week with ICP-fit builders.
2. First-run reports per week: a new user shares a PR or `.heyeddi/` folder made with the pack.
3. Doctor reports per week: a stranger pastes the output of `skill_packages.py overlaps` and says what they changed.

## Quality guards
- Share of conversations that are ICP-fit (guards lead 1).
- Share of first runs that end in a merged PR (guards lead 2).
- Repos still using the pack in week three (deliver guard).
- Share of doctor reports that lead to one package install (guards lead 3: attention that never installs is vanity).

## Demoted vanity
Raw skills.sh install count, GitHub stars, X impressions, posts published, skills added to the catalog.

## Definitions
- Lead: a named builder whose public repo passes all must-haves.
- ICP-fit: passes every must-have and hits no disqualifier.
- Meeting held: a conversation took place (call or written thread with a reply).
- Opportunity: ICP-fit, problem acknowledged, agreed to install on a named repo by a date.
- Closed-won: active external repo, meaning the pack produced a merged PR there in the last 14 days.

## Napkin math
ICP builders reached (unknown) x reply (unknown) x install (unknown) x first merged PR (unknown) x week-three use (unknown). Evidence: GitHub repo had 0 stars on 2026-11-28 (source: https://github.com/HeyEddi-com/heyeddi-skills). Retention rate: unknown until about 20 installs are tracked.

## Open questions
- How will we learn who installed, given no telemetry? (owner: founder)
- What is N for the WIG? (owner: founder)
