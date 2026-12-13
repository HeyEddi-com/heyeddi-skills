#!/usr/bin/env bash
# Install skills from this hub into a project or globally via npx skills (Cursor by default).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=_lib.sh
source "${SCRIPT_DIR}/_lib.sh"

usage() {
  cat >&2 <<'EOF'
Usage:
  install-skills.sh --all [--global] [--agent <name>] [--project <path>]
  install-skills.sh <skill-name> [--global] [--agent <name>] [--project <path>]
  install-skills.sh --package <id> [--global] [--agent <name>] [--project <path>]

Installs from skills/<name>/ in this hub using: npx skills add <path> -a <agent>

Options:
  --package <id>    Install a package and the packages it requires (core, review, ci, ...; see docs/packages.md). Repeatable
  --agent <name>    Target agent for the skills CLI (default: cursor; e.g. claude-code)
  --global          Install for all projects (cursor: ~/.cursor/skills/, claude-code: ~/.claude/skills/)
  --project <path>  Target project directory (default: current directory)
  --copy            Pass --copy to skills CLI (no symlinks)
  -y                Skip confirmation prompts

Examples:
  ./scripts/install-skills.sh visual-auditor --global
  ./scripts/install-skills.sh --all --project ~/Projects/my-vue-app
  ./scripts/install-skills.sh --all --global --agent claude-code
  ./scripts/install-skills.sh --package core --package review --global --agent claude-code
EOF
  exit 1
}

GLOBAL=false
PROJECT="."
AGENT="cursor"
COPY_FLAG=()
YES_FLAG=()
SKILLS=()
ALL=false
PACKAGES=()

while [[ $# -gt 0 ]]; do
  case "$1" in
    --all) ALL=true; shift ;;
    --package)
      [[ $# -ge 2 ]] || usage
      validate_skill_name "$2"
      PACKAGES+=("$2"); shift 2 ;;
    --global) GLOBAL=true; shift ;;
    --project) PROJECT="$2"; shift 2 ;;
    --agent)
      [[ $# -ge 2 ]] || usage
      if [[ ! "$2" =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
        echo "Error: agent must be lowercase kebab-case (e.g. cursor, claude-code)" >&2
        exit 1
      fi
      AGENT="$2"; shift 2 ;;
    --copy) COPY_FLAG=(--copy); shift ;;
    -y) YES_FLAG=(-y); shift ;;
    -h|--help) usage ;;
    *)
      validate_skill_name "$1"
      SKILLS+=("$1")
      shift
      ;;
  esac
done

if $ALL; then
  for dir in "${REPO_ROOT}/skills"/*/; do
    [[ -d "$dir" ]] || continue
    name="$(basename "$dir")"
    [[ "$name" == .* ]] && continue
    SKILLS+=("$name")
  done
fi

for pkg in "${PACKAGES[@]}"; do
  mapfile -t from_pkg < <(python3 - "$pkg" "${REPO_ROOT}" <<'PY'
import json, sys
sys.path.insert(0, sys.argv[2] + "/scripts/lib")
import packages as pk
packs = pk.load_packs()
if sys.argv[1] not in packs:
    sys.exit(f"unknown package {sys.argv[1]}; ids: {', '.join(packs)}")
print("\n".join(pk.bundle(packs, sys.argv[1])))
PY
)
  SKILLS+=("${from_pkg[@]}")
done
if [[ ${#SKILLS[@]} -gt 0 ]]; then
  mapfile -t SKILLS < <(printf '%s\n' "${SKILLS[@]}" | awk '!seen[$0]++')
fi

[[ ${#SKILLS[@]} -eq 0 ]] && usage

PROJECT="$(cd "$PROJECT" && pwd)"
GLOBAL_FLAG=()
$GLOBAL && GLOBAL_FLAG=(-g)

for name in "${SKILLS[@]}"; do
  src="${REPO_ROOT}/skills/${name}"
  if [[ ! -f "${src}/SKILL.md" ]]; then
    echo "Error: missing ${src}/SKILL.md" >&2
    exit 1
  fi
  echo "Installing ${name} from ${src} → ${PROJECT} [${AGENT}] ($($GLOBAL && echo global || echo project))..."
  (
    cd "$PROJECT"
    npx skills add "$src" -a "$AGENT" "${GLOBAL_FLAG[@]}" "${COPY_FLAG[@]}" "${YES_FLAG[@]}"
  )
done

echo "Done."
