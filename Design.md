# Design Guide

## 文档目的

这份文档用于指导后续 agent 生成两类课程材料：

1. 期末答辩 PPT
2. 课程设计书面报告

统一原则是：不把项目包装成“炫技型科研成果”，而是把它讲成一个结构清楚、逻辑完整、符合 Python 课程要求的工程化原型。

在生成任何课程材料之前，应先阅读：

- [README.md](/home/sakura0329/projects/VEVs/README.md)
- [docs/design/project_restructure_plan.md](/home/sakura0329/projects/VEVs/docs/design/project_restructure_plan.md)

## 一、项目对外定位

### 推荐题目

优先使用下面这个题目：

外泌体膜表面配体与靶细胞受体的特异性结合预测与可视化系统


### 一句话摘要

本项目使用 Python 完成了多源生物数据的读取、清洗、标准化整理、模型训练与预测，并整合了囊泡建模与可视化模块；当前系统已经整理为“核心逻辑层 + 后端服务层 + 前端展示层”的统一结构。


## 二、架构基线

### 总体分层

后续所有 PPT、项目书和系统图都应使用下列三层结构：

```text
前端展示层 frontend/
    -> 后端服务层 backend/
    -> Python 核心逻辑层 src/
```

### 各层职责

#### `src/`

角色：核心 Python 业务逻辑

包括：

- `src/lr_gnn/`
- `src/vesicle/`

负责：

1. 数据结构与领域对象
2. 数据清洗与标准化
3. 模型训练与预测
4. 囊泡建模与结构生成

#### `backend/`

角色：Flask 服务层

负责：

1. 暴露 API
2. 调用 `src/` 中的业务能力
3. 返回前端所需 JSON
4. 提供项目概览、预测结果、可视化目录索引等接口

#### `frontend/`

角色：展示与交互层

负责：

1. 页面展示
2. 状态切换
3. 调用后端 API
4. 呈现 LR-GNN 演示与囊泡可视化

### 当前叙事要求

所有课程材料都应把项目表述为：

1. 主线已经完成：Python 数据处理、训练、预测闭环
2. 扩展已经完成：囊泡建模与可视化整合
3. 整合已经落地：后端服务层建立，前后端完成基础融合

## 三、材料制作总原则

### 必须强调的内容

1. 程序的输入、处理、输出闭环
2. 模块化设计思路
3. 多数据结构和文件读写的使用
4. 第三方库在项目中的实际作用
5. 已有结果、输出文件和测试验证
6. 三层结构的职责划分


### 表达风格要求

1. 用“我做了什么、怎么做、为什么这样做”的口吻
2. 少用空泛形容词，多用结构、流程、结果
3. 不夸大模型精度，不包装成成熟产品
4. 强调思维、逻辑、工程组织能力
5. 结构化，步骤，原理，代码实现一目了然

## 四、项目主线与支线

### 主讲主线

主讲内容必须围绕这一条线展开：

```text
原始 CSV 数据
-> 数据清洗与统一
-> 结构化表格
-> GNN 训练输入
-> 模型训练与预测
-> 结果文件输出
```

### 扩展支线

扩展内容可以补充：

```text
囊泡参数输入
-> 囊泡结构构建
-> .gro / .top 输出
-> 可视化目录同步
```

### 服务整合线

作为系统完整性的补充线，可以简要说明：

```text
前端页面
-> Flask API
-> Python 核心逻辑 / 展示数据
```

### 主次关系要求

PPT 和项目书中必须保持：

1. 主线占约 70% 到 80%
2. 囊泡扩展占约 20% 到 25%
3. 服务整合线占约 5% 到 10%
4. 不允许让 Flask 或前端喧宾夺主

## 五、PPT 制作说明

### 目标

PPT 要服务于 6 分钟演示 + 1 分钟问答，重点是“讲清楚”，不是“讲太多”。

### 推荐页数

建议 8 到 10 页。

### 推荐目录

1. 课题背景与项目目标
2. 需求分析与总体思路
3. 系统结构与模块划分
4. 数据处理主流程
5. 模型训练与预测流程
6. 运行结果与输出文件
7. 扩展模块：囊泡建模与可视化
8. 服务层与前后端整合思路
9. 课程要求对应与项目总结

### 各页应讲什么

#### 第 1 页：标题页

必须包含：

1. 项目题目
2. 课程名称
3. 姓名、学号、班级
4. 一句简短项目说明

#### 第 2 页：项目目标

要回答三个问题：

1. 我做的项目是什么
2. 它解决什么问题
3. 为什么适合做 Python 课程设计

#### 第 3 页：系统结构

应画出三层关系图，至少包含：

1. `data/raw`
2. `src/lr_gnn/`
3. `src/vesicle/`
4. `backend/`
5. `frontend/`
6. `outputs/`
7. `frontend/visualization/`

这一页是全场最重要的逻辑页之一。

#### 第 4 页：数据处理流程

要展示：

1. 输入数据有哪些来源
2. 清洗和统一做了什么
3. 生成了哪些标准表

推荐使用流程图，不要贴代码。

#### 第 5 页：训练与预测

要讲清楚：

1. 节点和边怎么构成
2. 模型训练输出什么
3. 预测脚本输入输出什么

建议展示：

1. `ligand_nodes.csv`
2. `receptor_nodes.csv`
3. `lr_edges.csv`
4. `history.json` 或 `summary.json`

#### 第 6 页：结果展示

重点展示：

1. 处理后的 CSV / JSON
2. 模型 checkpoint
3. 单对预测输出

优先展示：

1. 训练曲线图
2. 输出目录截图
3. 单条预测结果截图

#### 第 7 页：囊泡扩展模块

只用 1 页。

可以展示：

1. 囊泡建模的作用
2. `.gro/.top` 文件输出
3. 可视化截图

要求：

1. 不展开讲太深
2. 不讲前端实现细节
3. 不抢主线风头

#### 第 8 页：服务层与前后端整合

这一页只需简洁说明：

1. 为什么需要 Flask
2. 前端如何调用 Python 能力
3. 整合后系统更完整的原因

不需要讲太多接口细节。

#### 第 9 页：课程要求对应与总结

建议做成表格：

1. 输入-处理-输出闭环
2. 多数据结构
3. 文件读写
4. 第三方库
5. 模块化设计
6. 测试验证
7. 三层结构整合

### 演示节奏建议

推荐时间分配：

1. 背景与目标：40 秒
2. 系统结构：50 秒
3. 数据处理：70 秒
4. 训练预测：90 秒
5. 结果输出：60 秒
6. 囊泡扩展：35 秒
7. 服务层整合：25 秒
8. 总结：30 秒

## 六、项目书制作说明

### 目标

项目书要体现“设计过程、实现思路、运行结果、课程要求对应”，而不是代码堆积。

### 推荐结构

1. 摘要
2. 项目背景与设计目的
3. 需求分析
4. 总体设计
5. 关键模块设计
6. 运行过程与结果分析
7. 系统整合与目录设计
8. 课程要求对应说明
9. 存在问题与改进方向
10. 总结

### 各章写作要求

#### 1. 摘要

控制在 200 到 300 字，说明：

1. 做了什么
2. 用了什么技术
3. 取得了什么结果

#### 2. 项目背景与设计目的

从课程设计角度写，不要写成论文引言。重点写：

1. 为什么选择这个项目
2. 希望锻炼哪些 Python 能力
3. 项目要实现哪些基础功能

#### 3. 需求分析

应分成：

1. 功能需求
2. 数据需求
3. 输出需求
4. 扩展需求

#### 4. 总体设计

要放：

1. 系统结构图
2. 主流程图
3. 目录结构说明
4. 三层分工说明

#### 5. 关键模块设计

建议分成五节：

1. 领域对象设计
2. 数据处理模块设计
3. 模型训练与预测模块设计
4. 囊泡建模扩展模块设计
5. 后端服务层设计

#### 6. 运行过程与结果分析

至少写清：

1. 输入数据来源
2. 程序执行步骤
3. 生成了哪些输出文件
4. 预测或建模结果展示
5. 测试验证情况

#### 7. 系统整合与目录设计

这一章要明确写出：

1. 为什么要区分 `src/`、`backend/`、`frontend/`
2. 为什么 `outputs/` 和 `frontend/visualization/` 不能混为一谈
3. 为什么 `scripts/` 只能作为离线工具区

#### 8. 课程要求对应说明

这一章必须显式回答老师的考核点。建议直接列表或表格说明：

1. 用到了哪些数据结构
2. 文件读写体现在哪里
3. 第三方库如何使用
4. 注释、模块化、测试体现在哪里
5. 系统整合体现在哪里

#### 9. 存在问题与改进方向

必须客观写出：

1. 模型仍是第一版原型
2. 结果解释性可以加强
3. 囊泡模块与主线目前仍是扩展关系
4. 后端服务层已经完成基础接入，后续仍可继续扩展

## 七、后续 agent 取材范围

### 架构与整理依据

- [docs/design/project_restructure_plan.md](/home/sakura0329/projects/VEVs/docs/design/project_restructure_plan.md)
- [README.md](/home/sakura0329/projects/VEVs/README.md)

### 主线代码

- [src/lr_gnn/data.py](/home/sakura0329/projects/VEVs/src/lr_gnn/data.py)
- [src/lr_gnn/gnn.py](/home/sakura0329/projects/VEVs/src/lr_gnn/gnn.py)
- [src/lr_gnn/domain.py](/home/sakura0329/projects/VEVs/src/lr_gnn/domain.py)
- [scripts/lr_gnn_build_data.py](/home/sakura0329/projects/VEVs/scripts/lr_gnn_build_data.py)
- [scripts/lr_gnn_train.py](/home/sakura0329/projects/VEVs/scripts/lr_gnn_train.py)
- [scripts/lr_gnn_predict.py](/home/sakura0329/projects/VEVs/scripts/lr_gnn_predict.py)
- [scripts/lr_gnn_export_demo.py](/home/sakura0329/projects/VEVs/scripts/lr_gnn_export_demo.py)

### 扩展模块

- [src/vesicle/models/vesicle_builder.py](/home/sakura0329/projects/VEVs/src/vesicle/models/vesicle_builder.py)
- [scripts/vesicle_build.py](/home/sakura0329/projects/VEVs/scripts/vesicle_build.py)
- [scripts/vesicle_sync_frontend.py](/home/sakura0329/projects/VEVs/scripts/vesicle_sync_frontend.py)

### 前端展示层

- [frontend/src/app/routes.js](/home/sakura0329/projects/VEVs/frontend/src/app/routes.js)
- [frontend/src/features/lr-gnn-demo/components/LrGnnDemoWorkspace.jsx](/home/sakura0329/projects/VEVs/frontend/src/features/lr-gnn-demo/components/LrGnnDemoWorkspace.jsx)
- [frontend/src/features/vesicle-explorer/components/VesicleExplorerWorkspace.jsx](/home/sakura0329/projects/VEVs/frontend/src/features/vesicle-explorer/components/VesicleExplorerWorkspace.jsx)

### 后续服务层

- [backend/app.py](/home/sakura0329/projects/VEVs/backend/app.py)
- [backend/README.md](/home/sakura0329/projects/VEVs/backend/README.md)

### 测试与输出

- [tests/lr_gnn/test_data.py](/home/sakura0329/projects/VEVs/tests/lr_gnn/test_data.py)
- [tests/lr_gnn/test_train.py](/home/sakura0329/projects/VEVs/tests/lr_gnn/test_train.py)
- [tests/vesicle/test_builder.py](/home/sakura0329/projects/VEVs/tests/vesicle/test_builder.py)
- `data/processed/v1/*.csv`
- `outputs/lr_gnn/`
- `outputs/vesicle/`
- `frontend/visualization/`

## 八、后续 agent 的写作约束

生成 PPT 或项目书时必须遵守：

1. 以中文输出
2. 面向课程老师，不面向科研同行
3. 先讲结构，再讲细节
4. 不直接大段粘贴源码
5. 每一部分都尽量对应课程要求



## 十、最终目标

这份课程设计材料最终要达到的效果不是“看起来特别高深”，而是让老师能清楚看到：

1. 你真的完成了一个有内容的 Python 项目
2. 你能把问题拆解成模块和层次
3. 你能组织数据、代码、输出和展示
4. 你能对自己的设计做出清楚解释
5. 你有结构化表达和总结反思能力

只要后续所有材料都围绕这五点展开，PPT 和项目书就会更稳，也更贴合课程考核目标。
