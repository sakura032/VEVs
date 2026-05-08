# Ligand-Receptor Frontend Plan

## Goal

下一阶段前端的目标不是重建旧的囊泡可视化，而是围绕“配体-受体特异性结合”做一个独立业务页，并且和当前 `src/lr_gnn/` 主线对齐。

## Suggested First Page

第一版建议做成一个单页工作台：`Ligand-Receptor Workspace`。

建议拆成四个区域：

- 输入区
  - 选择 ligand
  - 选择 receptor
  - 可选选择 organ / cell type / vesicle context
- 推理结果区
  - 展示单对 binding probability
  - 展示模型版本和 checkpoint 信息
- 证据与上下文区
  - 展示该 pair 的来源、节点信息和关系锚点
- 任务记录区
  - 记录最近查询、候选组合和人工备注

## Recommended Feature Layout

```text
frontend/src/
  features/
    ligand-receptor/
      components/
      hooks/
      services/
      constants/
      utils/
```

建议职责：

- `components/`
  - 表单、结果卡片、上下文面板、历史列表
- `hooks/`
  - 页面状态管理、异步请求封装
- `services/`
  - 读取 mock 数据、调用后端接口、映射领域对象
- `constants/`
  - 默认筛选项、模型标签、视图模式
- `utils/`
  - 轻量格式化函数和纯数据转换

## Data Strategy

第一阶段建议按两层推进：

1. 原型阶段
   - 允许使用 `frontend/public/mock/ligand-receptor/` 下的静态 JSON
   - 目标是先把页面交互和状态机做稳定
2. 正式阶段
   - 由后端或脚本把 `src/lr_gnn/` 对应能力暴露为可消费接口
   - 前端不再直接读取训练原始 CSV

## UI Delivery Sequence

建议按这个顺序落地：

1. 新建 `Ligand-Receptor Workspace` 页面壳
2. 先接一组静态 mock pair 数据
3. 接单对预测结果展示
4. 接 organ / cell / vesicle 上下文过滤
5. 最后再考虑批量对比、导出和实验记录

## Things To Avoid

- 不把 LR 页面塞回 `workspace/` 占位模块内部长期演化
- 不让 `shared/` 吸收 LR 专属表单或推理逻辑
- 不直接把 `data/processed/v1/gnn_v1/*.csv` 当浏览器运行时数据源
- 不重新引入旧的囊泡数据目录和解析器
