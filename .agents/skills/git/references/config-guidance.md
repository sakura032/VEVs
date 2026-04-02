# Git 配置建议

## 1. 当前仓库的判断原则

这个仓库已经明确区分了两个远程：

- `origin` 负责团队协作
- `myrepo` 负责个人远程

因此配置的目标不是尽量省字，而是让默认行为尽量不出错。

## 2. 推荐配置

推荐在仓库级别设置以下两项：

```bash
git config pull.ff only
git config push.default nothing
```

推荐理由：

- `pull.ff only`
  - 裸 `git pull` 只允许快进
  - 一旦需要 merge 或 rebase，Git 会停下来
  - 可以减少多人项目里无意生成 merge commit 的概率
- `push.default nothing`
  - 裸 `git push` 不再替你猜 remote 和 branch
  - 在双远程仓库里，这能显著降低把 `origin` 和 `myrepo` 搞混的风险

## 3. 暂不建议默认配置的项目

### `pull.rebase`

不建议先配成仓库默认值。

原因不是它不好，而是这个仓库存在：

- `main` 与共享分支并存
- 多人协作
- 需要在冲突时停下，由人工判断如何处理

因此更稳的做法是：

- 需要在 `main` 上同步上游时，显式执行 `git fetch origin --prune` 后再 `git rebase origin/main`
- 对共享分支，不把 rebase 设成无条件默认

### `remote.pushDefault`

不建议先配。

原因是你已经明确要求：

- 默认优先 `origin`
- 只有明确说明时才操作 `myrepo`

如果再用 `remote.pushDefault` 去隐藏这个选择，反而会降低可读性和可控性。

## 4. 如果不配置，会发生什么

- 不配置 `pull.ff`
  - 裸 `git pull` 在可快进时会直接快进
  - 一旦分支分叉，Git 会要求你明确说明采用 merge 还是 rebase
- 不配置 `push.default`
  - Git 2.x 默认使用 `simple`
  - 在当前分支与上游分支同名且关系明确时，裸 `git push` 仍可能直接推向 `origin`
- 不配置 `pull.rebase`
  - 需要 rebase 时，建议显式写 `--rebase` 或用 `git rebase <target>`
- 不配置 `remote.pushDefault`
  - 推送目标继续由显式命令或分支默认上游决定

## 5. 适合当前仓库的结论

对这个仓库，最稳妥的起步方案是：

```bash
git config pull.ff only
git config push.default nothing
```

然后把以下行为保持为显式命令，而不是隐式默认：

- `git fetch origin --prune`
- `git rebase origin/main`
- `git push origin <branch>:<branch>`
- `git push myrepo <branch>:<branch>`

这样既保留了 Git 的灵活性，也把双远程多人协作里最容易出错的部分收紧了。
