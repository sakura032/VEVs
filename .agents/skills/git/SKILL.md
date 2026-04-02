---
name: git
description: 用于 VEVs 仓库中的 Git 提交、同步、显式推送、rebase 冲突处理和双远程协作。适用于 `origin` 为团队主远程、`myrepo` 为个人远程的多人开发场景；默认优先同步并推送 `origin`，只有在用户明确要求时才操作 `myrepo`。
---

# git 技能说明

## 1. 核心定位

这个技能负责当前仓库中的 Git 协作流程，重点覆盖状态检查、同步上游、显式推送和冲突恢复。

目标不是缩短命令，而是让多人协作下的 Git 操作保持显式、安全、可追踪，避免把 `origin` 和 `myrepo` 混淆。

## 2. 当前仓库约定

- `origin` 是团队主远程，也是默认同步源和默认推送目标
- `myrepo` 是个人远程，只在用户明确要求时才操作
- 本地 `main` 跟踪 `origin/main`
- 对 `main` 的更新优先通过 `origin` 完成
- 不依赖裸 `git pull` 或裸 `git push` 来猜默认行为

## 3. 适用场景

- 查看当前分支、工作区、远程 URL 和 ahead/behind 状态
- 在 `main` 上同步 `origin/main`
- 将当前分支推送到 `origin`
- 用户明确要求时，将当前分支推送到 `myrepo`
- 遇到 rebase 冲突、non-fast-forward 拒绝或分支分叉时给出标准恢复路径

## 4. 默认工作流程

1. 先用 `scripts/git_inspect_state.sh` 观察当前分支、工作区状态和远程差异
2. 需要更新本地 `main` 时，只在工作区干净且当前分支为 `main` 时运行 `scripts/git_sync_main_from_origin.sh`
3. 需要发布当前分支时，默认运行 `scripts/git_push_branch.sh origin`
4. 只有用户明确提到 `myrepo` 时，才运行 `scripts/git_push_branch.sh myrepo`
5. 如果出现 rebase 冲突、push 被拒或远程分支分叉，立即停止自动流程，转到 `references/rebase-conflict-playbook.md`

## 5. 必守规则

- 默认先说明将要操作的 remote 和 branch
- 默认不操作 `myrepo`
- 默认不使用 `git push --force`
- 只有在用户明确确认且分支属于其个人可改写分支时，才考虑 `git push --force-with-lease`
- 工作区不干净时，不开始同步或发布脚本
- 对共享分支不自动改写远程历史
- 遇到冲突不自动改文件，也不自动执行 `git rebase --continue`

## 6. references 使用规则

需要确认双远程日常流程时，读取：

- `references/dual-remote-workflow.md`

需要判断是否配置本仓库 Git 默认项时，读取：

- `references/config-guidance.md`

需要处理 rebase 冲突、non-fast-forward 拒绝或分支分叉时，读取：

- `references/rebase-conflict-playbook.md`

## 7. scripts 使用规则

- `scripts/git_inspect_state.sh`
  - 输出当前分支、工作区状态、远程 URL 和当前分支相对远程分支的 ahead/behind
- `scripts/git_sync_main_from_origin.sh`
  - 只用于在干净的 `main` 上同步 `origin/main`
  - 遇到 rebase 冲突会停止，并提示用户手动处理
- `scripts/git_push_branch.sh <origin|myrepo>`
  - 只推送当前分支到同名远程分支
  - 默认应传 `origin`
  - 仅当用户明确要求时才传 `myrepo`

## 8. 最低交付要求

- 说明这次操作针对哪个 remote 和 branch
- 说明是否检测到 dirty worktree、rebase/merge in progress 或远程分支分叉
- 如果停止自动流程，要给出下一步人工处理命令
