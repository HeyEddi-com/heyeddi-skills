# Submitting the packages

**Date:** 2026-12-28 · Status: Verified status requested (`CASE-A5875933`), waiting for Anthropic. No plugin is submitted yet.

## What is required

The portal (claude.ai/directory/manage) is stricter than `claude plugin validate`. Checked by validating `heyeddi-core` there on 2026-12-28.

| Item | Required? | State |
|------|-----------|-------|
| Verified organization | **Yes**, to ship scripts or our frontmatter keys | Requested. `heyeddi.com` is proven by a DNS TXT record in `heyeddi-infra` |
| `plugin.json` with a `name`, and a license | Yes | Done for all 12 |
| README of 40 words or more in each plugin | Yes | Done: `build-packages.py` writes them |
| No symbolic links | Yes | Done: submit the `directory` branch, never `main` |
| No finding the scan refuses (credential use, download-and-run text, files it cannot read) | Yes, also when Verified | Keep install commands and example URLs out of skill texts and script messages |
| Contact email, data handling answers, four acknowledgements | Yes, in the form | Founder. Answers below |
| Privacy policy URL, support URL, screenshots | No | Not asked |

## Anthropic's directory

1. Open [claude.ai/directory/manage](https://claude.ai/directory/manage). It needs a paid Claude plan.
2. Choose **Submit new**, then **Plugin bundle**.
3. Source: repository `HeyEddi-com/heyeddi-skills`, branch `directory`, plugin path from the table below.
4. Run **Validate**, then fill in the data handling and compliance steps.
5. Submit. One organization can submit 10 times in 24 hours.

Submit in this order. Each path is one submission.

| Order | Plugin path |
|-------|-------------|
| 1 | `plugins/heyeddi-core` |
| 2 | `plugins/heyeddi-reviewer` |
| 3 | `plugins/heyeddi-ci-skills` |
| 4 | `plugins/heyeddi-growth` |
| 5 | `plugins/heyeddi-studio` |

The stack packages (`heyeddi-vue`, `heyeddi-fullstack`, `heyeddi-flutter`) can follow.

## Data handling answers

- The plugins are skills and local scripts. They have no MCP server, no hooks in the plugin folders and no telemetry to HeyEddi.
- Scripts read public pages and documentation that the task needs: a site to audit, framework docs, the HeyEddi Code Review policy contract, video assets from GitHub.
- The pull request skills post replies to GitHub with the user's own `gh` sign-in.
- HeyEddi receives and keeps no user data from these plugins.
- The skills are for software work and are not aimed at people under 18.

## Before pressing submit

```bash
./scripts/build-packages.py --check
python3 scripts/build-directory-tree.py --out /tmp/heyeddi-directory
for p in /tmp/heyeddi-directory/plugins/*/; do claude plugin validate "$p" --profile directory; done
./scripts/skill-security-scan.sh
```

The directory also runs a safety scan and a policy review that these commands do not.

## Other channels

| Channel | How a package gets there | Needs |
|---------|--------------------------|-------|
| This repo as a Claude Code marketplace | `/plugin marketplace add HeyEddi-com/heyeddi-skills` | Nothing |
| skills.sh | Public repos with `SKILL.md` are indexed | Nothing |
| Codex, Gemini CLI, Copilot | `npx skills add HeyEddi-com/heyeddi-skills -a <agent> --skill <name>` | Nothing |
| Cursor Team marketplace | An admin imports the repo | Founder's Cursor account |
| Cursor public marketplace | [cursor.com/marketplace/publish](https://cursor.com/marketplace/publish). Its requirements could not be read without signing in | Founder's Cursor account |
| `claude-plugins-official` | Not open to submissions | None |
