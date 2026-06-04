# Scripts Directory

## 作用

`scripts/` 目录用于存放离线工具、数据构建入口和展示资源导出工具。

这里的脚本主要服务于三类工作：

1. 数据构建与训练
2. 展示资源导出
3. 扩展模块输出与同步

## 当前脚本分类

### 主线数据与模型

- `lr_gnn_build_data.py`
  从原始数据构建 `processed/v1` 和 `gnn_v1`
- `lr_gnn_train.py`
  训练 LR-GNN 模型
- `lr_gnn_predict.py`
  对单个配体-受体组合进行预测

### 展示资源导出

- `lr_gnn_export_demo.py`
  导出前端展示页使用的 LR-GNN 演示数据

### 囊泡扩展模块

- `vesicle_build.py`
  生成囊泡结构文件
- `vesicle_sync_frontend.py`
  将囊泡结果同步到前端展示目录

### 运行与联调

- `run_backend.sh`
  用 `dgl_c` 环境启动 Flask 后端
- `run_frontend.sh`
  启动前端 Vite 展示站点
- `run_demo_stack.sh`
  一次启动前后端，并执行联调自检
- `dev_smoke_test.sh`
  对后端接口、前端代理和可视化镜像做快速检查

## 目录原则

1. `scripts/` 是离线工具区，不是在线服务层
2. 业务逻辑应尽量位于 `src/`，脚本只负责调用和导出
3. 后续网页接口应通过 `backend/` 调用 `src/`，而不是直接调用 `scripts/`
