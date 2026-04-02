#!/usr/bin/env bash
set -euo pipefail

die() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 1
}

note() {
  printf '%s\n' "$*"
}

repo_root="$(git rev-parse --show-toplevel 2>/dev/null)" || die "Not inside a Git repository."
cd "$repo_root"

git remote get-url origin >/dev/null 2>&1 || die "Remote 'origin' is missing."

current_branch="$(git branch --show-current)"
[[ "$current_branch" == "main" ]] || die "Current branch is '${current_branch}'. Switch to 'main' first."

[[ -z "$(git status --porcelain)" ]] || die "Working tree is not clean. Commit or stash changes first."

git_dir="$(git rev-parse --git-dir)"
if [[ -d "${git_dir}/rebase-merge" || -d "${git_dir}/rebase-apply" ]]; then
  die "A rebase is already in progress."
fi

if git rev-parse --verify --quiet MERGE_HEAD >/dev/null; then
  die "A merge is already in progress."
fi

note "Fetching origin..."
git fetch origin --prune

git rev-parse --verify --quiet refs/remotes/origin/main >/dev/null || die "origin/main is not available after fetch."

note "Rebasing local main onto origin/main..."
if git rebase origin/main; then
  counts="$(git rev-list --left-right --count origin/main...main)"
  IFS=$' \t' read -r remote_only local_only <<<"$counts"
  note "Sync complete."
  note "origin/main vs main: remote-only=${remote_only} local-only=${local_only}"
else
  status=$?
  if [[ -d "${git_dir}/rebase-merge" || -d "${git_dir}/rebase-apply" ]]; then
    note "Rebase stopped because of conflicts."
    note "Resolve files manually, then run:"
    note "  git add <files>"
    note "  git rebase --continue"
    note "Abort instead with:"
    note "  git rebase --abort"
  else
    note "Sync failed before rebase completed."
    note "Inspect the repository with: git status"
  fi
  exit "$status"
fi
