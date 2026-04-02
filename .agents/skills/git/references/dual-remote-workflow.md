# 双远程工作流说明

## 1. 远程角色约定

- `origin`
  - 团队主远程
  - 默认同步源
  - 默认推送目标
- `myrepo`
  - 个人远程
  - 只在用户明确要求时推送

这个约定的核心目标是：把“团队协作入口”和“个人远程副本”拆开，避免在多人项目里把两类动作混在一起。

## 2. 默认检查动作

在做 pull、rebase、push 之前，先查看当前状态：

```bash
bash .agents/skills/git/scripts/git_inspect_state.sh
```

这个脚本不会改动提交历史，也不会访问网络，只负责把当前分支、工作区和本地已知的远程状态说明白。

## 3. 更新本地 main

当目标是把本地 `main` 和团队主线对齐时，使用：

```bash
bash .agents/skills/git/scripts/git_sync_main_from_origin.sh
```

这个流程只操作 `origin`，不会触碰 `myrepo`。

脚本内部遵循的思路是：

1. 要求当前分支就是 `main`
2. 要求工作区干净
3. 先 `git fetch origin --prune`
4. 再显式执行 `git rebase origin/main`

这样做的好处是：

- 团队主线来源保持单一
- 不会在 `main` 上无意生成 merge commit
- 不依赖 `pull.rebase` 或 `pull.ff` 的本地默认值
- 如果存在冲突，会在 rebase 处明确停下

## 4. 推送到 origin

默认推送目标是 `origin`，并且只推当前分支到同名远程分支：

```bash
bash .agents/skills/git/scripts/git_push_branch.sh origin
```

脚本会先做这些检查：

1. 当前必须处于分支上，不能是 detached HEAD
2. 工作区必须干净
3. 不能处于 rebase 或 merge 过程中
4. 先 `git fetch origin --prune`
5. 如果发现 `origin/<branch>` 比本地更新，或已经分叉，先停止，不自动改写历史

这套约束是为了避免在共享分支上误做危险操作。

## 5. 推送到 myrepo

只有在用户明确要求时，才允许推到 `myrepo`：

```bash
bash .agents/skills/git/scripts/git_push_branch.sh myrepo
```

这个动作仍然只推当前分支到同名远程分支，但语义上是“显式发布到个人远程”，不是默认行为。

## 6. 对 feature 分支的默认态度

多人项目里，feature 分支并不总是个人独占分支，因此默认策略要保守：

- 默认允许直接推送当前分支到 `origin/<same-branch>`
- 如果远程分支领先或已经分叉，先停止并检查
- 不自动对共享 feature 分支执行 rebase
- 不自动对共享 feature 分支执行 force push

如果用户明确说明这是个人可改写分支，才可以进一步讨论 `rebase` 或 `--force-with-lease`

## 7. main 与共享分支的区别

- `main`
  - 默认只从 `origin/main` 同步
  - 默认不向 `myrepo/main` 自动发布
- 共享分支
  - 默认只做显式 fetch、显式 push
  - 如果远程已变化，先停下分析而不是自动重写

## 8. 设计依据

这套流程主要参考：

- Git 官方文档中关于 `git fetch`、`git pull`、`git push` 和 `git config` 的说明
- GitHub 官方文档中关于 fork remote 配置、同步 fork 和 rebase 冲突恢复的说明

目标不是覆盖 Git 的全部玩法，而是为当前仓库给出一套低歧义、适合多人协作的默认实践。
