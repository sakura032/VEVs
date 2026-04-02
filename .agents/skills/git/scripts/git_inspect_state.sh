#!/usr/bin/env bash
set -euo pipefail

die() {
  printf 'ERROR: %s\n' "$*" >&2
  exit 1
}

note() {
  printf '%s\n' "$*"
}

show_relation() {
  local remote_name="$1"
  local branch_name="$2"
  local remote_ref="refs/remotes/${remote_name}/${branch_name}"
  local counts
  local remote_only
  local local_only

  if ! git rev-parse --verify --quiet "$remote_ref" >/dev/null; then
    note "${remote_name}/${branch_name}: not known locally"
    return
  fi

  counts="$(git rev-list --left-right --count "${remote_name}/${branch_name}...${branch_name}")"
  IFS=$' \t' read -r remote_only local_only <<<"$counts"
  note "${remote_name}/${branch_name}: remote-only=${remote_only} local-only=${local_only}"
}

repo_root="$(git rev-parse --show-toplevel 2>/dev/null)" || die "Not inside a Git repository."
cd "$repo_root"

current_branch="$(git branch --show-current)"
[[ -n "$current_branch" ]] || die "Detached HEAD is not supported by this inspection script."

worktree_state="clean"
if [[ -n "$(git status --porcelain)" ]]; then
  worktree_state="dirty"
fi

git_dir="$(git rev-parse --git-dir)"
rebase_state="no"
merge_state="no"

if [[ -d "${git_dir}/rebase-merge" || -d "${git_dir}/rebase-apply" ]]; then
  rebase_state="yes"
fi

if git rev-parse --verify --quiet MERGE_HEAD >/dev/null; then
  merge_state="yes"
fi

note "Repository: ${repo_root}"
note "Current branch: ${current_branch}"
note "Working tree: ${worktree_state}"
note "Rebase in progress: ${rebase_state}"
note "Merge in progress: ${merge_state}"
note ""

for remote_name in origin myrepo; do
  if git remote get-url "$remote_name" >/dev/null 2>&1; then
    note "Remote ${remote_name}: $(git remote get-url "$remote_name")"
  else
    note "Remote ${remote_name}: missing"
  fi
done

note ""
show_relation "origin" "$current_branch"
show_relation "myrepo" "$current_branch"

if [[ "$current_branch" != "main" ]]; then
  note ""
  show_relation "origin" "main"
  show_relation "myrepo" "main"
fi

note ""
note "git status --short --branch"
git status --short --branch
