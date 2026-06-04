# Frontend Architecture

## Overview

当前前端已经整理为统一工作台，包含三个业务入口：

- `项目总览`
- `LR-GNN 主线分析`
- `全囊泡结构浏览`

实现上采用 `app -> features -> shared -> lib` 的分层方式，避免再引入无意义的页面转发壳，同时保留按业务模块闭合的组织方式。

## Source Layout

```text
frontend/src/
  app/
    AppShell.jsx
    routes.js
  features/
    lr-gnn-demo/
      components/
      hooks/
      services/
    vesicle-explorer/
      components/
      constants/
      hooks/
      services/
      utils/
    workspace/
      components/
      hooks/
      services/
  shared/
    components/
      common/
      layout/
    styles/
  lib/
    api/
    loaders/
```

## Boundary Rules

- `app/`
  - 只负责应用壳和路由挂载
- `features/`
  - 每个业务模块自带组件、hooks、services、utils
  - 优先直接挂 feature 主组件，不额外增加空页面转发层
- `shared/`
  - 仅保留跨模块复用的 UI 和样式
- `lib/`
  - 保留通用 API 封装和底层加载工具
  - 不承载页面级业务逻辑

## Route Policy

新增业务入口时遵循以下顺序：

1. 在对应 `features/` 下闭合组织模块代码
2. 仅在确有必要时补充共享组件或底层工具
3. 直接在 `app/routes.js` 挂路由
4. 避免增加只做转发的页面文件
