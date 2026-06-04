# VEVs Frontend

前端主要承担三类页面：

1. `项目总览`
2. `LR-GNN Demo`
3. `Vesicle Explorer`

它的主要职责是：

1. 提供课程答辩所需的展示界面
2. 展示 Python 主线处理结果
3. 展示囊泡扩展模块的可视化效果
4. 通过 `backend/` 提供的 Flask API 获取动态数据

建议优先阅读：

- [Frontend Architecture](../docs/design/frontend_architecture.md)
- [Ligand-Receptor Frontend Plan](../docs/design/ligand_receptor_frontend_plan.md)
- [Project Restructure Plan](../docs/design/project_restructure_plan.md)

## 当前目录职责

- `src/`
  React 应用源码
- `visualization/`
  前端可视化资源镜像区
- `package.json`
  开发、lint 和 build 入口

## 当前前端角色说明

前端负责展示，不负责核心业务计算。

当前分层原则是：

```text
frontend/
    -> backend/
    -> src/
```

也就是说，前端现在通过 Flask API 获取：

1. 项目 summary
2. LR-GNN 演示数据
3. 实时预测结果
4. 囊泡数据集目录

## 推荐运行方式

优先使用仓库根目录的脚本：

```bash
./scripts/run_frontend.sh
```

如果需要和后端一起联调，直接运行：

```bash
./scripts/run_demo_stack.sh
```
