#!/usr/bin/env bash
# Safely load the shared integration baseline for a new human/AI task.

set -euo pipefail

repo_root="$(git rev-parse --show-toplevel)"
cd "${repo_root}"

if [[ -n "$(git status --porcelain)" ]]; then
  echo "Refusing to switch branches: the worktree is not clean." >&2
  echo "Inspect git status and the active task before syncing." >&2
  exit 1
fi

git fetch --prune origin
git switch develop
git pull --ff-only origin develop

local_commit="$(git rev-parse develop)"
remote_commit="$(git rev-parse origin/develop)"
if [[ "${local_commit}" != "${remote_commit}" ]]; then
  echo "develop and origin/develop do not match after fast-forward pull." >&2
  exit 1
fi

echo "Shared integration baseline ready: ${local_commit}"
