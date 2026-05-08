# Frontend Architecture

## Overview

当前前端已经从旧的囊泡浏览器收敛为一个稳定空壳。

现状：

- 只有一个保留路由：`Workspace`
- 不再读取 `frontend/visualization/vesicle/` 下的历史数据集
- 不再保留 `.gro` / `.top` 解析与囊泡专属渲染链路
- 后续新的配体-受体页面应以独立 feature 方式接入

## Source Layout

```text
frontend/src/
  app/
    App.jsx
    AppShell.jsx
    providers.jsx
    routes.js
  pages/
    WorkspacePage.jsx
  features/
    workspace/
      components/
      constants/
  shared/
    components/
      common/
      layout/
    styles/
  lib/
    loaders/
```

## Boundary Rules

- `app/`
  - 应用壳、路由和全局装配
- `pages/`
  - 路由级页面装配
  - 只负责把 feature 挂到路由上
- `features/`
  - 按业务模块闭合组织组件、hooks、services、constants、utils
  - 当前只保留 `workspace/` 占位模块
- `shared/`
  - 跨 feature 复用的通用 UI 和样式
- `lib/`
  - 通用 loader 和底层工具
  - 不能带业务语义

## Current Route Policy

当前工作区页面承担三件事：

- 说明旧囊泡前端已经退场
- 展示未来 LR 模块的接入位置
- 作为后续新页面落地前的稳定入口

## Next Feature Insertion Rule

新增配体-受体业务页时按这个顺序接入：

1. 新建 `features/ligand-receptor/`
2. 把组件、hooks、services、constants、utils 都关在该 feature 内
3. 在 `pages/` 增加薄页面装配层
4. 在 `app/routes.js` 挂新路由
5. 只有真正跨模块复用的能力，才提升到 `shared/` 或 `lib/`
