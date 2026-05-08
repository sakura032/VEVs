# LR-GNN Training

这份文档只描述当前仍然有效的 LR-GNN 主线。

## 1. 现在的流程

当前流程已经压缩成两步：

1. 从 `data/raw/lr_sources/` 直接生成 `data/processed/v1/`
2. 从 `data/processed/v1/` 直接训练 GNN

不再保留：

- `data/interim/lr_gnn/*.csv`
- `candidates.csv` 中间模板
- 多阶段 `prepare_candidates -> build_processed_v1 -> build_gnn_ready` 串联脚本

## 2. 当前代码结构

当前真正需要关心的 Python 文件只有这几个：

- `src/lr_gnn/domain.py`
  - 领域对象定义：`Ligand`、`Receptor`、`Vesicle`、`TargetCell`、`Organ`
- `src/lr_gnn/data.py`
  - 原始 LR 数据读取
  - `processed/v1` 正式表生成
  - `gnn_v1` 训练输入导出
- `src/lr_gnn/gnn.py`
  - 数据集加载
  - 异构 GNN 模型
  - 训练与评估
  - checkpoint 推理

脚本只保留 3 个：

- `scripts/lr_gnn_build_data.py`
  - 从 raw 直达 `processed/v1` 和 `gnn_v1`
- `scripts/lr_gnn_train.py`
  - 训练入口
- `scripts/lr_gnn_predict.py`
  - 单对推理入口

## 3. 数据目录

当前数据目录整理为：

```text
data/
├─ raw/
│  ├─ lr_sources/
│  │  ├─ ConnectomeDB2025_human.csv
│  │  ├─ legacy_labels_lr.csv
│  │  └─ cellphonedb/
│  └─ reference/
├─ processed/
│  └─ v1/
│     ├─ ligands.csv
│     ├─ receptors.csv
│     ├─ lr_pairs.csv
│     ├─ lr_source_evidence.csv
│     ├─ organs.csv
│     ├─ cell_types.csv
│     ├─ cell_receptors.csv
│     ├─ vesicles.csv
│     ├─ vesicle_ligands.csv
│     ├─ processed_summary.json
│     ├─ build_summary.json
│     └─ gnn_v1/
│        ├─ ligand_nodes.csv
│        ├─ receptor_nodes.csv
│        ├─ lr_edges.csv
│        └─ dataset_summary.json
```

## 4. 当前训练输入

训练不再读取旧 `data/lr_gnn/gnn_data/`。

当前训练输入固定为：

- `data/processed/v1/gnn_v1/ligand_nodes.csv`
- `data/processed/v1/gnn_v1/receptor_nodes.csv`
- `data/processed/v1/gnn_v1/lr_edges.csv`

它们都由 `scripts/lr_gnn_build_data.py` 自动生成。

当前口径下：

- receptor 侧先固定
- ligand 侧同时包含 `protein` 与 `non_protein`
- 训练图是 `ligand <-> receptor` 两类节点的异构图
- 训练任务仍是 pair-level link prediction
- `cell_receptors.csv` 继续作为图外 readout 层
- liver 侧 7 类 cell type 与 24 条 `cell_receptors` 已作为下游 readout 骨架保留

节点特征也已经更新：

- 不再使用 `node_features = torch.eye(num_nodes)` 这类 identity one-hot
- ligand 节点使用极简规则特征
- receptor 节点使用极简规则特征
- 节点 ID 只用于索引，不进入模型输入

## 5. 如何重建数据

继续使用 `dgl_c`：

```bash
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python scripts/lr_gnn_build_data.py
```

这一步会同时完成：

1. raw -> `processed/v1`
2. `processed/v1` -> `processed/v1/gnn_v1`

如果你想只保留部分 protein priority，也可以显式传：

```bash
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python scripts/lr_gnn_build_data.py --include-protein-priorities tier_a_core,tier_b_expand
```

默认行为是不做 protein pair 筛选，直接保留全部 raw 支持的 protein pair。

## 6. 如何训练

```bash
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python scripts/lr_gnn_train.py --epochs 1 --hidden-dim 8 --eval-every 1
```

默认 checkpoint 输出到：

```text
outputs/lr_gnn/checkpoints/gcn_v1/
```

当前 checkpoint 目录会至少包含：

- `model.pt`
- `config.json`
- `node_mapping.json`
- `node_features.pt`
- `train_pos_edges.pt`
- `history.json`
- `summary.json`

## 7. 如何推理

当前单对推理建议优先使用正式 ID：
查看可预测节点：
   head -n 20 data/processed/v1/gnn_v1/ligand_nodes.csv
   head -n 20 data/processed/v1/gnn_v1/receptor_nodes.csv

预测单个 LR pair：
   python scripts/lr_gnn_predict.py lig_protein_xxx rec_xxx

   输出格式：
   ligand_key,receptor_key,score

```bash
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python scripts/lr_gnn_predict.py lig_protein_sema3f rec_plxna3
```

若是旧 checkpoint，也仍可传 gene symbol fallback：

```bash
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python scripts/lr_gnn_predict.py lig_protein_sema3f rec_plxna3 --ligand-gene-symbol SEMA3F --receptor-gene-symbol PLXNA3
```

## 8. 最小验证

```bash
conda run -n vesicle_sim python -m compileall src scripts tests
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python -m pytest tests/lr_gnn
```

如果只做一个冒烟训练：

```bash
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python scripts/lr_gnn_train.py --epochs 1 --hidden-dim 8 --eval-every 1
```

## 9. 目前代码到底完成了什么

当前代码已经完成 4 件事：

1. 把 ConnectomeDB、legacy labels、CellPhoneDB 汇总成正式 `ligands/receptors/lr_pairs`
2. 把 liver 侧 `organs/cell_types/cell_receptors` 固定进 `processed/v1`
3. 把正式表导出成可训练的 `gnn_v1` 异构节点表和正边表
4. 用 DGL + PyTorch 跑通一个第一版异构 GNN 链接预测模型

也就是说：

```text
原始来源 -> 正式表 -> 训练输入 -> 训练/推理
```

这条主线现在已经闭环。后续主要工作不再是继续拆文件，而是设计更好的模型与 vesicle-level 推理。
