#!/usr/bin/env bash
# Commit the symlink-free marketplace tree to the `directory` branch and push it.
# Usage: ./scripts/publish-directory-branch.sh [--remote origin] [--branch directory] [--no-push]
set -euo pipefail

cd "$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)"
REMOTE=origin BRANCH=directory PUSH=1
while [[ $# -gt 0 ]]; do
  case "$1" in
    --remote) REMOTE="$2"; shift 2 ;;
    --branch) BRANCH="$2"; shift 2 ;;
    --no-push) PUSH=0; shift ;;
    *) echo "Unknown option: $1" >&2; exit 1 ;;
  esac
done

STAGE="$(mktemp -d)" INDEX="$(mktemp -u)"
trap 'rm -rf "$STAGE" "$INDEX"' EXIT
python3 scripts/build-directory-tree.py --out "$STAGE/tree"

GIT_DIR_ABS="$(git rev-parse --absolute-git-dir)"
TREE="$(cd "$STAGE/tree" && GIT_INDEX_FILE="$INDEX" git --git-dir="$GIT_DIR_ABS" --work-tree=. add -A -f . \
  && GIT_INDEX_FILE="$INDEX" git --git-dir="$GIT_DIR_ABS" write-tree)"

PARENT=()
if git fetch -q "$REMOTE" "$BRANCH" 2>/dev/null; then
  OLD="$(git rev-parse FETCH_HEAD)"
  if [[ "$(git rev-parse "$OLD^{tree}")" == "$TREE" ]]; then
    echo "Branch $BRANCH already matches this tree"
    exit 0
  fi
  PARENT=(-p "$OLD")
fi

export GIT_AUTHOR_NAME="${GIT_AUTHOR_NAME:-github-actions[bot]}"
export GIT_AUTHOR_EMAIL="${GIT_AUTHOR_EMAIL:-41898282+github-actions[bot]@users.noreply.github.com}"
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
COMMIT="$(git commit-tree "$TREE" "${PARENT[@]}" -m "chore: directory tree from $(git rev-parse --short HEAD)")"
if [[ "$PUSH" == 1 ]]; then
  git push -q "$REMOTE" "$COMMIT:refs/heads/$BRANCH"
  echo "Pushed $COMMIT to $REMOTE/$BRANCH"
else
  echo "Built $COMMIT (not pushed)"
fi
