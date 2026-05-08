"""Minimal heterograph GNN stack for ligand-receptor link prediction."""

from __future__ import annotations

import argparse
import json
import os
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np

os.environ.setdefault("DGLBACKEND", "pytorch")

import dgl
import pandas as pd
import torch
from dgl.nn import GraphConv, HeteroGraphConv
from torch import nn
from torch.nn import functional as F

from .domain import Ligand, ProteinLigand, Receptor, TargetCell, Vesicle


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DATA_DIR = PROJECT_ROOT / "data" / "processed" / "v1" / "gnn_v1"
DEFAULT_LIGAND_NODES_PATH = DEFAULT_DATA_DIR / "ligand_nodes.csv"
DEFAULT_RECEPTOR_NODES_PATH = DEFAULT_DATA_DIR / "receptor_nodes.csv"
DEFAULT_EDGES_PATH = DEFAULT_DATA_DIR / "lr_edges.csv"
DEFAULT_OUTPUT_DIR = PROJECT_ROOT / "outputs" / "lr_gnn"
DEFAULT_CHECKPOINT_DIR = DEFAULT_OUTPUT_DIR / "checkpoints" / "gcn_v1"

DEFAULT_RANDOM_SEED = 42
DEFAULT_NEG_RATIO = 1
DEFAULT_SPLIT_RATIO = (0.8, 0.1, 0.1)
DEFAULT_HIDDEN_DIM = 64
DEFAULT_NUM_LAYERS = 2
DEFAULT_DROPOUT = 0.3
DEFAULT_LEARNING_RATE = 0.01
DEFAULT_WEIGHT_DECAY = 5e-4
DEFAULT_EPOCHS = 200
DEFAULT_EVAL_EVERY = 5

LIGAND_NODE_TYPE = "ligand"
RECEPTOR_NODE_TYPE = "receptor"
LR_EDGE_NAME = "binds"
LR_REVERSE_EDGE_NAME = "rev_binds"
LR_EDGE_TYPE = (LIGAND_NODE_TYPE, LR_EDGE_NAME, RECEPTOR_NODE_TYPE)
LR_REVERSE_EDGE_TYPE = (RECEPTOR_NODE_TYPE, LR_REVERSE_EDGE_NAME, LIGAND_NODE_TYPE)


@dataclass
class LinkPredictionDataset:
    graph: dgl.DGLHeteroGraph
    node_features: dict[str, torch.Tensor]
    train_edges: torch.Tensor
    train_labels: torch.Tensor
    val_edges: torch.Tensor
    val_labels: torch.Tensor
    test_edges: torch.Tensor
    test_labels: torch.Tensor
    train_pos_edges: torch.Tensor
    ligand_mapping: dict[str, int]
    receptor_mapping: dict[str, int]
    ligand_gene_mapping: dict[str, int]
    receptor_gene_mapping: dict[str, int]
    split_summary: dict[str, Any]
    feature_schema: dict[str, list[str]]


def _read_node_table(path: str | Path, id_column: str) -> tuple[pd.DataFrame, list[str]]:
    frame = pd.read_csv(path)
    if id_column not in frame.columns:
        raise ValueError(f"{Path(path).name} missing required column {id_column}")
    feature_columns = [column for column in frame.columns if column.startswith("feat_")]
    if not feature_columns:
        raise ValueError(f"{Path(path).name} must contain feat_ columns")
    return frame, feature_columns


def _to_feature_tensor(frame: pd.DataFrame, feature_columns: list[str]) -> torch.Tensor:
    return torch.tensor(frame[feature_columns].astype(float).to_numpy(), dtype=torch.float32)


def _build_key_mapping(frame: pd.DataFrame, key_column: str, id_column: str) -> dict[str, int]:
    mapping: dict[str, int] = {}
    for row in frame.itertuples(index=False):
        key = str(getattr(row, key_column))
        if key:
            mapping[key] = int(getattr(row, id_column))
    return mapping


def load_node_tables(
    ligand_nodes_path: str | Path = DEFAULT_LIGAND_NODES_PATH,
    receptor_nodes_path: str | Path = DEFAULT_RECEPTOR_NODES_PATH,
) -> tuple[pd.DataFrame, pd.DataFrame, dict[str, list[str]]]:
    ligand_nodes, ligand_features = _read_node_table(ligand_nodes_path, "ligand_node_id")
    receptor_nodes, receptor_features = _read_node_table(receptor_nodes_path, "receptor_node_id")
    return ligand_nodes, receptor_nodes, {
        LIGAND_NODE_TYPE: ligand_features,
        RECEPTOR_NODE_TYPE: receptor_features,
    }


def load_positive_edges(
    ligand_mapping: dict[str, int],
    receptor_mapping: dict[str, int],
    edges_path: str | Path = DEFAULT_EDGES_PATH,
) -> tuple[list[tuple[int, int, str]], set[int], set[int]]:
    labels = pd.read_csv(edges_path)
    required_columns = {"ligand_node_id", "receptor_node_id", "ligand_type"}
    if not required_columns.issubset(labels.columns):
        raise ValueError(f"{Path(edges_path).name} missing columns: {sorted(required_columns - set(labels.columns))}")

    edges: set[tuple[int, int, str]] = set()
    ligand_ids: set[int] = set()
    receptor_ids: set[int] = set()

    if {"ligand_id", "receptor_id"} <= set(labels.columns):
        for row in labels.itertuples(index=False):
            ligand_id = int(getattr(row, "ligand_node_id"))
            receptor_id = int(getattr(row, "receptor_node_id"))
            ligand_type = str(getattr(row, "ligand_type"))
            edges.add((ligand_id, receptor_id, ligand_type))
            ligand_ids.add(ligand_id)
            receptor_ids.add(receptor_id)
    else:
        for row in labels.itertuples(index=False):
            ligand = str(getattr(row, "ligand"))
            receptor = str(getattr(row, "receptor"))
            if ligand not in ligand_mapping or receptor not in receptor_mapping:
                continue
            ligand_id = int(ligand_mapping[ligand])
            receptor_id = int(receptor_mapping[receptor])
            ligand_type = str(getattr(row, "ligand_type"))
            edges.add((ligand_id, receptor_id, ligand_type))
            ligand_ids.add(ligand_id)
            receptor_ids.add(receptor_id)

    if not edges:
        raise ValueError("No positive ligand-receptor edges were loaded")
    return sorted(edges), ligand_ids, receptor_ids


def negative_sample(
    positive_edges: list[tuple[int, int, str]],
    ligand_ids: set[int],
    receptor_ids: set[int],
    count: int,
    *,
    seed: int = DEFAULT_RANDOM_SEED,
    ligand_type_by_node: dict[int, str],
) -> list[tuple[int, int, str]]:
    rng = random.Random(seed)
    positives = {(src, dst) for src, dst, _ in positive_edges}
    max_negatives = len(ligand_ids) * len(receptor_ids) - len(positives)
    target_count = min(count, max_negatives)

    ligand_list = sorted(ligand_ids)
    receptor_list = sorted(receptor_ids)
    negatives: set[tuple[int, int, str]] = set()
    while len(negatives) < target_count:
        src = rng.choice(ligand_list)
        dst = rng.choice(receptor_list)
        if (src, dst) in positives:
            continue
        negatives.add((src, dst, ligand_type_by_node[src]))
    return sorted(negatives)


def _split_samples(
    samples: list[tuple[int, int, int, str]],
    split_ratio: tuple[float, float, float],
) -> tuple[list[tuple[int, int, int, str]], list[tuple[int, int, int, str]], list[tuple[int, int, int, str]]]:
    total_ratio = sum(split_ratio)
    if abs(total_ratio - 1.0) > 1e-8:
        raise ValueError(f"split_ratio must sum to 1.0, got {total_ratio}")
    n_total = len(samples)
    n_train = int(n_total * split_ratio[0])
    n_val = int(n_total * split_ratio[1])
    return samples[:n_train], samples[n_train : n_train + n_val], samples[n_train + n_val :]


def _edge_tensor(samples: list[tuple[int, int, int, str]]) -> tuple[torch.Tensor, torch.Tensor]:
    edges = [(src, dst) for src, dst, _, _ in samples]
    labels = [label for _, _, label, _ in samples]
    if not edges:
        return torch.zeros((2, 0), dtype=torch.long), torch.zeros((0,), dtype=torch.float32)
    return (
        torch.tensor(edges, dtype=torch.long).t().contiguous(),
        torch.tensor(labels, dtype=torch.float32),
    )


def _summarize_split(samples: list[tuple[int, int, int, str]]) -> dict[str, Any]:
    positive_by_type: dict[str, int] = {}
    positive = 0
    negative = 0
    for _, _, label, ligand_type in samples:
        if label == 1:
            positive += 1
            positive_by_type[ligand_type] = positive_by_type.get(ligand_type, 0) + 1
        else:
            negative += 1
    return {
        "samples": len(samples),
        "positive": positive,
        "negative": negative,
        "positive_by_ligand_type": dict(sorted(positive_by_type.items())),
    }


def build_message_graph(
    num_ligands: int,
    num_receptors: int,
    train_pos_edges: torch.Tensor,
) -> dgl.DGLHeteroGraph:
    if train_pos_edges.numel() == 0:
        raise ValueError("train_pos_edges is empty")
    src = train_pos_edges[0]
    dst = train_pos_edges[1]
    return dgl.heterograph(
        {
            LR_EDGE_TYPE: (src, dst),
            LR_REVERSE_EDGE_TYPE: (dst, src),
        },
        num_nodes_dict={
            LIGAND_NODE_TYPE: int(num_ligands),
            RECEPTOR_NODE_TYPE: int(num_receptors),
        },
    )


def build_dataset(
    ligand_nodes_path: str | Path = DEFAULT_LIGAND_NODES_PATH,
    receptor_nodes_path: str | Path = DEFAULT_RECEPTOR_NODES_PATH,
    edges_path: str | Path = DEFAULT_EDGES_PATH,
    neg_ratio: int = DEFAULT_NEG_RATIO,
    split_ratio: tuple[float, float, float] = DEFAULT_SPLIT_RATIO,
    seed: int = DEFAULT_RANDOM_SEED,
) -> LinkPredictionDataset:
    ligand_nodes, receptor_nodes, feature_schema = load_node_tables(ligand_nodes_path, receptor_nodes_path)
    ligand_features = _to_feature_tensor(ligand_nodes, feature_schema[LIGAND_NODE_TYPE])
    receptor_features = _to_feature_tensor(receptor_nodes, feature_schema[RECEPTOR_NODE_TYPE])

    ligand_mapping = _build_key_mapping(ligand_nodes, "ligand_id", "ligand_node_id")
    receptor_mapping = _build_key_mapping(receptor_nodes, "receptor_id", "receptor_node_id")
    ligand_gene_mapping = _build_key_mapping(ligand_nodes, "gene_symbol", "ligand_node_id")
    receptor_gene_mapping = _build_key_mapping(receptor_nodes, "gene_symbol", "receptor_node_id")

    ligand_type_by_node = {
        int(row.ligand_node_id): str(row.ligand_type) for row in ligand_nodes.itertuples(index=False)
    }
    positive_edges, _ligand_ids, _receptor_ids = load_positive_edges(
        ligand_mapping,
        receptor_mapping,
        edges_path,
    )
    ligand_ids = set(ligand_mapping.values())
    receptor_ids = set(receptor_mapping.values())
    negative_edges = negative_sample(
        positive_edges,
        ligand_ids,
        receptor_ids,
        count=len(positive_edges) * int(neg_ratio),
        seed=seed,
        ligand_type_by_node=ligand_type_by_node,
    )

    samples = [(src, dst, 1, ligand_type) for src, dst, ligand_type in positive_edges]
    samples.extend((src, dst, 0, ligand_type) for src, dst, ligand_type in negative_edges)
    rng = random.Random(seed)
    rng.shuffle(samples)

    train_samples, val_samples, test_samples = _split_samples(samples, split_ratio)
    train_edges, train_labels = _edge_tensor(train_samples)
    val_edges, val_labels = _edge_tensor(val_samples)
    test_edges, test_labels = _edge_tensor(test_samples)

    train_pos = [(src, dst, label, ligand_type) for src, dst, label, ligand_type in train_samples if label == 1]
    train_pos_edges, _ = _edge_tensor(train_pos)
    graph = build_message_graph(
        num_ligands=len(ligand_nodes),
        num_receptors=len(receptor_nodes),
        train_pos_edges=train_pos_edges,
    )
    split_summary = {
        "train": _summarize_split(train_samples),
        "val": _summarize_split(val_samples),
        "test": _summarize_split(test_samples),
    }
    return LinkPredictionDataset(
        graph=graph,
        node_features={
            LIGAND_NODE_TYPE: ligand_features,
            RECEPTOR_NODE_TYPE: receptor_features,
        },
        train_edges=train_edges,
        train_labels=train_labels,
        val_edges=val_edges,
        val_labels=val_labels,
        test_edges=test_edges,
        test_labels=test_labels,
        train_pos_edges=train_pos_edges,
        ligand_mapping=ligand_mapping,
        receptor_mapping=receptor_mapping,
        ligand_gene_mapping=ligand_gene_mapping,
        receptor_gene_mapping=receptor_gene_mapping,
        split_summary=split_summary,
        feature_schema=feature_schema,
    )


class LinkPredictorGCN(nn.Module):
    def __init__(
        self,
        input_dims: dict[str, int],
        hidden_dim: int = DEFAULT_HIDDEN_DIM,
        num_layers: int = DEFAULT_NUM_LAYERS,
        dropout: float = DEFAULT_DROPOUT,
    ) -> None:
        super().__init__()
        if num_layers < 1:
            raise ValueError("num_layers must be at least 1")
        self.hidden_dim = int(hidden_dim)
        self.dropout = float(dropout)
        self.input_projections = nn.ModuleDict(
            {ntype: nn.Linear(int(dim), hidden_dim) for ntype, dim in input_dims.items()}
        )
        self.layers = nn.ModuleList(
            [
                HeteroGraphConv(
                    {
                        LR_EDGE_NAME: GraphConv(hidden_dim, hidden_dim, allow_zero_in_degree=True),
                        LR_REVERSE_EDGE_NAME: GraphConv(hidden_dim, hidden_dim, allow_zero_in_degree=True),
                    },
                    aggregate="sum",
                )
                for _ in range(num_layers)
            ]
        )

    def encode(
        self,
        graph: dgl.DGLHeteroGraph,
        node_features: dict[str, torch.Tensor],
    ) -> dict[str, torch.Tensor]:
        hidden = {
            ntype: F.relu(self.input_projections[ntype](features))
            for ntype, features in node_features.items()
        }
        for index, layer in enumerate(self.layers):
            hidden = layer(graph, hidden)
            hidden = {ntype: F.relu(features) for ntype, features in hidden.items()}
            if index < len(self.layers) - 1:
                hidden = {
                    ntype: F.dropout(features, p=self.dropout, training=self.training)
                    for ntype, features in hidden.items()
                }
        return hidden

    @staticmethod
    def decode(
        embeddings: dict[str, torch.Tensor],
        edge_index: torch.Tensor,
    ) -> torch.Tensor:
        if edge_index.numel() == 0:
            return torch.zeros((0,), dtype=torch.float32)
        src = embeddings[LIGAND_NODE_TYPE][edge_index[0]]
        dst = embeddings[RECEPTOR_NODE_TYPE][edge_index[1]]
        return torch.sigmoid(torch.sum(src * dst, dim=1))

    def forward(
        self,
        graph: dgl.DGLHeteroGraph,
        node_features: dict[str, torch.Tensor],
    ) -> dict[str, torch.Tensor]:
        return self.encode(graph, node_features)


def binary_auc(y_true: np.ndarray, y_score: np.ndarray) -> float:
    y_true = np.asarray(y_true, dtype=np.int64)
    y_score = np.asarray(y_score, dtype=np.float64)
    pos_count = int(np.sum(y_true == 1))
    neg_count = int(np.sum(y_true == 0))
    if pos_count == 0 or neg_count == 0:
        return float("nan")

    order = np.argsort(y_score)
    sorted_scores = y_score[order]
    ranks = np.empty_like(sorted_scores, dtype=np.float64)
    start = 0
    while start < len(sorted_scores):
        end = start + 1
        while end < len(sorted_scores) and sorted_scores[end] == sorted_scores[start]:
            end += 1
        ranks[start:end] = (start + 1 + end) / 2.0
        start = end
    original_ranks = np.empty_like(ranks)
    original_ranks[order] = ranks
    pos_rank_sum = float(np.sum(original_ranks[y_true == 1]))
    return (pos_rank_sum - pos_count * (pos_count + 1) / 2.0) / (pos_count * neg_count)


def average_precision(y_true: np.ndarray, y_score: np.ndarray) -> float:
    y_true = np.asarray(y_true, dtype=np.int64)
    y_score = np.asarray(y_score, dtype=np.float64)
    pos_count = int(np.sum(y_true == 1))
    if pos_count == 0:
        return float("nan")

    order = np.argsort(-y_score)
    sorted_true = y_true[order]
    true_positive_cumsum = np.cumsum(sorted_true == 1)
    ranks = np.arange(1, len(sorted_true) + 1)
    precision = true_positive_cumsum / ranks
    return float(np.sum(precision[sorted_true == 1]) / pos_count)


@torch.no_grad()
def evaluate(
    model: LinkPredictorGCN,
    dataset: LinkPredictionDataset,
    split: str = "test",
) -> dict[str, float]:
    model.eval()
    edges = getattr(dataset, f"{split}_edges")
    labels = getattr(dataset, f"{split}_labels")
    if labels.numel() == 0:
        return {"auc": float("nan"), "ap": float("nan")}
    embeddings = model(dataset.graph, dataset.node_features)
    pred = model.decode(embeddings, edges)
    return {
        "auc": binary_auc(labels.cpu().numpy(), pred.cpu().numpy()),
        "ap": average_precision(labels.cpu().numpy(), pred.cpu().numpy()),
    }


def _input_dims_from_dataset(dataset: LinkPredictionDataset) -> dict[str, int]:
    return {
        ntype: int(features.shape[1]) for ntype, features in dataset.node_features.items()
    }


def _config_payload(
    dataset: LinkPredictionDataset,
    *,
    hidden_dim: int,
    num_layers: int,
    dropout: float,
) -> dict[str, Any]:
    return {
        "node_counts": {
            LIGAND_NODE_TYPE: int(dataset.node_features[LIGAND_NODE_TYPE].shape[0]),
            RECEPTOR_NODE_TYPE: int(dataset.node_features[RECEPTOR_NODE_TYPE].shape[0]),
        },
        "input_dims": _input_dims_from_dataset(dataset),
        "hidden_dim": int(hidden_dim),
        "num_layers": int(num_layers),
        "dropout": float(dropout),
        "graph": {
            "node_types": [LIGAND_NODE_TYPE, RECEPTOR_NODE_TYPE],
            "edge_types": [LR_EDGE_NAME, LR_REVERSE_EDGE_NAME],
        },
        "feature_schema": dataset.feature_schema,
    }


def save_checkpoint(
    model: LinkPredictorGCN,
    dataset: LinkPredictionDataset,
    checkpoint_dir: str | Path,
    *,
    hidden_dim: int,
    num_layers: int,
    dropout: float,
) -> None:
    checkpoint_path = Path(checkpoint_dir)
    checkpoint_path.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), checkpoint_path / "model.pt")
    torch.save(
        {
            "ligand": dataset.train_pos_edges[0].clone(),
            "receptor": dataset.train_pos_edges[1].clone(),
        },
        checkpoint_path / "train_pos_edges.pt",
    )
    torch.save(dataset.node_features, checkpoint_path / "node_features.pt")
    (checkpoint_path / "node_mapping.json").write_text(
        json.dumps(
            {
                "ligand_id": dataset.ligand_mapping,
                "receptor_id": dataset.receptor_mapping,
                "ligand_gene_symbol": dataset.ligand_gene_mapping,
                "receptor_gene_symbol": dataset.receptor_gene_mapping,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    (checkpoint_path / "config.json").write_text(
        json.dumps(
            _config_payload(
                dataset,
                hidden_dim=hidden_dim,
                num_layers=num_layers,
                dropout=dropout,
            ),
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def _load_checkpoint_model(
    checkpoint_dir: str | Path,
) -> tuple[LinkPredictorGCN, dgl.DGLHeteroGraph, dict[str, torch.Tensor], dict[str, Any], dict[str, Any]]:
    checkpoint_path = Path(checkpoint_dir)
    model_config = json.loads((checkpoint_path / "config.json").read_text(encoding="utf-8"))
    node_mapping = json.loads((checkpoint_path / "node_mapping.json").read_text(encoding="utf-8"))
    train_pos_edges = torch.load(checkpoint_path / "train_pos_edges.pt", map_location="cpu")
    node_features = torch.load(checkpoint_path / "node_features.pt", map_location="cpu")
    graph = build_message_graph(
        num_ligands=model_config["node_counts"][LIGAND_NODE_TYPE],
        num_receptors=model_config["node_counts"][RECEPTOR_NODE_TYPE],
        train_pos_edges=torch.stack([train_pos_edges["ligand"], train_pos_edges["receptor"]]),
    )
    model = LinkPredictorGCN(
        input_dims=model_config["input_dims"],
        hidden_dim=model_config["hidden_dim"],
        num_layers=model_config["num_layers"],
        dropout=model_config["dropout"],
    )
    model.load_state_dict(torch.load(checkpoint_path / "model.pt", map_location="cpu"))
    model.eval()
    return model, graph, node_features, model_config, node_mapping


def _is_better_metric(candidate: float, best: float | None) -> bool:
    if np.isnan(candidate):
        return best is None
    if best is None or np.isnan(best):
        return True
    return candidate > best


def train_model(
    *,
    ligand_nodes_path: str | Path = DEFAULT_LIGAND_NODES_PATH,
    receptor_nodes_path: str | Path = DEFAULT_RECEPTOR_NODES_PATH,
    edges_path: str | Path = DEFAULT_EDGES_PATH,
    checkpoint_dir: str | Path = DEFAULT_CHECKPOINT_DIR,
    epochs: int = DEFAULT_EPOCHS,
    hidden_dim: int = DEFAULT_HIDDEN_DIM,
    num_layers: int = DEFAULT_NUM_LAYERS,
    dropout: float = DEFAULT_DROPOUT,
    learning_rate: float = DEFAULT_LEARNING_RATE,
    weight_decay: float = DEFAULT_WEIGHT_DECAY,
    seed: int = DEFAULT_RANDOM_SEED,
    eval_every: int = DEFAULT_EVAL_EVERY,
    neg_ratio: int = DEFAULT_NEG_RATIO,
) -> tuple[LinkPredictorGCN, LinkPredictionDataset]:
    torch.manual_seed(seed)
    np.random.seed(seed)
    random.seed(seed)

    dataset = build_dataset(
        ligand_nodes_path=ligand_nodes_path,
        receptor_nodes_path=receptor_nodes_path,
        edges_path=edges_path,
        seed=seed,
        neg_ratio=neg_ratio,
    )
    model = LinkPredictorGCN(
        input_dims=_input_dims_from_dataset(dataset),
        hidden_dim=hidden_dim,
        num_layers=num_layers,
        dropout=dropout,
    )
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate, weight_decay=weight_decay)
    criterion = nn.BCELoss()

    checkpoint_path = Path(checkpoint_dir)
    checkpoint_path.mkdir(parents=True, exist_ok=True)
    history: list[dict[str, Any]] = []
    best_val_auc: float | None = None
    best_val_ap: float | None = None
    best_epoch = 0

    for epoch in range(1, int(epochs) + 1):
        model.train()
        embeddings = model(dataset.graph, dataset.node_features)
        pred = model.decode(embeddings, dataset.train_edges)
        loss = criterion(pred, dataset.train_labels)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        if epoch == 1 or epoch % int(eval_every) == 0 or epoch == int(epochs):
            train_metrics = evaluate(model, dataset, "train")
            val_metrics = evaluate(model, dataset, "val")
            history_row = {
                "epoch": epoch,
                "loss": float(loss.item()),
                "train_auc": float(train_metrics["auc"]),
                "train_ap": float(train_metrics["ap"]),
                "val_auc": float(val_metrics["auc"]),
                "val_ap": float(val_metrics["ap"]),
            }
            history.append(history_row)
            print(
                f"epoch={epoch:03d} loss={loss.item():.4f} "
                f"train_auc={train_metrics['auc']:.4f} train_ap={train_metrics['ap']:.4f} "
                f"val_auc={val_metrics['auc']:.4f} val_ap={val_metrics['ap']:.4f}"
            )
            if _is_better_metric(val_metrics["auc"], best_val_auc):
                best_val_auc = float(val_metrics["auc"])
                best_val_ap = float(val_metrics["ap"])
                best_epoch = epoch
                save_checkpoint(
                    model,
                    dataset,
                    checkpoint_dir,
                    hidden_dim=hidden_dim,
                    num_layers=num_layers,
                    dropout=dropout,
                )

    last_epoch_metrics = {
        "train": evaluate(model, dataset, "train"),
        "val": evaluate(model, dataset, "val"),
        "test": evaluate(model, dataset, "test"),
    }
    for split in ("train", "val", "test"):
        metrics = last_epoch_metrics[split]
        print(f"last_epoch_{split}: auc={metrics['auc']:.4f} ap={metrics['ap']:.4f}")

    best_model, best_graph, best_features, _, _ = _load_checkpoint_model(checkpoint_dir)
    best_dataset = LinkPredictionDataset(
        graph=best_graph,
        node_features=best_features,
        train_edges=dataset.train_edges,
        train_labels=dataset.train_labels,
        val_edges=dataset.val_edges,
        val_labels=dataset.val_labels,
        test_edges=dataset.test_edges,
        test_labels=dataset.test_labels,
        train_pos_edges=dataset.train_pos_edges,
        ligand_mapping=dataset.ligand_mapping,
        receptor_mapping=dataset.receptor_mapping,
        ligand_gene_mapping=dataset.ligand_gene_mapping,
        receptor_gene_mapping=dataset.receptor_gene_mapping,
        split_summary=dataset.split_summary,
        feature_schema=dataset.feature_schema,
    )
    best_checkpoint_metrics = {
        "train": evaluate(best_model, best_dataset, "train"),
        "val": evaluate(best_model, best_dataset, "val"),
        "test": evaluate(best_model, best_dataset, "test"),
    }
    for split in ("train", "val", "test"):
        metrics = best_checkpoint_metrics[split]
        print(f"best_checkpoint_{split}: auc={metrics['auc']:.4f} ap={metrics['ap']:.4f}")

    history_payload = {"history": history}
    summary_payload = {
        "best_epoch": best_epoch,
        "best_val_auc": best_val_auc,
        "best_val_ap": best_val_ap,
        "last_epoch_metrics": last_epoch_metrics,
        "best_checkpoint_metrics": best_checkpoint_metrics,
        "split_summary": dataset.split_summary,
        "graph": {
            "ligand_nodes": int(dataset.node_features[LIGAND_NODE_TYPE].shape[0]),
            "receptor_nodes": int(dataset.node_features[RECEPTOR_NODE_TYPE].shape[0]),
            "train_positive_edges": int(dataset.train_pos_edges.shape[1]),
        },
        "training_config": {
            "epochs": int(epochs),
            "hidden_dim": int(hidden_dim),
            "num_layers": int(num_layers),
            "dropout": float(dropout),
            "learning_rate": float(learning_rate),
            "weight_decay": float(weight_decay),
            "seed": int(seed),
            "eval_every": int(eval_every),
            "neg_ratio": int(neg_ratio),
        },
    }
    (checkpoint_path / "history.json").write_text(
        json.dumps(history_payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (checkpoint_path / "summary.json").write_text(
        json.dumps(summary_payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    return model, dataset


class GNNBindingPredictor:
    def __init__(self, checkpoint_dir: str | Path = DEFAULT_CHECKPOINT_DIR) -> None:
        (
            self.model,
            self.graph,
            self.node_features,
            _model_config,
            node_mapping,
        ) = _load_checkpoint_model(checkpoint_dir)
        self.ligand_mapping: dict[str, int] = node_mapping["ligand_id"]
        self.receptor_mapping: dict[str, int] = node_mapping["receptor_id"]
        self.ligand_gene_mapping: dict[str, int] = node_mapping["ligand_gene_symbol"]
        self.receptor_gene_mapping: dict[str, int] = node_mapping["receptor_gene_symbol"]
        with torch.no_grad():
            self.embeddings = self.model(self.graph, self.node_features)

    def pair_binding_prob(self, ligand: Ligand, receptor: Receptor) -> float:
        ligand_index: int | None = None
        receptor_index: int | None = None

        if ligand.ligand_id in self.ligand_mapping:
            ligand_index = int(self.ligand_mapping[ligand.ligand_id])
        elif isinstance(ligand, ProteinLigand) and ligand.gene_symbol in self.ligand_gene_mapping:
            ligand_index = int(self.ligand_gene_mapping[ligand.gene_symbol])

        if receptor.receptor_id in self.receptor_mapping:
            receptor_index = int(self.receptor_mapping[receptor.receptor_id])
        elif receptor.gene_symbol in self.receptor_gene_mapping:
            receptor_index = int(self.receptor_gene_mapping[receptor.gene_symbol])

        if ligand_index is None or receptor_index is None:
            return 0.0
        edge = torch.tensor([[ligand_index], [receptor_index]], dtype=torch.long)
        with torch.no_grad():
            return float(self.model.decode(self.embeddings, edge).item())

    def binding_probability(self, vesicle: Vesicle, cell: TargetCell) -> float:
        prob_none = 1.0
        for ligand in vesicle.ligands:
            for receptor in cell.receptors:
                prob_none *= 1.0 - self.pair_binding_prob(ligand, receptor)
        return 1.0 - prob_none


def build_train_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Train the first ligand-receptor heterograph GNN.")
    parser.add_argument("--ligand-nodes-path", default=str(DEFAULT_LIGAND_NODES_PATH))
    parser.add_argument("--receptor-nodes-path", default=str(DEFAULT_RECEPTOR_NODES_PATH))
    parser.add_argument("--edges-path", default=str(DEFAULT_EDGES_PATH))
    parser.add_argument("--checkpoint-dir", default=str(DEFAULT_CHECKPOINT_DIR))
    parser.add_argument("--epochs", type=int, default=DEFAULT_EPOCHS)
    parser.add_argument("--hidden-dim", type=int, default=DEFAULT_HIDDEN_DIM)
    parser.add_argument("--num-layers", type=int, default=DEFAULT_NUM_LAYERS)
    parser.add_argument("--dropout", type=float, default=DEFAULT_DROPOUT)
    parser.add_argument("--learning-rate", type=float, default=DEFAULT_LEARNING_RATE)
    parser.add_argument("--weight-decay", type=float, default=DEFAULT_WEIGHT_DECAY)
    parser.add_argument("--seed", type=int, default=DEFAULT_RANDOM_SEED)
    parser.add_argument("--eval-every", type=int, default=DEFAULT_EVAL_EVERY)
    parser.add_argument("--neg-ratio", type=int, default=DEFAULT_NEG_RATIO)
    return parser


def train_main() -> None:
    args = build_train_arg_parser().parse_args()
    train_model(
        ligand_nodes_path=args.ligand_nodes_path,
        receptor_nodes_path=args.receptor_nodes_path,
        edges_path=args.edges_path,
        checkpoint_dir=args.checkpoint_dir,
        epochs=args.epochs,
        hidden_dim=args.hidden_dim,
        num_layers=args.num_layers,
        dropout=args.dropout,
        learning_rate=args.learning_rate,
        weight_decay=args.weight_decay,
        seed=args.seed,
        eval_every=args.eval_every,
        neg_ratio=args.neg_ratio,
    )


def build_predict_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Predict one ligand-receptor binding probability.")
    parser.add_argument("ligand", help="Ligand key. Prefer ligand_id, e.g. lig_protein_sema3f")
    parser.add_argument("receptor", help="Receptor key. Prefer receptor_id, e.g. rec_plxna3")
    parser.add_argument(
        "--ligand-gene-symbol",
        default="",
        help="Optional protein ligand gene symbol fallback for protein ligands.",
    )
    parser.add_argument(
        "--receptor-gene-symbol",
        default="",
        help="Optional receptor gene symbol fallback.",
    )
    parser.add_argument("--checkpoint-dir", default=str(DEFAULT_CHECKPOINT_DIR))
    return parser


def predict_main() -> None:
    args = build_predict_arg_parser().parse_args()
    predictor = GNNBindingPredictor(args.checkpoint_dir)
    if args.ligand_gene_symbol:
        ligand: Ligand = ProteinLigand(
            ligand_id=args.ligand,
            name=args.ligand_gene_symbol or args.ligand,
            gene_symbol=args.ligand_gene_symbol,
        )
    else:
        ligand = Ligand(ligand_id=args.ligand, name=args.ligand)
    receptor = Receptor(
        receptor_id=args.receptor,
        gene_symbol=args.receptor_gene_symbol or args.receptor,
        name=args.receptor_gene_symbol or args.receptor,
    )
    prob = predictor.pair_binding_prob(ligand, receptor)
    print(f"{args.ligand},{args.receptor},{prob:.6f}")
