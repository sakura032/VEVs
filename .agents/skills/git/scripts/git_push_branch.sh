#!/usr/bin/env bash
set -euo pipefail

die() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 1
}

note() {
  printf '%s\n' "$*"
}

usage() {
  cat <<'EOF'
Usage:
  bash .agents/skills/git/scripts/git_push_branch.sh <origin|myrepo> [branch]

Rules:
  - Only the current branch may be pushed
  - The remote branch name must match the local branch name
  - The working tree must be clean
EOF
}

[[ $# -ge 1 && $# -le 2 ]] || {
  usage
  exit 1
}

target_remote="$1"
case "$target_remote" in
  origin|myrepo) ;;
  *)
    die "Remote must be either 'origin' or 'myrepo'."
    ;;
esac

repo_root="$(git rev-parse --show-toplevel 2>/dev/null)" || die "Not inside a Git repository."
cd "$repo_root"

git remote get-url "$target_remote" >/dev/null 2>&1 || die "Remote '${target_remote}' is missing."

git_dir="$(git rev-parse --git-dir)"
if [[ -d "${git_dir}/rebase-merge" || -d "${git_dir}/rebase-apply" ]]; then
  die "A rebase is in progress. Finish it before pushing."
fi

if git rev-parse --verify --quiet MERGE_HEAD >/dev/null; then
  die "A merge is in progress. Finish it before pushing."
fi

[[ -z "$(git status --porcelain)" ]] || die "Working tree is not clean. Commit or stash changes first."

current_branch="$(git branch --show-current)"
[[ -n "$current_branch" ]] || die "Detached HEAD is not supported."

target_branch="${2:-$current_branch}"
[[ "$target_branch" == "$current_branch" ]] || die "Switch to '${target_branch}' first. This script only pushes the current branch to the same remote branch name."

note "Fetching ${target_remote}..."
git fetch "$target_remote" --prune

remote_ref="refs/remotes/${target_remote}/${target_branch}"
if git rev-parse --verify --quiet "$remote_ref" >/dev/null; then
  counts="$(git rev-list --left-right --count "${target_remote}/${target_branch}...${target_branch}")"
  IFS=$' \t' read -r remote_only local_only <<<"$counts"

  if (( remote_only > 0 )); then
    note "${target_remote}/${target_branch} contains commits that are not in local ${target_branch}."
    if (( local_only > 0 )); then
      note "The branch is diverged. Stop and integrate manually before pushing."
    else
      note "Local ${target_branch} is behind ${target_remote}/${target_branch}. Pull or rebase first."
    fi
    note "Suggested inspection:"
    note "  git log --oneline --left-right ${target_remote}/${target_branch}...${target_branch}"
    exit 1
  fi
fi

note "Pushing ${target_branch} to ${target_remote}/${target_branch}..."
if git push "$target_remote" "${target_branch}:${target_branch}"; then
  note "Push complete."
else
  status=$?
  note "Push failed."
  note "Inspect the repository with: git status"
  exit "$status"
fi
