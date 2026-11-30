---
source:
  - https://github.com/HeyEddi-com/heyeddi-skills/pull/56
  - https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.8.17
pillar: Agents that prove their work
channel: x
status: draft
format: opinion
proof: [PROOF-07]
cta: link
voice_version: v1
---

## Hook options

1. An agent fix with no failing test first is a guess with a commit message.
2. Our agents now have to break it before they fix it.
3. Frontend bug? The agent signs in with the test login and walks the flow first.

## Draft

An agent fix with no failing test first is a guess with a commit message.

Our agents now write the failing test, then the fix. UI bugs get a Playwright test on the local app with the test login.

https://github.com/HeyEddi-com/heyeddi-skills/pull/56

## Claim map

| Claim | Source |
|---|---|
| "A guess with a commit message" | opinion |
| Failing test first, then fix | https://github.com/HeyEddi-com/heyeddi-skills/pull/56 |
| UI bugs: Playwright, local app, project test login | https://github.com/HeyEddi-com/heyeddi-skills/pull/56 |
| Released (v3.8.17) | https://github.com/HeyEddi-com/heyeddi-skills/releases/tag/v3.8.17 |

## Uncertainties

- The rule is an agent instruction, not an enforced check. "Have to" in hook 2 would overclaim; hook 1 was chosen for that reason.

## QA

Checklist 1 to 8 pass. Opinion marked in the claim map. Decision: pass.
