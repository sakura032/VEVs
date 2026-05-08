# VEVs

VEVs 当前主线已经收敛为一条清晰的 ligand-receptor GNN 流程：

```text
raw LR sources -> processed/v1 -> gnn_v1 -> train/predict
```

旧的 candidate 中间层和旧版 `data/lr_gnn/gnn_data/` 已经退出主线。

## Current Focus

- 维护一套清楚的 ligand-receptor 正式数据层
- 训练和推理第一版 LR-GNN
- 为后续 liver cell targeting 和 vesicle-level 推理打基础

## Quick Start

### Python

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Build Data

当前数据构建只需要一个脚本：

```bash
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python scripts/lr_gnn_build_data.py
```

它会同时完成：

1. `data/raw/lr_sources/` -> `data/processed/v1/`
2. `data/processed/v1/` -> `data/processed/v1/gnn_v1/`

### Train LR-GNN

```bash
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python scripts/lr_gnn_train.py --epochs 1 --hidden-dim 8 --eval-every 1
```

当前训练输入：

- `data/processed/v1/gnn_v1/ligand_nodes.csv`
- `data/processed/v1/gnn_v1/receptor_nodes.csv`
- `data/processed/v1/gnn_v1/lr_edges.csv`

训练输出默认写入：

- `outputs/lr_gnn/checkpoints/gcn_v1/`

当前训练图已经是异构图：

```text
ligand <-> receptor
```

并且不再使用 identity one-hot 节点特征。

### Predict One Pair

```bash
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python scripts/lr_gnn_predict.py lig_protein_sema3f rec_plxna3
```

### Frontend Shell

```bash
cd frontend
npm install
npm run dev
```

## Project Structure

```text
.
├─ README.md
├─ requirements.txt
├─ data/
│  ├─ raw/
│  │  ├─ lr_sources/
│  │  └─ reference/
│  └─ processed/
│     └─ v1/
├─ docs/
│  ├─ design/
│  ├─ development/
│  ├─ introduction/
│  └─ user_guide/
├─ frontend/
├─ outputs/
│  └─ lr_gnn/
├─ scripts/
│  ├─ lr_gnn_build_data.py
│  ├─ lr_gnn_train.py
│  └─ lr_gnn_predict.py
├─ src/
│  └─ lr_gnn/
│     ├─ domain.py
│     ├─ data.py
│     └─ gnn.py
└─ tests/
   └─ lr_gnn/
```

## What The Current Code Already Does

当前代码已经完成：

1. 从 ConnectomeDB、legacy labels、CellPhoneDB 汇总 protein 与 non-protein LR 关系
2. 生成正式 `processed/v1` 表
3. 固定 liver 侧 7 类 `cell_types` 和 24 条 `cell_receptors`
4. 导出 `gnn_v1` 训练输入
5. 跑通第一版异构 GNN 训练与单对推理

也就是说，现在不是“还在拼数据碎片”，而是已经有一条闭环主线。

## Validation

```bash
conda run -n vesicle_sim python -m compileall src scripts tests
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python -m pytest tests/lr_gnn
cd frontend && npm run lint && npm run build
```

推荐继续阅读：

- `docs/introduction/GNN_TRAIN.md`
- `docs/development/5_4_data.md`
- `docs/development/lr_gnn_processed_v1_schema.md`
