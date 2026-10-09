#!/usr/bin/env bash
# Read-only preflight for a team member's machine or a new AI session.
# It only reads configuration and refreshes remote-tracking refs (git fetch);
# it never switches branches, commits, pushes, resets or deletes anything.
# Compatible with macOS bash 3.2.

set -u

expected_repo="oguzhanelmas0/IKA"
failures=0
warnings=0

pass() { echo "PASS  $*"; }
warn() { echo "WARN  $*"; warnings=$((warnings + 1)); }
fail() { echo "FAIL  $*"; failures=$((failures + 1)); }

if ! repo_root="$(git rev-parse --show-toplevel 2>/dev/null)"; then
  echo "FAIL  Not inside a Git repository. Clone first: git clone git@github.com:${expected_repo}.git"
  exit 1
fi
cd "${repo_root}" || exit 1

# 1. Correct remote
origin_url="$(git remote get-url origin 2>/dev/null || true)"
case "${origin_url}" in
  *"${expected_repo}"*) pass "origin -> ${origin_url}" ;;
  "") fail "No 'origin' remote. Expected github.com/${expected_repo}" ;;
  *) fail "origin is '${origin_url}', expected github.com/${expected_repo}" ;;
esac

# 2. Commit identity
name="$(git config user.name || true)"
email="$(git config user.email || true)"
if [ -n "${name}" ] && [ -n "${email}" ]; then
  pass "Git identity: ${name} <${email}>"
else
  fail "Git identity missing. Run: git config --global user.name \"Ad Soyad\" && git config --global user.email \"<github-noreply-email>\""
fi

# 3. Network/authentication to GitHub
if git ls-remote --heads origin develop >/dev/null 2>&1; then
  pass "GitHub reachable and authenticated for origin"
  git fetch --prune --quiet origin && pass "Fetched origin (remote-tracking refs refreshed)"
  remote_ok=1
else
  fail "Cannot reach origin. Check SSH key/HTTPS login and collaborator invitation. Until fixed, work is LOCAL_ONLY_NOT_SHARED."
  remote_ok=0
fi

# 4. Local develop tracks origin/develop and is current
if git show-ref --verify --quiet refs/heads/develop; then
  upstream="$(git rev-parse --abbrev-ref "develop@{upstream}" 2>/dev/null || true)"
  if [ "${upstream}" = "origin/develop" ]; then
    pass "Local develop tracks origin/develop"
  else
    warn "Local develop does not track origin/develop. Run: git branch --set-upstream-to=origin/develop develop"
  fi
  if [ "${remote_ok}" = "1" ]; then
    behind="$(git rev-list --count develop..origin/develop 2>/dev/null || echo 0)"
    ahead="$(git rev-list --count origin/develop..develop 2>/dev/null || echo 0)"
    if [ "${behind}" != "0" ]; then
      warn "Local develop is ${behind} commit(s) behind origin/develop. Run: bash scripts/sync_develop.sh"
    fi
    if [ "${ahead}" != "0" ]; then
      warn "Local develop has ${ahead} unpushed commit(s). Move them to a feature branch; do not push develop directly unless CI already passed that commit."
    fi
    if [ "${behind}" = "0" ] && [ "${ahead}" = "0" ]; then
      pass "Local develop equals origin/develop"
    fi
  fi
else
  warn "No local develop branch yet. Run: bash scripts/sync_develop.sh"
fi

# 5. Current branch and worktree state
branch="$(git rev-parse --abbrev-ref HEAD)"
dirty="$(git status --porcelain)"
case "${branch}" in
  main)
    if [ -n "${dirty}" ]; then
      fail "Uncommitted changes on main. Never work on main: git switch -c feature/<area>-<task>"
    else
      warn "Currently on main. Start work with: bash scripts/sync_develop.sh && git switch -c feature/<area>-<task>"
    fi
    ;;
  develop)
    if [ -n "${dirty}" ]; then
      warn "Uncommitted changes on develop. Move them to a task branch: git switch -c feature/<area>-<task>"
    else
      pass "On clean develop; create a feature branch before editing"
    fi
    ;;
  feature/*)
    pass "On task branch ${branch}"
    if [ -n "${dirty}" ]; then
      echo "INFO  Worktree has uncommitted changes (normal during a task; commit before integration)."
    fi
    branch_upstream="$(git rev-parse --abbrev-ref "${branch}@{upstream}" 2>/dev/null || true)"
    if [ -z "${branch_upstream}" ]; then
      echo "INFO  ${branch} is not pushed yet. When ready: git push -u origin ${branch}"
    fi
    if [ "${remote_ok}" = "1" ]; then
      missing="$(git rev-list --count HEAD..origin/develop 2>/dev/null || echo 0)"
      if [ "${missing}" != "0" ]; then
        warn "${branch} is missing ${missing} commit(s) from origin/develop. Update before integration: git merge origin/develop"
      fi
    fi
    ;;
  HEAD)
    fail "Detached HEAD. Switch to develop or a feature branch."
    ;;
  *)
    warn "Branch '${branch}' does not follow feature/<area>-<task> naming."
    ;;
esac

# 6. Personal runtime profile
if [ -f .env ]; then
  if bash compatibility/validate_runtime_env.sh .env >/dev/null 2>&1; then
    pass ".env runtime profile valid ($(awk -F= '$1=="ROVER_PROFILE"{print $2}' .env))"
  else
    fail ".env exists but its identity tuple is invalid. Recopy: cp compatibility/env/<kisi>.env.example .env"
  fi
else
  warn "No .env. ROS/Gazebo/Fake Rover roles run: cp compatibility/env/<kisi>.env.example .env (mechanical/advisor may skip)"
fi
if git ls-files --error-unmatch .env >/dev/null 2>&1; then
  fail ".env is tracked by Git. It must never be committed."
fi

# 7. Optional GitHub CLI (lets an AI read CI results and open pull requests)
if command -v gh >/dev/null 2>&1; then
  if gh auth status >/dev/null 2>&1; then
    pass "GitHub CLI authenticated"
  else
    warn "GitHub CLI not logged in (optional). Run once: gh auth login"
  fi
else
  warn "GitHub CLI not installed (optional; needed for AI to read CI and open PRs)"
fi

echo
echo "Summary: ${failures} failure(s), ${warnings} warning(s)."
if [ "${failures}" -gt 0 ]; then
  echo "Fix FAIL items before starting or sharing work. See docs/04_software/TEAM_MACHINE_SETUP.md"
  exit 1
fi
exit 0
