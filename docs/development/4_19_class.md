# 4/19 特异性结合领域对象重构记录

## 本阶段边界

4.19日完成情况和后续计划,本阶段只真正落地第一步领域对象重构：

- 代码层只修改 `src/lr_gnn/domain.py`。
- 不新增 `src/lr_gnn/data_schema.py`。
- 不重构 `dataset.py`、`model.py`、`train.py`、`predict.py`。
- 不移动或删除现有 `data/lr_gnn/gnn_data/` 数据。
- 允许旧 GCN v1 训练链路与新的领域对象层短期不完全对应。

这次重构的目标不是马上恢复训练脚本可用，而是先把后续特异性结合建模需要的核心生物对象方向定下来。

## 新领域对象设计

新的领域对象层以“配体继承 + 囊泡组合”为核心。

配体端不再用 `role` 或简单字符串字段表达类别，而是用继承关系表达类别：

- `Ligand`：基础配体候选对象，保存公共字段。
- `ProteinLigand`：蛋白配体，继承 `Ligand`。
- `LipidLigand`：脂质配体，继承 `Ligand`。
- `GlycanLigand`：糖链配体，继承 `Ligand`。

囊泡与配体之间采用组合关系：

- `Vesicle` 内部包含 `ligands: list[Ligand]`。
- 一个囊泡可以同时包含蛋白、脂质、糖链三类配体。
- `Vesicle.add_ligand()` 用于向囊泡对象追加配体。

受体侧和靶向上下文先建立最小结构：

- `Receptor`：表示靶细胞表面受体候选对象。
- `TargetCell`：表示具体靶细胞类型，并包含 `receptors: list[Receptor]`。
- `Organ`：表示器官上下文，并包含 `target_cells: list[TargetCell]`。

这为后续从单纯 edge-level prediction 过渡到 context-conditioned edge prediction 预留空间。例如后续可以建模：

```text
P(bind | ligand, receptor, cell_type, organ)
```

当前文件不再保留旧名称到新名称的过渡别名。后续代码应统一使用 `ProteinLigand` 表示蛋白配体，使用 `TargetCell` 表示具体靶细胞类型。

## 未来 data_schema.py 建议

本阶段不创建 `src/lr_gnn/data_schema.py`。后续在源数据和预处理流程明确后，可以新增该模块，用于集中保存数据契约。

建议 `data_schema.py` 只负责：

- 标准 CSV 文件名。
- 每张 CSV 的 required columns。
- 枚举值约束，例如 ligand 类型只允许 `protein`、`lipid`、`glycan`。
- 训练前数据校验所需的列名常量。

它不应该负责：

- 读取大型数据。
- 构建 DGL 图。
- 执行负采样。
- 训练模型。

换句话说，`data_schema.py` 应该是数据契约说明层，不是训练逻辑层。

## 后续建议的数据表

未来建议把数据目录逐步整理为：

```text
data/lr_gnn/raw/
data/lr_gnn/processed/v1/
```

`raw/` 保存原始来源数据，不直接训练；`processed/v1/` 保存清洗后的标准训练输入。

建议后续标准表包括：

| 文件 | 作用 |
| --- | --- |
| `ligands.csv` | 统一保存候选配体，包括蛋白、脂质、糖链 |
| `vesicles.csv` | 保存囊泡或 EV 类型 |
| `vesicle_ligands.csv` | 表示囊泡和配体之间的组合关系 |
| `receptors.csv` | 保存受体目录 |
| `organs.csv` | 保存器官上下文 |
| `cell_types.csv` | 保存具体靶细胞类型 |
| `cell_receptors.csv` | 表示细胞类型和受体表达谱 |
| `lr_pairs.csv` | 保存一般生物学 ligand-receptor 相互作用 |
| `ev_specific_evidence.csv` | 保存 EV 特异结合、摄取或阻断证据 |

第一版最小数据可以先只准备：

```text
ligands.csv
receptors.csv
lr_pairs.csv
```

如果要体现囊泡对象，则补充：

```text
vesicles.csv
vesicle_ligands.csv
```

如果要进入肝脏靶向背景，则补充：

```text
organs.csv
cell_types.csv
cell_receptors.csv
```

## 现有 gnn_data 去留建议

当前目录：

```text
data/lr_gnn/gnn_data/
```

里面有两张旧版 GCN v1 使用的数据表：

```text
nodes.csv
labels_lr.csv
```

这两张表当前不要删除。它们仍然可以作为旧版 protein-only 链路的参考数据，也可以作为未来迁移的种子数据。

### nodes.csv

当前列：

```text
gene_symbol,n_experiments,is_ev_protein,node_id
```

建议：

- `gene_symbol` 可以继续复用到未来 `ProteinLigand.gene_symbol` 或 `Receptor.gene_symbol`。
- `n_experiments` 可以作为 evidence 或 confidence 的辅助参考，但不能直接等价为置信度。
- `is_ev_protein` 可以作为 EV 候选配体筛选线索，但不能证明该蛋白一定是表面配体。
- `node_id` 不建议长期保留为人工稳定 ID。未来应由标准化数据构图流程重新生成节点编号。

结论：

- 暂时保留。
- 后续迁移时可拆分进 `ligands.csv`、`receptors.csv` 或图构建阶段的临时 node mapping。
- 不建议继续把它作为长期标准节点表。

### labels_lr.csv

当前列：

```text
ligand,receptor,evidence,receptor_in_ev
```

建议：

- `ligand` 可以迁移到未来 `lr_pairs.csv` 的 `ligand_id` 或配体名称映射。
- `receptor` 可以迁移到未来 `lr_pairs.csv` 的 `receptor_id` 或受体名称映射。
- `evidence` 可进一步清洗成 `pmid`、`source_id`、`evidence_type` 等字段。
- `receptor_in_ev` 不建议作为受体本体属性。它更像证据或上下文信息，后续应转入 evidence/context 相关字段。

结论：

- 暂时保留为旧版 protein ligand-receptor 正样本种子。
- 后续可迁移为 `lr_pairs.csv` 的基础来源之一。
- 不建议直接作为新一代特异性结合训练主表。

## 推荐迁移策略

短期策略：

```text
保留 data/lr_gnn/gnn_data/
不删除 nodes.csv
不删除 labels_lr.csv
不移动路径
```

中期策略：

```text
新增 data/lr_gnn/processed/v1/
把旧 gnn_data 中可复用字段清洗进新标准表
把 gnn_data 标注为 legacy_gnn_v1
```

长期策略：

```text
训练代码只依赖 processed/v1/
gnn_data 不再作为正式输入
需要保留时仅作为历史参考或迁移来源
```

## 本阶段不做的事

本阶段明确不做：

- 不创建 `data_schema.py`。
- 不设计最终训练图 schema。
- 不改 DGL 图构建逻辑。
- 不改负采样逻辑。
- 不保证 `scripts/lr_gnn_train.py` 继续跑通。
- 不保证 `scripts/lr_gnn_predict.py` 继续跑通。

下一阶段如果要继续推进，建议优先设计 `processed/v1` 的标准 CSV，再重写 `dataset.py`，让它从新数据契约构建训练图。
