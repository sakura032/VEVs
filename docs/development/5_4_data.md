# 5.4 Data

这份文档记录当前 LR-GNN 数据主线的最终整理结果。

## 1. 当前结论

当前数据流程已经简化为：

```text
raw sources -> processed/v1 -> processed/v1/gnn_v1
```

不再保留：

- `data/interim/lr_gnn/`
- `protein_lr_candidates.csv`
- `non_protein_ligand_candidates.csv`
- `liver_cell_receptor_candidates.csv`
- `candidate_summary.json`

原因很直接：

- 当前 receptor 不做人为筛选
- 当前 ligand 也不做人为筛选
- 因此不需要再用 candidate 表做人为审阅过渡层

## 2. 现在的数据目录

当前只保留两类数据目录：

```text
data/
├─ raw/
│  ├─ lr_sources/
│  └─ reference/
└─ processed/
   └─ v1/
```

### 2.1 `data/raw/lr_sources/`

这是当前直接参与建表的原始来源：

- `ConnectomeDB2025_human.csv`
- `legacy_labels_lr.csv`
- `cellphonedb/`

它们的角色分别是：

- `ConnectomeDB2025_human.csv`
  - 提供 protein ligand-receptor 主体来源
- `legacy_labels_lr.csv`
  - 提供旧版正边支持记录
- `cellphonedb/`
  - 提供 protein LR 支持
  - 提供 non-protein ligand 及其 receptor 记录

### 2.2 `data/raw/reference/`

这里放当前不直接参与主线建表、但保留作背景参考的原始资料，例如：

- `ExoCarta_lipid_details_6.txt`
- `normal_tissue.tsv`

## 3. 当前代码如何从 raw 生成正式表

现在真正负责数据构建的核心文件只有一个：

```text
src/lr_gnn/data.py
```

它完成三件事：

1. 读取 raw 来源并汇总 protein / non-protein LR 关系
2. 直接写出 `data/processed/v1/`
3. 再直接导出 `data/processed/v1/gnn_v1/`

也就是说，过去的三段式：

```text
prepare_candidates -> build_processed_v1 -> build_gnn_ready
```

已经被收缩成：

```text
build_data
```

## 4. `processed/v1` 里现在有什么

当前正式表包括：

- `ligands.csv`
- `receptors.csv`
- `lr_pairs.csv`
- `lr_source_evidence.csv`
- `organs.csv`
- `cell_types.csv`
- `cell_receptors.csv`
- `vesicles.csv`
- `vesicle_ligands.csv`

### 4.1 `ligands.csv`

当前同时包含：

- `protein`
- `non_protein`

说明：

- protein ligand 直接来自 raw 的 protein LR 支持并集
- non-protein ligand 直接来自 CellPhoneDB 的 biosynthesis-enzyme proxy 记录
- 当前不再额外拆成 lipid / glycan / small molecule 子流程

### 4.2 `receptors.csv`

当前 receptor 来自两部分并集：

- 所有正式 `lr_pairs.csv` 中出现过的 receptor
- liver 侧 24 条正式 `cell_receptors` 用到的 receptor

当前 receptor 不再通过单独 candidate 表筛选。

### 4.3 `lr_pairs.csv`

这是当前第一版正式 GNN 的正边来源。

当前特点：

- 同时包含 protein 与 non-protein pair
- 不再要求先写 candidate csv 再挑 tier 才能进正式表
- 如需限制 protein priority，只作为构建参数使用，而不是再生成中间 candidate 文件

### 4.4 `lr_source_evidence.csv`

这张表当前的实际含义是：

```text
LR 来源溯源表
```

它主要回答：

```text
这条正式 ligand-receptor pair 来自哪个原始来源记录？
```

当前它不是 EV-specific evidence 表。

### 4.5 `organs.csv`

当前只保留：

```text
org_liver,liver
```

### 4.6 `cell_types.csv`

当前固定 7 类 liver target cell：

- `hepatocyte`
- `cholangiocyte`
- `lsec_periportal`
- `lsec_central_venous`
- `kupffer_tolerogenic`
- `macrophage_inflammatory`
- `hepatic_stellate_cell`

### 4.7 `cell_receptors.csv`

当前固定 24 条 liver receptor-side 关系。

现在它们不再来自单独的 `liver_cell_receptor_candidates.csv`，而是直接内置在 `src/lr_gnn/data.py` 中的正式配置。

这 24 条的意义是：

```text
7 类 liver target cell 各自的第一版正式 receptor 关系
```

### 4.8 `vesicles.csv` 与 `vesicle_ligands.csv`

当前仍然保留空表头，原因是：

- 这轮主要完成 LR 主线和训练准备
- vesicle-level 设计还没有进入正式入表阶段

## 4.9 正式对象层 vs 训练输入层

这两层最容易混，所以这里单独对照一次：

| 正式对象层 | 训练输入层 | 当前关系 | 主要区别 |
| --- | --- | --- | --- |
| `ligands.csv` | `gnn_v1/ligand_nodes.csv` | 一行 ligand 会映射成一行 ligand 节点 | 前者保存生物对象属性，后者额外补 `ligand_node_id` 和 `feat_*` 规则特征 |
| `receptors.csv` | `gnn_v1/receptor_nodes.csv` | 一行 receptor 会映射成一行 receptor 节点 | 前者保存受体对象属性，后者额外补 `receptor_node_id` 和 `feat_*` 规则特征 |
| `lr_pairs.csv` | `gnn_v1/lr_edges.csv` | 一条正式 LR pair 会映射成一条训练边 | 前者表达正式正边关系，后者表达图里的 `ligand -> receptor` 边并保留节点索引 |
| `cell_receptors.csv` | 不单独生成节点表 | 不直接进训练图 | 它当前只在两处发挥作用：一是贡献 `feat_in_cell_receptors`，二是继续作为图外 liver cell readout 关系 |
| `organs.csv` / `cell_types.csv` | 不进入 `gnn_v1` | 当前只留在正式层 | 这一轮不把 `organ` 和 `cell_type` 放进训练图，避免图语义过杂 |
| `vesicles.csv` / `vesicle_ligands.csv` | 不进入 `gnn_v1` | 当前只留空表头 | vesicle-level 还没正式接入训练图 |

可以把它记成一句话：

```text
processed/v1 = 正式对象真身
gnn_v1 = 从正式对象真身导出的训练格式
```

也就是说，`gnn_v1` 不是另一套新的生物学真相，而是为了让模型能直接读取 `ligand`、`receptor` 和 `lr_pair`，把正式表重编码成异构图节点表与边表。

## 5. `gnn_v1` 训练输入层

`processed/v1` 写完后，会继续自动导出：

```text
data/processed/v1/gnn_v1/
├─ ligand_nodes.csv
├─ receptor_nodes.csv
├─ lr_edges.csv
└─ dataset_summary.json
```

这里已经不再是“一个同构图节点表 + 一个正边表”的旧口径，而是正式改成：

```text
ligand <-> receptor
```

也就是只把 `ligand` 和 `receptor` 放进训练图，`cell_type` 与 `vesicle` 都继续留在图外。

### 5.1 `ligand_nodes.csv`

只包含 ligand 节点。

当前每行除了稳定 ID 外，还会直接带上极简规则特征。第一版明确保留：

- `ligand_type` one-hot
- 是否 `protein`
- 是否 `non_protein`
- 是否有 `gene_symbol`
- 是否有 `chebi_id`
- 是否有 `proxy_gene_symbol`
- 是否被 `ConnectomeDB2025`
- 是否被 `legacy_labels`
- 是否被 `CellPhoneDB`
- 正边度数

这样做的目的很明确：

- 不再把节点身份本身当作输入特征
- 只使用正式表里已经稳定存在的低风险结构化信息
- 避免 `torch.eye(num_nodes)` 导致的 identity 记忆

### 5.2 `receptor_nodes.csv`

只包含 receptor 节点。

第一版 receptor 规则特征明确保留：

- 是否出现在 `cell_receptors.csv`
- 总入度
- protein 入度
- non-protein 入度
- 是否存在 protein 边
- 是否存在 non-protein 边
- 是否被 `ConnectomeDB2025`
- 是否被 `legacy_labels`
- 是否被 `CellPhoneDB`

这里特别重要的一点是：

`cell_receptors.csv` 仍然不进入训练图本身，但会作为 receptor 节点的一个图外锚点，通过 `feat_in_cell_receptors` 进入节点特征，同时继续保留下游 liver cell readout 作用。

### 5.3 `lr_edges.csv`

一行对应一条正式 `lr_pair`。

当前仍然同时包含：

- protein 正边
- non-protein 正边

但图结构上已经明确拆成两类节点之间的异构关系。

### 5.4 `dataset_summary.json`

用于快速回答：

- 当前 ligand / receptor 各有多少节点
- 当前各自用了哪些 `feat_*` 特征列
- 当前有多少正边
- ligand type 的构成是什么
- 当前有多少 cell readout receptor
- 当前异构图包含哪些 node type / edge type

## 5.5 当前训练图与 readout 的关系

当前这条链现在应该这样理解：

```text
训练图:
ligand <-> receptor

图外 readout:
receptor -> cell_receptors -> liver cell types
```

也就是说：

- 训练任务仍然只是 pair-level link prediction
- GNN 只学习 ligand 与 receptor 的表示和打分
- liver 侧 7 类 target cell 仍然通过 `cell_receptors.csv` 在图外做聚合
- 这一轮不把 `cell_type` 直接塞进训练图，避免图语义混乱

## 6. 为什么现在不再要 candidates

之前 candidate 层存在的意义是：

- 先把 raw 汇总成中间候选
- 再人工判断哪些进入正式层

但现在这个假设已经变了：

- receptor 侧不做中间筛选
- ligand 侧也不做中间筛选
- liver 侧 24 条 cell receptor 已经定稿

因此继续保留 candidate 层只会带来两类混乱：

1. 目录更乱
2. 代码里存在重复的“汇总一次”和“再抄一次”

所以这一轮已经明确改成：

```text
直接从 raw 汇总到正式表
```

## 7. 当前代码到底完成了哪些任务

现在的代码已经实际完成了这些任务：

1. 读取 ConnectomeDB、legacy labels、CellPhoneDB
2. 合并 protein LR 关系
3. 提取 non-protein ligand-receptor 关系
4. 生成正式 `ligands.csv`
5. 生成正式 `receptors.csv`
6. 生成正式 `lr_pairs.csv`
7. 生成正式 `lr_source_evidence.csv`
8. 固定写入 `organs.csv`
9. 固定写入 7 类 `cell_types.csv`
10. 固定写入 24 条 `cell_receptors.csv`
11. 导出 `gnn_v1/ligand_nodes.csv`
12. 导出 `gnn_v1/receptor_nodes.csv`
13. 导出 `gnn_v1/lr_edges.csv`
14. 以异构图方式跑通训练和单对推理

所以当前主线已经不是“还在设计数据”，而是：

```text
数据主线已经闭环，可以直接进入模型设计
```

## 8. 当前最重要的代码文件

### 8.1 `src/lr_gnn/domain.py`

负责定义领域对象：

- `Ligand`
- `ProteinLigand`
- `NonProteinLigand`
- `Receptor`
- `Vesicle`
- `TargetCell`
- `Organ`

### 8.2 `src/lr_gnn/data.py`

负责：

- raw 读取
- processed 写表
- gnn 输入导出

### 8.3 `src/lr_gnn/gnn.py`

负责：

- 数据集加载
- 异构 GNN 模型
- metric
- 训练
- checkpoint 推理

当前这部分还额外承担：

- `history.json` 训练历史输出
- `summary.json` 最佳 checkpoint 与最后 epoch 的分开统计
- checkpoint 回载后的单对推理

## 9. 当前保留的脚本

只保留这 3 个：

- `scripts/lr_gnn_build_data.py`
- `scripts/lr_gnn_train.py`
- `scripts/lr_gnn_predict.py`

过去那些多阶段脚本都已经不再需要。

## 10. 当前建议

这轮整理完成后，下一步不该再继续拆数据文件，而应该直接推进：

1. 第一版正式 GNN 的任务定义
2. node feature 设计
3. negative sampling 设计
4. pair score 到 liver cell score 的聚合
5. vesicle-level 输入如何接到这条主线

一句话总结：

```text
当前数据层已经整理清楚，后续重心应转到模型设计，而不是继续维护候选层
```
