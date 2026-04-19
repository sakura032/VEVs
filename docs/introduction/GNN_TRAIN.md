# LR-GNN 训练链路说明

这份文档说明本次新增的配体-受体 GNN 训练内容。当前目标不是追求模型效果，而是先用最简单、成熟、可运行的技术走通第一版 AI 链路：把配体和受体转成图上的蛋白节点，用 DGL + PyTorch 训练一个 0/1 链接预测模型，输出某个配体-受体对的结合概率。

旧的 `src/vesicle/` 囊泡构建代码暂时保留原样。本链路独立放在 `src/lr_gnn/`、`data/lr_gnn/`、`scripts/lr_gnn_*.py` 和 `tests/lr_gnn/` 中，不依赖旧的 GROMACS/囊泡精确建模流程。

## 1. 设计七步和当前代码的对应关系

| 设计步骤 | 原始设计 | 当前实现 |
| --- | --- | --- |
| 第一步：构建图 | 每个蛋白质是节点，`labels_lr.csv` 中的配体-受体对是边 | `src/lr_gnn/dataset.py` 读取 `nodes.csv` 和 `labels_lr.csv`，把训练集正样本边转成 DGLGraph |
| 第二步：节点特征初始化 | N 个蛋白质，每个节点用长度为 N 的 one-hot 向量 | `torch.eye(num_nodes, dtype=torch.float32)`，得到形状为 `[N, N]` 的节点特征矩阵 |
| 第三步：消息传递 | 2-3 层 GCN/GAT，做邻居聚合、线性变换和激活 | `src/lr_gnn/model.py` 使用 DGL `GraphConv`，默认 2 层 GCN，隐藏维度 64，ReLU + dropout |
| 第四步：解码/打分 | 对配体 A 和受体 B，取 `h_A`、`h_B`，内积后 sigmoid | `LinkPredictorGCN.decode()` 对边两端 embedding 做 dot product，再 `torch.sigmoid()` |
| 第五步：计算损失 | 正样本标签 1，负样本标签 0，用 BCELoss | `src/lr_gnn/train.py` 使用 `nn.BCELoss()` |
| 第六步：反向传播及更新 | loss 反向传播，Adam 更新 GNN 参数 | `optimizer = torch.optim.Adam(...)`，每个 epoch 执行 `loss.backward()` 和 `optimizer.step()` |
| 第七步：评估 | 测试集输出概率，用 AUC、AP 衡量排序能力 | `src/lr_gnn/metrics.py` 自实现 `binary_auc()` 和 `average_precision()`，避免引入 sklearn |

当前版本只引入 GNN 编码器和点积解码器，没有引入 MLP、CNN、RNN、Transformer 或其他复杂神经网络结构。

## 2. 新增目录和文件职责

### 2.1 正式数据目录

`data/lr_gnn/gnn_data/`

- `nodes.csv`：蛋白节点表。每个蛋白对应一个图节点。
- `labels_lr.csv`：配体-受体正样本边表。每一行代表一个已知配体-受体关系。

`sr/` 仍然是实验和原始迁移参考目录，已经被 `.gitignore` 排除。正式训练不要依赖 `sr/`，后续如果还需要从 `sr/` 中提取数据，应先把可复用数据或脚本迁入 `data/lr_gnn/`、`src/lr_gnn/` 或 `scripts/`。

### 2.2 Python 包

`src/lr_gnn/`

- `config.py`：默认路径和超参数。
- `domain.py`：配体、受体、囊泡、靶细胞的轻量领域对象。
- `dataset.py`：读取 CSV、负采样、划分 train/val/test、构建 DGL 图和张量。
- `model.py`：DGL GCN 编码器和点积 + sigmoid 解码器。
- `metrics.py`：AUC、AP 指标函数。
- `train.py`：训练、评估、保存 checkpoint。
- `predict.py`：加载 checkpoint，做配体-受体推理和囊泡-靶细胞聚合概率。
- `__init__.py`：导出主要对象，方便外部调用。

### 2.3 命令入口

`scripts/`

- `lr_gnn_train.py`：项目级训练入口，内部调用 `src.lr_gnn.train.main()`。
- `lr_gnn_predict.py`：项目级单对配体-受体预测入口，内部调用 `GNNBindingPredictor`。

### 2.4 测试

`tests/lr_gnn/`

- `test_dataset.py`：验证数据集构建、张量形状、图构建和标签。
- `test_model.py`：验证 GCN 前向传播和解码输出形状/范围。

### 2.5 输出目录

`outputs/lr_gnn/checkpoints/gcn_v1/`

训练时会保存当前最佳验证集 AUC 对应的 checkpoint。该目录已被 `.gitignore` 排除，不进入 Git。

## 3. 输入 CSV 数据结构

### 3.1 `nodes.csv`

当前列为：

```text
gene_symbol,n_experiments,is_ev_protein,node_id
```

字段含义：

| 字段 | 类型 | 当前用途 |
| --- | --- | --- |
| `gene_symbol` | string | 蛋白标识。当前直接使用基因符号作为蛋白 ID，例如 `SEMA3F` |
| `n_experiments` | int | 元数据，表示实验出现次数。当前 v1 不作为节点特征使用 |
| `is_ev_protein` | bool | 元数据，表示是否为 EV 相关蛋白。当前 v1 不作为节点特征使用 |
| `node_id` | int | DGL 图中的节点编号，必须能唯一映射到一个 `gene_symbol` |

训练代码只强制要求 `gene_symbol` 和 `node_id` 两列存在。`n_experiments`、`is_ev_protein` 目前保留，供后续节点特征升级时使用。

### 3.2 `labels_lr.csv`

当前列为：

```text
ligand,receptor,evidence,receptor_in_ev
```

字段含义：

| 字段 | 类型 | 当前用途 |
| --- | --- | --- |
| `ligand` | string | 配体基因符号，必须能在 `nodes.csv` 中找到 |
| `receptor` | string | 受体基因符号，必须能在 `nodes.csv` 中找到 |
| `evidence` | string/int | 证据来源元数据。当前 v1 不参与训练 |
| `receptor_in_ev` | bool | 受体是否在 EV 蛋白数据中出现的元数据。当前 v1 不参与训练 |

训练代码只强制要求 `ligand` 和 `receptor` 两列存在。每一行会被当作正样本，标签为 1。如果某一行的 `ligand` 或 `receptor` 不在 `nodes.csv` 的映射中，这一行会被跳过。

## 4. 领域对象数据结构

领域对象在 `src/lr_gnn/domain.py` 中，目前已经进入特异性结合建模的重构阶段，主要服务于后续配体、囊泡、受体、靶细胞和器官上下文的数据规范化。

```python
Ligand(ligand_id: str, name: str, ...)
ProteinLigand(ligand_id: str, name: str, protein_id: str | None = None, gene_symbol: str | None = None, ...)
LipidLigand(ligand_id: str, name: str, lipidmaps_id: str | None = None, ...)
GlycanLigand(ligand_id: str, name: str, glytoucan_id: str | None = None, ...)

Vesicle(vesicle_id: str, name: str, ligands: list[Ligand])
Receptor(receptor_id: str, gene_symbol: str, ...)
TargetCell(cell_type_id: str, name: str, receptors: list[Receptor], ...)
Organ(organ_id: str, name: str, target_cells: list[TargetCell])
```

含义：

- `Ligand` 是基础配体候选对象，保存配体公共字段。
- `ProteinLigand`、`LipidLigand`、`GlycanLigand` 通过继承表达蛋白、脂质、糖链三类配体。
- `Vesicle` 通过组合关系保存 `ligands: list[Ligand]`，一个囊泡可以包含不同类型配体。
- `Receptor` 表示靶细胞表面受体候选对象。
- `TargetCell` 表示具体靶细胞类型，并保存 `receptors: list[Receptor]`。
- `Organ` 表示器官上下文，并保存 `target_cells: list[TargetCell]`。

注意：当前训练仍不是从这些领域对象直接生成样本，而是从旧版 `labels_lr.csv` 生成正样本边。领域对象层已经先行规范化，训练数据加载层会在后续阶段再对齐。

## 5. 训练数据集对象结构

训练阶段的核心对象是 `src/lr_gnn/dataset.py` 中的 `LinkPredictionDataset`：

```python
LinkPredictionDataset(
    graph: dgl.DGLGraph,
    node_features: torch.Tensor,
    train_edges: torch.Tensor,
    train_labels: torch.Tensor,
    val_edges: torch.Tensor,
    val_labels: torch.Tensor,
    test_edges: torch.Tensor,
    test_labels: torch.Tensor,
    train_pos_edges: torch.Tensor,
    node_mapping: dict[str, int],
)
```

假设：

- `N` = 蛋白节点数量。
- `E_train` = 训练样本数量，包含正样本和负样本。
- `E_val` = 验证样本数量，包含正样本和负样本。
- `E_test` = 测试样本数量，包含正样本和负样本。
- `H` = GCN 隐藏维度，当前默认 `64`。

各字段含义和形状：

| 字段 | 类型/形状 | 含义 |
| --- | --- | --- |
| `graph` | `dgl.DGLGraph` | GNN 消息传递图。当前只用训练集正样本边构建，并加入反向边和 self-loop |
| `node_features` | `torch.Tensor [N, N]` | one-hot 节点特征矩阵 |
| `train_edges` | `torch.Tensor [2, E_train]` | 训练边，第一行是 source 节点 id，第二行是 destination 节点 id |
| `train_labels` | `torch.Tensor [E_train]` | 训练标签，正样本为 1，负样本为 0 |
| `val_edges` | `torch.Tensor [2, E_val]` | 验证边 |
| `val_labels` | `torch.Tensor [E_val]` | 验证标签 |
| `test_edges` | `torch.Tensor [2, E_test]` | 测试边 |
| `test_labels` | `torch.Tensor [E_test]` | 测试标签 |
| `train_pos_edges` | `torch.Tensor [2, E_train_pos]` | 训练集中标签为 1 的正样本边，用于构建消息传递图和保存 checkpoint |
| `node_mapping` | `dict[str, int]` | 从 `gene_symbol` 到 `node_id` 的映射 |

### 5.1 为什么消息传递图只用训练正样本

`build_message_graph()` 用 `train_pos_edges` 构图，而不是用全部正样本构图。原因是验证集和测试集中的正样本不能提前泄漏给模型，否则评估会变得过于乐观。

构图逻辑：

1. 从训练集中筛出正样本边。
2. 对每条配体到受体边 `(ligand_id, receptor_id)`，加入反向边 `(receptor_id, ligand_id)`。
3. 加入 self-loop，让节点在消息传递时保留自己的信息。

因此 DGL 图用于“传播信息”，而 `train_edges`、`val_edges`、`test_edges` 用于“打分和算损失/指标”。

### 5.2 负采样

当前使用最简单的随机负采样：

1. 从正样本里收集所有出现过的 ligand 节点集合。
2. 从正样本里收集所有出现过的 receptor 节点集合。
3. 随机组合 `(ligand_id, receptor_id)`。
4. 如果组合不在已知正样本中，就当作负样本。
5. 负样本数量默认为正样本数量的 `NEG_RATIO` 倍，当前 `NEG_RATIO = 1`。

这意味着当前负样本并不保证生物学上一定“不结合”，只是“没有出现在当前正样本表中”。这是链路预测任务里常见的第一版做法，但后续需要更严谨的负样本策略。

### 5.3 数据划分

默认划分在 `src/lr_gnn/config.py`：

```python
SPLIT_RATIO = (0.8, 0.1, 0.1)
RANDOM_SEED = 42
```

代码会把正负样本混合、按随机种子打乱，然后切分为训练集、验证集和测试集。

## 6. 模型结构和张量流

模型在 `src/lr_gnn/model.py` 中，核心类是 `LinkPredictorGCN`。

### 6.1 编码器：GCN

默认超参数：

```python
HIDDEN_DIM = 64
NUM_LAYERS = 2
DROPOUT = 0.3
```

结构：

```text
node_features [N, N]
    -> GraphConv(input_dim=N, hidden_dim=64)
    -> ReLU
    -> Dropout
    -> GraphConv(hidden_dim=64, hidden_dim=64)
    -> embeddings [N, 64]
```

如果把 `--num-layers` 改成更大的值，中间会继续追加 `GraphConv(hidden_dim, hidden_dim)`。当前最后一层后不再接 ReLU，直接把输出作为节点 embedding。

### 6.2 解码器：点积 + sigmoid

对一批边 `edge_index`：

```text
edge_index [2, E]
embeddings [N, H]

src = embeddings[edge_index[0]]  # [E, H]
dst = embeddings[edge_index[1]]  # [E, H]
score = sum(src * dst, dim=1)    # [E]
prob = sigmoid(score)            # [E]
```

输出的 `prob` 是每条配体-受体边的预测结合概率，范围为 0 到 1。

## 7. 训练循环

训练入口在 `src/lr_gnn/train.py`：

1. `build_dataset()` 读取 CSV，构造 `LinkPredictionDataset`。
2. 创建 `LinkPredictorGCN`。
3. 创建 Adam 优化器。
4. 每个 epoch：
   - 用 `model(dataset.graph, dataset.node_features)` 计算全部节点 embedding。
   - 用 `model.decode(embeddings, dataset.train_edges)` 对训练边打分。
   - 用 `nn.BCELoss()` 对预测概率和 `train_labels` 计算 loss。
   - `loss.backward()` 反向传播。
   - `optimizer.step()` 更新 GCN 参数。
5. 每隔 `EVAL_EVERY` 个 epoch 在验证集上计算 AUC 和 AP。
6. 如果验证集 AUC 变好，就保存 checkpoint。
7. 训练结束后打印 train/val/test 三个 split 的 AUC 和 AP。

当前默认训练参数在 `src/lr_gnn/config.py`：

```python
LEARNING_RATE = 0.01
WEIGHT_DECAY = 5e-4
EPOCHS = 200
EVAL_EVERY = 5
PATIENCE = 20
```

注意：`PATIENCE` 目前只是配置项，还没有实现早停逻辑。当前版本会跑满 `EPOCHS`。

## 8. 指标

`src/lr_gnn/metrics.py` 提供两个指标：

- `binary_auc(y_true, y_score)`：ROC AUC，看正样本是否整体排在负样本前面。
- `average_precision(y_true, y_score)`：AP，看正样本在按分数降序排序时的平均精度。

这两个指标看的是排序能力，不要求预测概率的绝对数值已经校准得很好。对于当前第一版模型，这比只看单个概率值更有意义。

当前指标实现只依赖 `numpy`，不依赖 `scikit-learn`。

## 9. Checkpoint 结构

默认保存目录：

```text
outputs/lr_gnn/checkpoints/gcn_v1/
```

保存文件：

| 文件 | 含义 |
| --- | --- |
| `model.pt` | PyTorch 模型权重 |
| `train_pos_edges.pt` | 构建消息传递图所需的训练正样本边 |
| `node_mapping.json` | `gene_symbol -> node_id` 映射 |
| `config.json` | 推理时重建模型所需的 `num_nodes`、`input_dim`、`hidden_dim`、`num_layers`、`dropout` |

推理时不会重新读取训练 CSV，而是读取 checkpoint 中保存的图结构元数据和模型配置。

## 10. 推理流程

推理代码在 `src/lr_gnn/predict.py`。

`GNNBindingPredictor` 初始化时会：

1. 读取 `config.json`。
2. 读取 `node_mapping.json`。
3. 读取 `train_pos_edges.pt`，重建 DGL 消息传递图。
4. 用 `torch.eye(num_nodes)` 重建 one-hot 节点特征。
5. 创建 `LinkPredictorGCN`。
6. 加载 `model.pt`。
7. 计算并缓存全部节点 embedding。

对单个配体-受体对：

```python
predictor.pair_binding_prob(
    ProteinLigand(ligand_id="protein:SEMA3F", name="SEMA3F", gene_symbol="SEMA3F"),
    Receptor(receptor_id="receptor:PLXNA3", gene_symbol="PLXNA3"),
)
```

逻辑：

1. 查 `node_mapping`，把 `SEMA3F` 和 `PLXNA3` 转成节点 id。
2. 从缓存的 `embeddings` 中取出两个节点 embedding。
3. 点积 + sigmoid，返回一个 0 到 1 的 float。
4. 如果 ligand 或 receptor 不在 `node_mapping` 中，当前返回 `0.0`。

对囊泡和靶细胞：

```python
predictor.binding_probability(vesicle, cell)
```

逻辑是枚举 `vesicle.ligands` 和 `cell.receptors` 的所有配体-受体组合，先得到每对的概率 `p_i`，再用：

```text
P(at least one pair binds) = 1 - product(1 - p_i)
```

这只是一个第一版聚合策略，默认假设不同配体-受体对的结合事件近似独立。后续如果有更明确的生物学建模需求，需要替换这个聚合公式。

## 11. 正式运行方式

你后续使用的新环境是：

```text
/home/sakura0329/miniconda3/envs/dgl_c
```

建议运行时显式设置 DGL 后端：

```bash
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python scripts/lr_gnn_train.py --epochs 200
```

快速 smoke test：

```bash
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python scripts/lr_gnn_train.py --epochs 1 --hidden-dim 8 --eval-every 1
```

单对配体-受体预测：

```bash
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python scripts/lr_gnn_predict.py SEMA3F PLXNA3
```

测试 LR-GNN 和旧 vesicle 代码：

```bash
env DGLBACKEND=pytorch /home/sakura0329/miniconda3/envs/dgl_c/bin/python -m pytest tests/lr_gnn tests/vesicle -q
```

当前正式 LR-GNN 链路不需要 `torch_geometric`、`transformers`、`matplotlib` 或 `scikit-learn`。它需要的核心库是：

- `torch`
- `dgl`
- `pandas`
- `numpy`
- `pytest`，仅测试需要

已知环境风险：当前 `dgl_c` 环境中 DGL 能跑通 smoke test 和测试，但 `pip check` 会提示 `dgl 2.4.0` 要求 `torch<=2.4.0`，而环境里是 CPU 版 `torch 2.11.0+cpu`。如果后续遇到 DGL 运行异常，需要优先考虑重新对齐 DGL 和 PyTorch 版本。

## 12. 现在是否还需要继续增添代码

为了“先有第一版 AI、先跑通完整链路”，当前代码已经够用：

- 能从 CSV 构图。
- 能生成 one-hot 节点特征。
- 能训练 GCN。
- 能负采样。
- 能算 BCELoss。
- 能用 Adam 更新参数。
- 能输出 AUC/AP。
- 能保存 checkpoint。
- 能对单个配体-受体对做推理。
- 能对 `Vesicle` 和 `TargetCell` 做第一版整体概率聚合。

后续如果要做成更稳定、更像正式实验系统，建议再补这些内容：

| 优先级 | 建议 | 原因 |
| --- | --- | --- |
| 高 | 保存训练 metrics 到 JSON/CSV | 方便比较不同实验，而不是只看终端输出 |
| 高 | 实现 `PATIENCE` 早停 | 当前配置里有 `PATIENCE`，但训练循环还没有用它 |
| 高 | 增加批量预测脚本 | 现在只有单对预测，后续可能需要对一批 LR pair 或一个囊泡-靶细胞组合做预测 |
| 中 | 固化 `dgl_c` 环境文件 | 避免 DGL/PyTorch 版本不匹配导致别人复现失败 |
| 中 | 增加数据校验脚本 | 检查重复节点、缺失节点、重复 LR pair、空 split 等 |
| 中 | 引入更可靠的负采样策略 | 当前随机负样本只代表“未知”，不代表真正不结合 |
| 中 | 使用 `n_experiments`、`is_ev_protein` 等节点特征 | 当前 one-hot 是最简单实现，但没有利用元数据 |
| 中 | 引入 STRING/PPI 或共现边作为额外图结构 | 当前图只来自 LR 正样本，图信息很弱 |
| 低 | 支持 GAT 或可配置模型类型 | 当前先用 GCN 足够，后续再比较 GAT |
| 低 | 概率校准 | AUC/AP 看排序，若要解释绝对概率，需要额外校准 |

建议下一步不要急着改模型结构，而是先把“训练命令 -> checkpoint -> predict 命令 -> metrics 记录”这条实验闭环固定下来。这样后面无论模型效果多离谱，都能稳定复现实验结果，并且知道每一次改动到底改变了什么。
