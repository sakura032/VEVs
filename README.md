# VEVs

肿瘤相关外泌体研究在真实湿实验中往往面临周期长、成本高、变量多、迭代慢等问题。  
VEVs 的目标是围绕“一个由肿瘤细胞分泌的外泌体究竟是什么结构、携带什么物质、最终会到达哪个器官的哪个靶细胞并发生特异性结合”这一问题，构建一个可计算、可分析、可展示的虚拟研究框架。

项目采用“虚拟细胞 / 虚拟囊泡”思路，将**囊泡结构建模**与**配体-受体特异性结合预测**放入同一套工程中：  
一方面构建外泌体膜及膜蛋白主导的虚拟囊泡结构，另一方面基于多源配体-受体数据与图神经网络方法，研究囊泡膜上配体与靶细胞膜上受体之间的特异性结合关系，为药物递送、癌症治疗与肿瘤微环境研究提供计算辅助。

当前版本已经形成一条较完整的研究与展示闭环，而且这条闭环不是抽象概念，而是由两条具体计算主线在同一工程中汇合而成：

### 1. 囊泡结构建模闭环

```text
蛋白/脂质/力场资源
    -> 囊泡几何建模与装配
    -> 结构文件输出（.gro / .top）
    -> 前端展示镜像同步
    -> API 暴露数据集目录
    -> 3D 可视化浏览与结构检查
```

### 2. 配体-受体特异性结合预测闭环

```text
多源 LR 原始数据
    -> 数据清洗与标准化整理
    -> 图节点/边表构建
    -> 异构图模型训练与推理
    -> checkpoint / history / summary 输出
    -> demo 数据封装与预测接口暴露
    -> 前端交互式展示与实时预测
```

### 3. 两条主线汇合成一个系统

“囊泡建模”和“配体-受体预测”并非两个孤立 demo 并排摆放，而是通过统一的目录分层和服务层把它们接成一个整体：

```text
多源生物数据 / 囊泡结构资源
    -> Python 核心处理（数据清洗、图构建、模型训练、囊泡装配）
    -> 结构化结果输出（CSV / JSON / checkpoint / .gro / .top）
    -> Flask 服务封装（summary / demo / predict / datasets）
    -> React 页面调用 API 与结构镜像
    -> 项目总览、实时预测、囊泡可视化统一展示
```

## 项目简介

VEVs 是一个面向外泌体靶向研究的计算原型系统，包含两条紧密关联的技术主线：

- **LR-GNN 主线**：整理多源配体-受体数据，构建异构图训练输入，训练并调用配体-受体结合预测模型
- **Vesicle 主线**：构建虚拟囊泡结构并提供可视化浏览能力

为了避免模型代码、可视化代码和展示代码相互割裂，项目又增加了一层 Flask 后端，将训练摘要、预测结果、囊泡目录统一封装为 API，前端据此形成一个可联动的展示系统。

## 项目结构

```text
VEVs/
├─ README.md                              # 项目总说明，介绍背景、架构、运行与接口
├─ Design.md                              # 项目展示与文档撰写的设计指导
├─ requirements.txt                       # Python 侧基础依赖声明
├─ .gitignore                             # Git 忽略规则
│
├─ backend/                               # Flask 后端服务层
│  ├─ app.py                              # Flask 应用工厂与启动入口
│  ├─ README.md                           # 后端模块说明
│  ├─ __init__.py                         # 后端包初始化
│  ├─ routes/                             # API 路由注册层
│  │  ├─ __init__.py                      # 汇总注册所有接口
│  │  ├─ health.py                        # 健康检查接口
│  │  ├─ summary.py                       # 项目摘要接口
│  │  ├─ lr_gnn.py                        # LR-GNN demo 与预测接口
│  │  └─ vesicle.py                       # 囊泡数据集目录接口
│  ├─ schemas/                            # 请求与响应结构规范
│  │  ├─ lr_gnn.py                        # LR-GNN 请求体规范化
│  │  └─ responses.py                     # 统一响应格式包装
│  └─ services/                           # 后端服务编排层，连接 src 与 API
│     ├─ __init__.py                      # services 导出入口
│     ├─ summary_service.py               # 汇总训练结果、数据规模、囊泡目录
│     ├─ lr_gnn_service.py                # LR-GNN demo 数据与实时预测服务
│     └─ vesicle_service.py               # 囊泡目录读取与标准化
│
├─ src/                                   # Python 核心业务逻辑层
│  ├─ __init__.py                         # 核心逻辑包初始化
│  ├─ lr_gnn/                             # 配体-受体 GNN 主线
│  │  ├─ __init__.py                      # LR-GNN 包导出入口
│  │  ├─ domain.py                        # 配体、受体等领域对象定义
│  │  ├─ data.py                          # 多源数据整理、清洗、构图输入生成
│  │  ├─ gnn.py                           # 异构图模型、训练与推理逻辑
│  │  └─ demo.py                          # 前端/后端共用的 demo 数据构建逻辑
│  └─ vesicle/                            # 虚拟囊泡建模主线
│     ├─ __init__.py                      # vesicle 包初始化
│     ├─ models/                          # 囊泡结构对象与组装逻辑
│     │  ├─ __init__.py                   # models 包初始化
│     │  ├─ lipid.py                      # 脂质模板与脂膜相关逻辑
│     │  ├─ protein.py                    # 膜蛋白对象与装配辅助
│     │  └─ vesicle_builder.py            # 囊泡构建总流程
│     └─ utils/                           # 囊泡辅助工具
│        ├─ __init__.py                   # utils 包初始化
│        └─ placement.py                  # 空间放置、几何分布等工具函数
│
├─ scripts/                               # 离线脚本与运行入口
│  ├─ README.md                           # 脚本职责说明
│  ├─ run_backend.sh                      # 启动 Flask 后端
│  ├─ run_frontend.sh                     # 启动 React 前端
│  ├─ run_demo_stack.sh                   # 一次启动前后端并执行自检
│  ├─ dev_smoke_test.sh                   # 前后端联调快速检查
│  ├─ lr_gnn_build_data.py                # 构建 LR-GNN 训练输入数据
│  ├─ lr_gnn_train.py                     # 训练 LR-GNN 模型
│  ├─ lr_gnn_predict.py                   # 单对配体-受体预测
│  ├─ lr_gnn_export_demo.py               # 导出 LR-GNN 展示页 demo 数据
│  ├─ vesicle_build.py                    # 生成囊泡结构文件
│  ├─ vesicle_sync_frontend.py            # 同步囊泡结果到前端展示镜像
│  ├─ cleanup_pytest_temp.sh              # 清理测试临时文件
│  └─ __init__.py                         # scripts 包初始化
│
├─ frontend/                              # React 前端展示层
│  ├─ README.md                           # 前端结构与运行方式说明
│  ├─ package.json                        # 前端依赖与脚本入口
│  ├─ package-lock.json                   # 前端依赖锁定文件
│  ├─ vite.config.js                      # Vite 配置、/api 代理、可视化资源服务
│  ├─ index.html                          # 前端 HTML 入口
│  ├─ eslint.config.js                    # 前端静态检查配置
│  ├─ src/                                # React 应用源码
│  │  ├─ main.jsx                         # React 挂载入口
│  │  ├─ app/                             # 应用外壳、路由与全局结构
│  │  ├─ pages/                           # 页面级组件
│  │  ├─ features/                        # 按业务划分的功能模块
│  │  ├─ lib/                             # 请求与数据加载工具
│  │  └─ shared/                          # 通用组件与样式
│  ├─ public/                             # 通用静态资源目录
│  └─ visualization/                      # 前端展示镜像区
│     ├─ README.md                        # 镜像目录说明
│     ├─ lr_gnn/                          # LR-GNN 展示 JSON 资源
│     └─ vesicle/                         # 囊泡结构展示索引与结构文件镜像
│
├─ data/                                  # 输入数据与结构资源
│  ├─ raw/                                # 原始输入数据
│  │  └─ lr_sources/                      # 配体-受体原始来源数据
│  ├─ processed/                          # 标准化处理结果
│  │  └─ v1/                              # 当前正式版本处理产物
│  └─ vesicle/                            # 囊泡建模所需结构资源
│     ├─ forcefields/                     # 力场与拓扑模板
│     ├─ lipids/                          # 脂质结构模板
│     └─ proteins/                        # 膜蛋白 PDB/GRO 模板
│
├─ outputs/                               # 运行输出目录
│  ├─ README.md                           # 输出目录职责说明
│  ├─ lr_gnn/                             # 模型训练输出、checkpoint 与摘要
│  └─ vesicle/                            # 囊泡结构构建输出
│
├─ tests/                                 # 测试代码
│  ├─ conftest.py                         # pytest 公共测试配置
│  ├─ lr_gnn/                             # LR-GNN 相关测试
│  │  ├─ conftest.py                      # LR-GNN 测试夹具
│  │  ├─ test_data.py                     # 数据处理测试
│  │  ├─ test_dataset.py                  # 数据集构建测试
│  │  ├─ test_model.py                    # 模型相关测试
│  │  └─ test_train.py                    # 训练流程测试
│  └─ vesicle/                            # 囊泡建模相关测试
│     ├─ test_builder.py                  # 囊泡构建流程测试
│     ├─ test_factory.py                  # 结构对象工厂测试
│     ├─ test_placement.py                # 空间放置与几何测试
│     └─ test_protein.py                  # 蛋白对象相关测试
│
├─ docs/                                  # 文档目录
│  ├─ design/                             # 架构设计与展示设计文档
│  ├─ development/                        # 开发说明文档
│  ├─ introduction/                       # 背景介绍与训练说明
│  ├─ testing/                            # 测试相关文档
│  └─ user_guide/                         # 使用说明文档
│
├─ config/                                # 配置文件目录
│  └─ optimization_config.yaml            # 优化相关配置
│
├─ logs/                                  # 本地运行日志目录
│  ├─ dev/                                # 开发联调日志
│  ├─ debug_logs/                         # 调试日志
│  ├─ error_logs/                         # 错误日志
│  └─ system_logs/                        # 系统日志
│
├─ sr/                                    # 归档资料目录，保留参考素材与历史输出
│  ├─ README.md                           # 归档目录说明
│  └─ ...                                 # 非当前主线入口
│
└─ .agents/                               # 本地代理协作与技能配置目录
```

## 功能特性

- 支持从多源配体-受体数据中提取、清洗并统一结构化信息
- 支持构建 LR-GNN 所需的节点表、边表与统计摘要
- 支持训练异构图神经网络并输出 checkpoint、history、summary
- 支持单对配体-受体结合概率预测
- 支持生成面向前端展示的 LR-GNN demo 数据
- 支持运行囊泡结构建模流程，输出 `.gro` 与 `.top`
- 支持囊泡结构同步到前端展示镜像区
- 支持通过 Flask API 暴露项目摘要、模型 demo、实时预测与囊泡目录
- 支持通过 React 前端统一展示项目总览、LR-GNN 主线和囊泡可视化扩展

## 技术栈

### 后端与核心计算

- **Python**：核心开发语言
- **Flask**：轻量服务接口层
- **NumPy / Pandas / SciPy**：数据处理与数值计算
- **PyTorch / DGL**：图神经网络训练与推理

### 前端展示

- **React 19**：前端界面开发
- **Vite**：前端构建与开发服务器
- **Three.js / @react-three/fiber / @react-three/drei**：囊泡 3D 可视化

### 工程与测试

- **Pytest**：Python 测试
- **ESLint**：前端代码检查
- **Bash Scripts**：本地开发启动、联调与自检

## 安装方法

### 1. 克隆仓库

```bash
git clone <your-repo-url>
cd VEVs
```

### 2. 准备 Python 环境

当前推荐使用：

- `LR-GNN / Flask 后端`：`/home/sakura0329/miniconda3/envs/dgl_c`
- `囊泡建模`：`/home/sakura0329/miniconda3/envs/vesicle_sim`

安装基础依赖：

```bash
/home/sakura0329/miniconda3/envs/dgl_c/bin/pip install -r requirements.txt
```

说明：

- 当前后端依赖 `Flask`
- LR-GNN 预测依赖 `torch`、`dgl`
- 囊泡建模依赖 `numpy`、`scipy`

### 3. 安装前端依赖

```bash
cd frontend
npm install
cd ..
```

## 快速开始

### 方式一：一键启动完整演示栈

```bash
./scripts/run_demo_stack.sh
```

启动成功后访问：

- 前端：`http://127.0.0.1:4173`
- 后端：`http://127.0.0.1:5000`

### 方式二：分别启动前后端

启动后端：

```bash
./scripts/run_backend.sh
```

启动前端：

```bash
./scripts/run_frontend.sh
```

### 使用示例

#### 示例 1：查看项目总览

打开前端首页后，系统会自动请求：

- `/api/health`
- `/api/summary`

用于展示系统状态、数据规模、训练结果与囊泡目录摘要。

#### 示例 2：查看 LR-GNN 主线效果

在 `LR-GNN 主线分析` 页面中可以：

- 查看训练曲线
- 查看示例配体-受体对
- 切换 pair 并请求后端实时预测

对应接口：

```text
GET  /api/lr-gnn/demo
POST /api/lr-gnn/predict
```

#### 示例 3：查看囊泡可视化扩展

在 `全囊泡结构浏览` 页面中可以：

- 切换已同步的数据集
- 加载 `.gro` 结构
- 进行过滤、裁剪、显示模式切换

对应接口：

```text
GET /api/vesicle/datasets
```

## 配置说明

### Python 解释器

默认运行脚本使用：

```text
/home/sakura0329/miniconda3/envs/dgl_c/bin/python
```

如需修改，可通过环境变量覆盖：

```bash
PYTHON_BIN=/path/to/python ./scripts/run_backend.sh
```

### 默认端口

- 后端默认：`127.0.0.1:5000`
- 前端默认：`127.0.0.1:4173`

如需修改，可通过环境变量覆盖：

```bash
HOST=127.0.0.1 PORT=5001 ./scripts/run_backend.sh
HOST=127.0.0.1 PORT=4174 ./scripts/run_frontend.sh
```

### 日志位置

联调脚本默认将日志写入：

```text
logs/dev/backend.log
logs/dev/frontend.log
```

## API 说明

当前后端已提供以下接口：

### `GET /api/health`

返回服务状态，用于前端确认后端是否在线。

### `GET /api/summary`

返回项目总览摘要，包括：

- LR-GNN 数据规模
- 训练结果摘要
- 囊泡数据集数量
- 摘要来源文件路径

### `GET /api/lr-gnn/demo`

返回 LR-GNN 展示页所需的完整 demo 数据，包括：

- overview
- training history
- featured pairs
- 示例 ligand / receptor 信息

### `POST /api/lr-gnn/predict`

输入示例：

```json
{
  "ligand_id": "lig_protein_apoe",
  "receptor_id": "rec_ldlr",
  "ligand_gene_symbol": "APOE",
  "receptor_gene_symbol": "LDLR"
}
```

返回示例字段：

```json
{
  "ligand_id": "lig_protein_apoe",
  "receptor_id": "rec_ldlr",
  "score": 0.981065,
  "known_ligand": true,
  "known_receptor": true
}
```

### `GET /api/vesicle/datasets`

返回当前可视化镜像区中可切换的囊泡数据集列表，包括：

- `dataset_id`
- `label`
- `structure_url`
- `topology_url`
- `updated_at`

## 测试方法

### Python 语法检查

```bash
python -m compileall backend src scripts tests
```

### 前后端联调自检

```bash
./scripts/dev_smoke_test.sh
```

### 运行 Python 测试

```bash
pytest tests
```

也可以按模块单独测试：

```bash
pytest tests/lr_gnn
pytest tests/vesicle
```

### 前端构建检查

```bash
cd frontend
npm run build
```
