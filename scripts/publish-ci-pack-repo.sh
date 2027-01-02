#!/usr/bin/env bash
# Materialize packs/heyeddi-ci-skills into a skills.sh-ready publish tree
# (and optionally push to HeyEddi-com/heyeddi-ci-skills).
#
# SSOT remains this hub. The CI repo is a published mirror for skills.sh / npx.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=_lib.sh
source "${SCRIPT_DIR}/_lib.sh"

PACK_FILE="${REPO_ROOT}/packs/heyeddi-ci-skills.json"
OUT_DIR=""
PUSH=0
REMOTE_REPO="HeyEddi-com/heyeddi-ci-skills"
BRANCH="main"

usage() {
  cat <<EOF
Usage: $0 --out <dir> [--push] [--repo owner/name] [--branch main]

  --out     Destination directory (will be created / refreshed)
  --push    git add/commit/push to --repo (requires gh + write access)
  --repo    GitHub repo (default: HeyEddi-com/heyeddi-ci-skills)
  --branch  Branch to push (default: main)
EOF
  exit 1
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --out) OUT_DIR="${2:-}"; shift 2 ;;
    --push) PUSH=1; shift ;;
    --repo) REMOTE_REPO="${2:-}"; shift 2 ;;
    --branch) BRANCH="${2:-}"; shift 2 ;;
    -h|--help) usage ;;
    *) usage ;;
  esac
done

[[ -n "$OUT_DIR" ]] || usage
[[ -f "$PACK_FILE" ]] || { echo "Missing ${PACK_FILE}" >&2; exit 1; }

VERSION="$(python3 -c "import json,sys; print(json.load(open(sys.argv[1], encoding='utf-8'))['version'])" "$PACK_FILE")"
mapfile -t SKILL_NAMES < <(python3 -c "import json,sys; print('\n'.join(json.load(open(sys.argv[1], encoding='utf-8'))['skills']))" "$PACK_FILE")

mkdir -p "$OUT_DIR"
# Refresh skills/ only; keep .git if present
rm -rf "${OUT_DIR}/skills"
mkdir -p "${OUT_DIR}/skills"

for name in "${SKILL_NAMES[@]}"; do
  src="${REPO_ROOT}/skills/${name}"
  [[ -d "$src" ]] || { echo "SSOT missing: ${src}" >&2; exit 1; }
  cp -a "$src" "${OUT_DIR}/skills/${name}"
  echo "  copy skills/${name}"
done

cp -a "${REPO_ROOT}/LICENSE" "${OUT_DIR}/LICENSE"
# HeyEddi Reviewer policy: the release sync deletes files this script does not write.
cp -a "${REPO_ROOT}/eddi-ci.yaml" "${OUT_DIR}/eddi-ci.yaml"

# skills.sh grouping for CI pack only
python3 - "$OUT_DIR" "${SKILL_NAMES[@]}" <<'PY'
import json, sys
from pathlib import Path
out = Path(sys.argv[1])
skills = sys.argv[2:]
data = {
    "$schema": "https://skills.sh/schemas/skills.sh.schema.json",
    "notGrouped": "bottom",
    "groupings": [
        {
            "title": "HeyEddi Code Review",
            "description": "Configure eddi-ci.yaml, respond to HeyEddi findings, diagnose failing checks, and author pipeline YAML. Includes the permission and merge-gate skills they call.",
            "skills": skills,
        }
    ],
}
(out / "skills.sh.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
PY

python3 - "$OUT_DIR" "$VERSION" "${SKILL_NAMES[@]}" <<'PY'
import json, sys
from pathlib import Path
out = Path(sys.argv[1])
version = sys.argv[2]
skills = sys.argv[3:]
# Minimal registry so consumers / agents can see pack version
reg = {
    "name": "heyeddi-ci-skills",
    "version": version,
    "description": "CI-only HeyEddi agent skills (published mirror; SSOT is HeyEddi-com/heyeddi-skills).",
    "skills": skills,
}
(out / "skills-registry.json").write_text(json.dumps(reg, indent=2) + "\n", encoding="utf-8")
PY

cat > "${OUT_DIR}/README.md" <<EOF
# HeyEddi Code Review Skills

[![skills.sh](https://skills.sh/b/HeyEddi-com/heyeddi-ci-skills)](https://skills.sh/HeyEddi-com/heyeddi-ci-skills)

Badge populates after skills.sh indexes the first installs.

**Product-specific agent skills for [HeyEddi Code Review](https://ci.heyeddi.com)**, not a general CI toolkit. Use these when your GitHub App is HeyEddi Code Review: \`eddi-ci.yaml\`, PR findings, failing Checks, and Spot runners.

**Product:** [ci.heyeddi.com](https://ci.heyeddi.com) · **Policy docs:** [ci.heyeddi.com/docs#policy](https://ci.heyeddi.com/docs#policy)

**skills.sh:** [skills.sh/heyeddi-com/heyeddi-ci-skills](https://www.skills.sh/heyeddi-com/heyeddi-ci-skills)

**SSOT:** skills are authored in [\`HeyEddi-com/heyeddi-skills\`](https://github.com/HeyEddi-com/heyeddi-skills) (pack \`heyeddi-ci-skills\`). This repo is the **published skills.sh package** (mirror), not a second authoring tree.

For the broader open toolkit (design, handoff, human PR review, …), install the hub instead.

## Install

\`\`\`bash
npx skills add HeyEddi-com/heyeddi-ci-skills -a cursor -y --skill '*'
\`\`\`

Pin a release:

\`\`\`bash
npx skills add https://github.com/HeyEddi-com/heyeddi-ci-skills/tree/v${VERSION} -a cursor -y --skill '*'
\`\`\`

Full open toolkit (design, handoff, human PR review, …):

\`\`\`bash
npx skills add HeyEddi-com/heyeddi-skills -a cursor -y --skill '*'
\`\`\`

## Pack (v${VERSION})

| Skill | Role |
|-------|------|
| \`@heyeddi-ci-config\` | Author \`eddi-ci.yaml\` from the live policy contract |
| \`@heyeddi-pr-respond\` | Reply to all PR review feedback (human + HeyEddi Code Review) |
| \`@heyeddi-ci-fails\` | Diagnose failing GitHub Checks |
| \`@heyeddi-ci-runners\` | Spot: GHA overflow/always and sealed \`pipeline:\` jobs |
| \`@heyeddi-ci-guide\` | Commands, auth, feedback paths |
| \`@heyeddi\` | Router, working agreement, next step |
| \`@heyeddi-communication\` | Chat style mode from \`stack.json\`, ask only on need |
| \`@heyeddi-setup\` | Repo preferences |
| \`@heyeddi-local-first\` | Permission check for commit, push, PR, merge |
| \`@pre-merge-gate\` | Merge readiness |
| \`@engineering-excellence\` | Engineering and cost audits |
| \`@heyeddi-product\` | Backlog and product review |
| \`@heyeddi-orchestrator\` | Deprecated alias for \`@heyeddi\` |
| \`@heyeddi-intake\` | Prompt to product brief |
| \`@ux-flow-auditor\` | User flow audit |
| \`@heyeddi-pr-review\` | Review a PR with inline findings |

## Product honesty

- **Merging**: below production the agent merges once \`@pre-merge-gate --signoff\` exits 0; a production merge takes the user's yes in the current turn (**authorize merge**, or a yes to a question that names the PR and what it ships)
- **No structured FP API yet** — use PR debate / \`support@heyeddi.com\`
- **Runners**: Spot is shipped; claim a job ran only with Check or Spot evidence
- **PR scratch** under \`.heyeddi/docs/pr-*\` is ephemeral / gitignored

## Hub maintainer

\`\`\`bash
# from HeyEddi-com/heyeddi-skills
./scripts/publish-ci-pack-repo.sh --out /path/to/heyeddi-ci-skills --push
\`\`\`
EOF

# .gitignore for local agent residue
cat > "${OUT_DIR}/.gitignore" <<'EOF'
.agents/
.cursor/
skills-lock.json
__pycache__/
*.pyc
.DS_Store
EOF

echo "Materialized CI pack v${VERSION} → ${OUT_DIR}"

if [[ "$PUSH" -eq 1 ]]; then
  if [[ ! -d "${OUT_DIR}/.git" ]]; then
    git -C "$OUT_DIR" init -b "$BRANCH"
    git -C "$OUT_DIR" remote add origin "git@github.com:${REMOTE_REPO}.git" 2>/dev/null \
      || git -C "$OUT_DIR" remote set-url origin "git@github.com:${REMOTE_REPO}.git"
  fi
  git -C "$OUT_DIR" add -A
  if git -C "$OUT_DIR" diff --cached --quiet; then
    echo "No CI pack changes to commit"
  else
    git -C "$OUT_DIR" commit -m "chore: sync heyeddi-ci-skills pack v${VERSION} from hub"
  fi
  # Tag if missing
  TAG="v${VERSION}"
  if ! git -C "$OUT_DIR" rev-parse -q --verify "refs/tags/${TAG}" >/dev/null; then
    git -C "$OUT_DIR" tag -a "$TAG" -m "HeyEddi Code Review Skills ${TAG}"
  fi
  git -C "$OUT_DIR" push -u origin "HEAD:${BRANCH}"
  git -C "$OUT_DIR" push origin "$TAG" || true
  # GitHub Release (idempotent)
  if ! gh release view "$TAG" --repo "$REMOTE_REPO" >/dev/null 2>&1; then
    gh release create "$TAG" --repo "$REMOTE_REPO" \
      --title "HeyEddi Code Review Skills ${TAG}" \
      --notes "Published mirror of pack \`heyeddi-ci-skills\` v${VERSION} from HeyEddi-com/heyeddi-skills.

\`\`\`bash
npx skills add HeyEddi-com/heyeddi-ci-skills -a cursor -y --skill '*'
\`\`\`
"
  fi
  # Idempotent skills.sh discovery topics (required for indexing)
  if ! gh api --method PUT "repos/${REMOTE_REPO}/topics" \
    -H "Accept: application/vnd.github.mercy-preview+json" \
    --input - <<'TOPICS_EOF'
{"names":["agent-skills","skills-sh","ai-agents","cursor","claude-code","heyeddi","ci"]}
TOPICS_EOF
  then
    echo "Warning: failed to set GitHub topics on ${REMOTE_REPO}" >&2
  else
    echo "Ensured GitHub topics on ${REMOTE_REPO}"
  fi
  echo "Pushed ${REMOTE_REPO}@${BRANCH} (${TAG})"
fi
