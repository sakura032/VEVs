# Rebase 与推送冲突处理手册

## 1. 什么时候必须停下

出现以下任一情况时，默认停止自动流程：

- `git rebase origin/main` 或其他 rebase 进入冲突状态
- `git push` 因 non-fast-forward 被拒绝
- 本地分支和远程分支同时各自新增了提交
- 当前分支是共享分支，但用户没有明确要求改写历史

这里的原则是：工具负责把状态说清楚，不替用户做历史改写决策。

## 2. rebase 冲突的标准处理

当 `git rebase <target>` 冲突时：

1. 查看状态

```bash
git status
```

2. 手动编辑冲突文件，保留你真正想要的最终内容，并删除冲突标记

3. 将已解决文件加入暂存区

```bash
git add <file>
```

4. 继续 rebase

```bash
git rebase --continue
```

如果还有下一轮冲突，就重复以上步骤。

## 3. 放弃本次 rebase

如果你发现当前冲突不适合立即处理，可以回退到 rebase 开始前：

```bash
git rebase --abort
```

这一步适合以下场景：

- 你需要重新理解双方改动
- 你需要先和队友确认冲突解决方式
- 你判断当前分支不该用 rebase 解决

## 4. `git rebase --skip` 什么时候才用

只有在你明确知道“当前这一个本地提交应该被丢弃”时才使用：

```bash
git rebase --skip
```

这不是常规修复手段，也不应当作为图快的默认选项。

## 5. push 被拒绝时怎么判断

先拉取远程状态并看差异：

```bash
git fetch <remote> --prune
git log --oneline --left-right <remote>/<branch>...<branch>
```

然后分情况处理：

- 远程领先，本地没有额外提交
  - 本地只是落后，先同步远程，再决定是否继续开发或重新推送
- 本地领先，远程没有额外提交
  - 一般可以正常 push
- 双方都领先
  - 分支已经分叉，必须先决定采用 rebase、merge 还是放弃本地历史改写

## 6. 共享分支与个人分支的不同选择

### 共享分支

默认策略：

- 不自动 rebase
- 不自动 force push
- 优先看清楚差异，再和协作者确认

可选动作通常是：

- `git merge <remote>/<branch>`
- 停下沟通后再决定

### 个人可改写分支

如果用户明确说明该分支由其个人维护，可以考虑：

```bash
git rebase <remote>/<branch>
```

rebase 完成后，如果远程已经有旧历史，才可能需要：

```bash
git push --force-with-lease <remote> <branch>:<branch>
```

即便如此，也不应对 `main` 使用这一套。

## 7. 对当前仓库的特别提醒

- `main` 的主同步源是 `origin/main`
- `myrepo` 不是默认推送目标
- 处理冲突时，先确认你是在和 `origin` 还是 `myrepo` 比较，避免看错远程

## 8. 一句话原则

冲突和分叉不是“马上把命令跑完”的问题，而是“先看清当前历史关系，再决定是否改写历史”的问题。
