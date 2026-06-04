# Project Restructure Plan

## 文档目的

这份文档用于统一当前仓库的重构方向，解决“主线代码、恢复代码、前端展示、静态产物、课程设计材料”混放带来的边界不清问题。

它不是课程汇报文案，而是后续开发整理的总蓝图。后续进行 Flask 后端接入、前后端联动、目录调整和课程材料更新时，都应以本文件为准。

## 一、当前仓库的核心问题

当前仓库已经具备比较丰富的内容，但整体存在以下结构性问题：

1. `src/lr_gnn/` 是当前主线核心，`src/vesicle/` 是恢复回来的扩展模块，两者并存但角色边界尚未正式写清
2. `frontend/` 已经具备课程展示站点形态，但主要依赖静态 JSON 和可视化资源，尚未形成正式的服务层
3. `scripts/` 同时承担数据构建、训练入口、展示导出、旧模块同步等多重职责，角色偏重
4. `frontend/visualization/`、`outputs/`、`data/processed/` 之间的“源数据 / 运行结果 / 展示镜像”关系尚未被统一定义
5. 仓库已经开始面向课程设计包装，但 `README.md`、`Design.md`、代码结构之间还没有完全使用同一套架构表述

因此，下一阶段工作的重点不是继续堆功能，而是先把结构整理清楚，再进行后端接入与前后端整合。

## 二、重构目标

本次重构的最终目标是把项目整理成一个适合课程设计展示的轻量全栈原型系统，形成明确的三层结构：

```text
React 前端展示层
    -> Flask 服务接口层
    -> Python 核心业务逻辑层
```

对应到仓库中，应形成以下目标状态：

1. `src/` 只放纯 Python 业务逻辑和领域对象
2. `backend/` 只放 Flask 服务层和接口编排逻辑
3. `frontend/` 只放展示层与交互层代码
4. `scripts/` 回归为离线工具区，而不是在线系统的主入口
5. `data/`、`outputs/`、`frontend/visualization/` 的职责严格区分
6. 课程设计材料的叙事与实际目录结构保持一致

## 三、重构设计原则

### 1. 分层清晰

- `src/` 不依赖 Flask
- `backend/` 负责调用 `src/`
- `frontend/` 通过 API 获取数据，不直接承担业务计算

### 2. 保留现有成果

本次重构不推翻现有主线，不重写 `src/lr_gnn/` 和 `src/vesicle/` 的业务逻辑，而是在它们之外补齐结构层与服务层。

### 3. 先稳定，再融合

先统一目录和职责，再做 API，再做前端接入。避免在未整理完成的结构上继续叠功能。

### 4. 面向课程设计表达

目录、文件命名和系统图都应当能够直接用于 PPT 和项目书说明，让老师能一眼理解：

- 核心逻辑在哪里
- 服务层在哪里
- 展示层在哪里
- 数据从哪里来，结果到哪里去

## 四、模块角色定义

### `src/`

角色：核心 Python 业务逻辑层

当前包含：

- `src/lr_gnn/`
- `src/vesicle/`

职责：

- 数据结构与领域对象
- 数据清洗与标准化
- 模型训练与预测
- 囊泡建模与结构生成

原则：

- 不直接面向网页请求
- 不负责 UI 展示
- 不负责课程站点数据包装

### `backend/`

角色：服务接口层

当前状态：

- 本次重构中建立规范骨架
- 下一阶段接入 Flask API

职责：

- 暴露 `/api/...` 接口
- 调用 `src/` 中的能力
- 统一返回 JSON
- 提供健康检查、项目概览、预测结果、可视化目录索引等服务

### `frontend/`

角色：展示与交互层

当前包含两个主要展示模块：

1. `LR-GNN Demo`
2. `Legacy Vesicle Explorer`

职责：

- 展示训练结果和预测结果
- 提供前端交互入口
- 调用 Flask API
- 显示囊泡可视化内容

原则：

- 页面负责展示，不负责核心计算
- hooks 与 services 负责请求数据
- components 尽量只负责渲染与交互组织

### `scripts/`

角色：离线工具与导出工具区

应保留的典型职责：

- 数据构建
- 模型训练
- 单对预测
- 展示数据导出
- 囊泡输出同步

原则：

- 脚本不再承担在线服务角色
- 脚本适合离线处理、数据导出和开发辅助

## 五、数据与产物边界定义

这是当前仓库最需要统一说明的一部分。

### `data/raw/`

角色：原始输入数据

内容示例：

- LR 数据源
- 参考数据

### `data/processed/`

角色：主线整理后的正式结构化数据

内容示例：

- `ligands.csv`
- `receptors.csv`
- `lr_pairs.csv`
- `gnn_v1/*.csv`

### `data/vesicle/`

角色：囊泡建模静态资源库

内容示例：

- forcefield 文件
- lipid 模板
- protein 模板

### `outputs/`

角色：程序运行结果目录

内容示例：

- `outputs/lr_gnn/`
- `outputs/vesicle/`

原则：

- 这里是运行产物，不是业务源码

### `frontend/visualization/`

角色：前端可视化展示镜像区

内容示例：

- `frontend/visualization/lr_gnn/demo.json`
- `frontend/visualization/vesicle/index.json`
- 前端实际读取的结构文件副本

原则：

- 这是面向前端的展示副本，不是唯一真源
- 它可以由脚本或后端导出生成

## 六、目标目录蓝图

本项目的目标结构如下：

```text
VEVs/
├─ README.md
├─ Design.md
├─ requirements.txt
├─ backend/
│  ├─ __init__.py
│  ├─ app.py
│  ├─ README.md
│  ├─ routes/
│  ├─ services/
│  └─ schemas/
├─ src/
│  ├─ lr_gnn/
│  └─ vesicle/
├─ scripts/
├─ frontend/
│  ├─ src/
│  └─ visualization/
├─ data/
│  ├─ raw/
│  ├─ processed/
│  └─ vesicle/
├─ outputs/
├─ tests/
├─ docs/
│  ├─ design/
│  ├─ development/
│  └─ introduction/
└─ ...
```

## 七、阶段性实施顺序

### Phase A：架构定版

目标：

1. 写清重构方案
2. 对齐 `README.md`、`Design.md`
3. 建立 `backend/` 骨架

说明：

这是当前正在执行的阶段。

### Phase B：仓库整理

目标：

1. 统一目录职责说明
2. 明确哪些文件是源、哪些是产物、哪些是展示镜像
3. 规范前端展示入口和课程叙事

### Phase C：后端落地

目标：

1. 用 Flask 建立服务层
2. 提供健康检查、summary、demo、predict、vesicle datasets 等接口

### Phase D：前后端融合

目标：

1. LR-GNN 页面接入 API
2. Vesicle 页面目录切换接入 API
3. 首页展示系统状态
4. 保留静态回退能力

说明：

Phase C 和 Phase D 的基础版本已经完成。当前后续重点转为删除无用孤岛、统一文档口径、补充验证与课程展示材料。

### Phase E：课程设计收尾

目标：

1. 更新项目说明文档
2. 生成 PPT 与项目书内容
3. 把最终目录结构、功能闭环和分层逻辑表达清楚

## 八、后续 Flask 服务层的接口规划

后续服务层应优先实现以下接口：

1. `GET /api/health`
2. `GET /api/summary`
3. `GET /api/lr-gnn/demo`
4. `POST /api/lr-gnn/predict`
5. `GET /api/vesicle/datasets`

这几类接口已经足够支撑课程设计所需的“可交互系统”叙事，不需要引入数据库、用户系统或复杂部署。

## 九、验收标准

这次重构完成后，应达到以下结果：

1. 项目结构可以用一页系统图讲明白
2. 老师能区分 Python 核心逻辑、后端接口层、前端展示层
3. 旧囊泡模块被正式归位为扩展展示模块，而不是游离代码
4. `frontend/visualization/` 与 `outputs/` 的角色不再混淆
5. 后续增加 Flask 功能时，有清楚的落点和迁移路径

## 十、当前阶段的结论

当前最重要的工作不是继续叠功能，而是先把结构清楚化、层次化、课程化。

只有先完成这一步，后续的 Flask 后端接入、前端联动、课程答辩包装才会稳定，也不会继续放大仓库目前的割裂感。
