# Frontend Usage Guide

## Start Development Server

```bash
cd frontend
npm install
npm run dev
```

## Build Checks

```bash
cd frontend
npm run lint
npm run build
```

## Current State

当前前端只保留一个空壳工作区页面：

- `Workspace`
  - 用于说明当前前端边界
  - 用于承接后续配体-受体业务页

当前不会再读取：

- `frontend/visualization/vesicle/`
- `.gro` / `.top` 囊泡结构数据
- 旧的囊泡浏览器数据集索引

## Next Step

后续新增配体-受体业务页时，优先遵循：

1. 新建独立 feature
2. 新建独立 page
3. 最后再把路由挂到 `app/routes.js`

详细规划见：

- `docs/design/frontend_architecture.md`
- `docs/design/ligand_receptor_frontend_plan.md`
