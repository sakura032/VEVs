# Frontend Visualization Assets

## 作用

`frontend/visualization/` 目录用于存放前端展示层直接读取的可视化资源镜像。

它的定位是：

1. 前端展示副本
2. 课程演示素材区
3. 可视化静态资源访问入口

而不是：

1. Python 业务逻辑源
2. 模型训练结果唯一真源
3. 运行产物的最终归档目录

## 当前内容

### `lr_gnn/`

- `demo.json`
  前端 `LR-GNN Demo` 页面使用的展示数据包

### `vesicle/`

- `index.json`
  囊泡数据集目录索引
- 各数据集目录下的 `vesicle.gro`、`topol.top`、`meta.json`

## 与其他目录的关系

- `src/` 提供业务逻辑
- `scripts/` 或 `backend/` 可以负责导出展示资源
- `outputs/` 保存运行产物
- `frontend/visualization/` 负责供前端读取的展示镜像

## 目录原则

1. 前端应把这里视为展示输入
2. 这里的内容允许由脚本或后端再生成
3. 这里不应该承载核心业务规则
