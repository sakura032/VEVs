# Git Skill 使用说明

当前项目只保留一个本地 skill：

- `git`
  - 用于当前仓库中的 Git 提交、同步、显式推送、rebase 冲突处理和双远程协作

## 什么时候用

适用于这些场景：

- 查看当前分支、工作区和远程状态
- 将本地 `main` 同步到 `origin/main`
- 将当前分支显式推送到 `origin`
- 在你明确要求时推送到 `myrepo`
- 遇到 rebase 冲突、push 被拒绝或分支分叉时获取标准处理路径

## 仓库约定

- `origin`
  - 团队主远程
  - 默认同步源
  - 默认推送目标
- `myrepo`
  - 个人远程
  - 只有明确说明时才操作

## 对应位置

- skill 正文：
  - `.agents/skills/git/SKILL.md`
- references：
  - `.agents/skills/git/references/`
- scripts：
  - `.agents/skills/git/scripts/`

## 常见用法

可以直接说：

```text
$git 先检查当前仓库状态，再把当前分支推送到 origin
```

或：

```text
$git 帮我同步本地 main 和 origin/main
```
