# LR-GNN `processed/v1` Schema

这份文档只描述当前正式使用的 `processed/v1` 数据契约。

## 1. 目录

```text
data/processed/v1/
├─ ligands.csv
├─ receptors.csv
├─ lr_pairs.csv
├─ lr_source_evidence.csv
├─ organs.csv
├─ cell_types.csv
├─ cell_receptors.csv
├─ vesicles.csv
├─ vesicle_ligands.csv
├─ processed_summary.json
├─ build_summary.json
└─ gnn_v1/
   ├─ ligand_nodes.csv
   ├─ receptor_nodes.csv
   ├─ lr_edges.csv
   └─ dataset_summary.json
```

## 2. 正式对象层

### 2.1 `ligands.csv`

| 列名 | 含义 |
| --- | --- |
| `ligand_id` | 配体主键 |
| `ligand_type` | `protein` / `lipid` / `glycan` / `non_protein` |
| `name` | 配体名称 |
| `group` | 分组字段，当前可留空 |
| `source_db` | 来源数据库 |
| `source_id` | 来源记录号 |
| `pmid` | PubMed ID |
| `protein_id` | protein ligand 预留字段 |
| `gene_symbol` | protein ligand 基因符号 |
| `raw_ligand_name` | non-protein 原始名称 |
| `proxy_gene_symbol` | non-protein proxy gene |
| `chebi_id` | non-protein ChEBI |
| `ligand_type_guess` | non-protein 粗分类 |
| `molecule_class` | non-protein 分子类别 |
| `lipidmaps_id` | lipid 预留字段 |
| `head_group` | lipid 预留字段 |
| `glytoucan_id` | glycan 预留字段 |
| `glycan_class` | glycan 预留字段 |

### 2.2 `receptors.csv`

| 列名 | 含义 |
| --- | --- |
| `receptor_id` | 受体主键 |
| `gene_symbol` | 受体基因符号 |
| `name` | 展示名称 |

### 2.3 `lr_pairs.csv`

| 列名 | 含义 |
| --- | --- |
| `lr_pair_id` | LR 主键 |
| `ligand_id` | 指向 `ligands.csv` |
| `receptor_id` | 指向 `receptors.csv` |

### 2.4 `lr_source_evidence.csv`

| 列名 | 含义 |
| --- | --- |
| `lr_source_evidence_id` | 证据主键 |
| `vesicle_id` | 囊泡锚点 |
| `vesicle_ligand_id` | 囊泡-配体关系锚点 |
| `ligand_id` | 配体锚点 |
| `receptor_id` | 受体锚点 |
| `lr_pair_id` | LR 锚点 |
| `cell_type_id` | 细胞类型锚点 |
| `cell_receptor_id` | 细胞-受体关系锚点 |
| `organ_id` | 器官锚点 |
| `source_db` | 来源数据库 |
| `source_id` | 原始记录号 |
| `pmid` | PubMed ID |

当前这张表的定位是：

```text
LR 来源溯源表
```

## 3. liver 侧对象层

### 3.1 `organs.csv`

当前固定：

```text
org_liver,liver
```

### 3.2 `cell_types.csv`

当前固定 7 类：

- `hepatocyte`
- `cholangiocyte`
- `lsec_periportal`
- `lsec_central_venous`
- `kupffer_tolerogenic`
- `macrophage_inflammatory`
- `hepatic_stellate_cell`

列为：

| 列名 | 含义 |
| --- | --- |
| `cell_type_id` | 细胞类型主键 |
| `name` | 名称 |
| `major_class` | 上级分类 |
| `organ_id` | 指向 `organs.csv` |

### 3.3 `cell_receptors.csv`

当前固定 24 条 liver receptor-side 关系。

| 列名 | 含义 |
| --- | --- |
| `cell_receptor_id` | 关系主键 |
| `cell_type_id` | 指向 `cell_types.csv` |
| `receptor_id` | 指向 `receptors.csv` |

当前这些关系不再来自中间 candidate 表，而是直接由代码中的正式配置生成。

## 4. vesicle 侧对象层

### 4.1 `vesicles.csv`

| 列名 | 含义 |
| --- | --- |
| `vesicle_id` | 囊泡主键 |
| `name` | 囊泡名称 |

### 4.2 `vesicle_ligands.csv`

| 列名 | 含义 |
| --- | --- |
| `vesicle_ligand_id` | 关系主键 |
| `vesicle_id` | 指向 `vesicles.csv` |
| `ligand_id` | 指向 `ligands.csv` |

当前这两张表仍为空表头，用于后续 vesicle-level 阶段。

## 5. `gnn_v1` 导出层

`gnn_v1` 是从 `processed/v1` 自动导出的训练输入层，不是新的领域对象层。

### 5.1 `ligand_nodes.csv`

| 列名 | 含义 |
| --- | --- |
| `ligand_node_id` | 连续整数 ligand 节点 ID |
| `ligand_id` | 指向 `ligands.csv` |
| `display_name` | 展示名 |
| `gene_symbol` | protein ligand 基因符号 |
| `ligand_type` | `protein` / `non_protein` |
| `feat_*` | ligand 规则特征列 |

当前 `feat_*` 主要包括：

- ligand type one-hot
- 是否有 `gene_symbol`
- 是否有 `chebi_id`
- 是否有 `proxy_gene_symbol`
- 是否被 Connectome / legacy / CellPhoneDB 支持
- 正边度数

### 5.2 `receptor_nodes.csv`

| 列名 | 含义 |
| --- | --- |
| `receptor_node_id` | 连续整数 receptor 节点 ID |
| `receptor_id` | 指向 `receptors.csv` |
| `display_name` | 展示名 |
| `gene_symbol` | receptor 基因符号 |
| `feat_*` | receptor 规则特征列 |

当前 `feat_*` 主要包括：

- 是否出现在 `cell_receptors.csv`
- 总入度
- protein / non-protein 入度
- 是否有 protein / non-protein 边
- 是否被 Connectome / legacy / CellPhoneDB 支持

### 5.3 `lr_edges.csv`

| 列名 | 含义 |
| --- | --- |
| `edge_id` | 来自 `lr_pair_id` |
| `ligand_node_id` | ligand 节点 ID |
| `receptor_node_id` | receptor 节点 ID |
| `ligand_id` | 指向 `ligands.csv` |
| `receptor_id` | 指向 `receptors.csv` |
| `ligand_type` | 边对应 ligand 类型 |

### 5.4 `dataset_summary.json`

提供：

- ligand / receptor 节点数
- ligand / receptor 特征列名
- ligand type 构成
- 正边总数
- 按 ligand type 的正边构成
- cell readout 覆盖情况
- 当前图的 node type / edge type

## 6. 当前训练图语义

第一版正式训练图已经明确为：

```text
ligand <-> receptor
```

具体边界：

- 训练图只包含 `ligand` 与 `receptor` 两类节点
- 主边为 `ligand -> receptor`
- 为了消息传递，训练时补 `receptor -> ligand` 反向边
- `cell_type` 不进入训练图
- `vesicle` 不进入训练图
- `cell_receptors.csv` 继续作为图外 readout 层

## 7. 当前特征策略

当前不再使用：

```text
node_features = torch.eye(num_nodes)
```

也就是说，identity one-hot 已经退出主线。当前只保留正式表里可直接导出的极简规则特征。

## 8. 关系图

```text
organs ──< cell_types ──< cell_receptors >── receptors

vesicles ──< vesicle_ligands >── ligands

ligands ──< lr_pairs >── receptors

lr_source_evidence
  ├─ 可挂到对象层
  └─ 也可挂到关系层

processed/v1 -> gnn_v1
```

## 9. 边界

当前 schema 明确不承担：

- 候选审阅中间层
- 复杂的组织表达证据矩阵
- vesicle 丰度或 surface density
- 更复杂的训练特征设计

这些留给下一阶段的模型与推理设计。
