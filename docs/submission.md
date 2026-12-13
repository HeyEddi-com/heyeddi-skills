# Submitting the packages

**Date:** 2026-12-12 · Status: ready to submit, nothing submitted yet. Each step below needs the founder's account.

Run the local checks first. They are the same ones every channel asks for.

```bash
./scripts/build-packages.py --check          # generated files are current
./scripts/sync-plugins.sh --link             # plugin folders match packs/
python3 scripts/validate-agent-skills.py     # Agent Skills spec: 0 errors required
claude plugin validate .                     # Claude Code: marketplace and plugin manifests
for p in plugins/*/; do claude plugin validate "$p"; done
./scripts/skill-security-scan.sh             # skill-trust and skills-check
```

## Channels

| Channel | What it is | How a package gets there | Needs |
|---------|------------|--------------------------|-------|
| This repo as a Claude Code marketplace | `.claude-plugin/marketplace.json` lists all 12 plugins | Nothing to submit. Users run `/plugin marketplace add HeyEddi-com/heyeddi-skills` | Repo public (it is) |
| Anthropic's directory | Listing inside Claude, read from a GitHub repo | Developer portal at claude.ai/directory/manage; the portal's Validate checks README, license and name | Founder's claude.ai plan and role, [Directory Terms and Policy](https://claude.com/docs/plugins/submit) accepted |
| `claude-plugins-official` | Anthropic's own marketplace | Not open to submission forms | None: do not wait on it |
| skills.sh | Vercel's index of skills repos | Nothing to submit: public repos with `SKILL.md` are indexed. Layout comes from `skills.sh.json` | Reindex can lag |
| Cursor Team and Public marketplace | `.cursor-plugin/marketplace.json` | Team: admin imports the repo. Public: cursor.com/marketplace/publish | Founder's Cursor account |
| Other agents (Codex, Gemini CLI, Copilot) | They read `.agents/skills/` or the same `SKILL.md` | `npx skills add HeyEddi-com/heyeddi-skills -a <agent> --skill <name>` | Nothing |
| Spec-clean copy for another repo or a PR | Strict Agent Skills validators reject `version`, `product-version`, `author` | `./scripts/export-skills.py --package core --out <new folder> --spec-clean` | A folder that does not exist yet |

## Which packages to submit first

Submit in this order. Each one is useful alone, and the first two need no stack.

1. `core` (`heyeddi-core-skills`): the always-on spine.
2. `review` (`heyeddi-review-skills`): PR review and response. Pulls in `core`.
3. `ci` (`heyeddi-ci-skills`): already published as its own mirror repo.
4. `gtm` and `video`: stack-neutral, no requirements.
5. The stack packages (`vue-ui`, `web-engineering`, `flutter`) last: they are opinionated and say so.

## Listing text (from the repo, no claims beyond it)

- Name: HeyEddi Core. One line: the always-on skills that make an agent run a request to completion, ask permission only for risky steps, test first, and gate a merge.
- Install line: `/plugin install heyeddi-core-skills@heyeddi-skills`.
- Support and privacy URLs: the founder sets them. `plugin.json` has no `privacyPolicyUrl` or `supportUrl` yet, and the directory reads them from there.

## Before pressing submit

- [x] `claude plugin validate .` and `claude plugin validate plugins/heyeddi-core-skills` pass (run 2026-12-12 with Claude Code on this machine). Rerun after any change; the directory also runs a safety scan and a policy review this command does not.
- [ ] The portal's Validate passes for the repo.
- [ ] The plugin skills folders are real folders in the published tree. In this repo they are symlinks to `skills/<name>`; `sync-plugins.sh --copy` materializes copies. Publish from a copy-mode tree (`publish-ci-pack-repo.sh` does this for CI) if a channel rejects symlinks.
- [ ] A short demo or screenshot exists for the listing (founder).
- [ ] The nav link, project page and posts on heyeddi.com and hi.heyeddi.com exist, so a person who clicks through lands somewhere (website scope, separate repo).
