"""Dataset construction for ligand-receptor link prediction."""

from __future__ import annotations

import os
import random
from dataclasses import dataclass
from pathlib import Path

os.environ.setdefault("DGLBACKEND", "pytorch")

import dgl
import pandas as pd
import torch

from . import config


@dataclass
class LinkPredictionDataset:
    """Tensors and graph object used by the first GNN training loop."""

    graph: dgl.DGLGraph
    node_features: torch.Tensor
    train_edges: torch.Tensor
    train_labels: torch.Tensor
    val_edges: torch.Tensor
    val_labels: torch.Tensor
    test_edges: torch.Tensor
    test_labels: torch.Tensor
    train_pos_edges: torch.Tensor
    node_mapping: dict[str, int]


def load_node_mapping(nodes_path: str | Path = config.NODES_PATH) -> tuple[dict[str, int], int]:
    """Load gene symbol to node id mapping from nodes.csv."""
    nodes = pd.read_csv(nodes_path)
    required = {"gene_symbol", "node_id"}
    missing = required - set(nodes.columns)
    if missing:
        raise ValueError(f"nodes.csv missing columns: {sorted(missing)}")
    mapping = dict(zip(nodes["gene_symbol"], nodes["node_id"].astype(int)))
    return mapping, len(nodes)


def load_positive_edges(
    node_mapping: dict[str, int],
    labels_path: str | Path = config.LABELS_PATH,
) -> tuple[list[tuple[int, int]], set[int], set[int]]:
    """Load positive ligand-receptor edges from labels_lr.csv."""
    labels = pd.read_csv(labels_path)
    required = {"ligand", "receptor"}
    missing = required - set(labels.columns)
    if missing:
        raise ValueError(f"labels_lr.csv missing columns: {sorted(missing)}")

    edges: set[tuple[int, int]] = set()
    ligand_ids: set[int] = set()
    receptor_ids: set[int] = set()
    for row in labels.itertuples(index=False):
        ligand = getattr(row, "ligand")
        receptor = getattr(row, "receptor")
        if ligand not in node_mapping or receptor not in node_mapping:
            continue
        ligand_id = int(node_mapping[ligand])
        receptor_id = int(node_mapping[receptor])
        edges.add((ligand_id, receptor_id))
        ligand_ids.add(ligand_id)
        receptor_ids.add(receptor_id)

    if not edges:
        raise ValueError("No positive ligand-receptor edges were loaded")

    return sorted(edges), ligand_ids, receptor_ids


def negative_sample(
    positive_edges: list[tuple[int, int]],
    ligand_ids: set[int],
    receptor_ids: set[int],
    count: int,
    seed: int = config.RANDOM_SEED,
) -> list[tuple[int, int]]:
    """Sample unknown ligand-receptor pairs as negative examples."""
    rng = random.Random(seed)
    positives = set(positive_edges)
    max_negatives = len(ligand_ids) * len(receptor_ids) - len(positives)
    if count > max_negatives:
        raise ValueError(f"Requested {count} negatives, but only {max_negatives} are available")

    ligand_list = sorted(ligand_ids)
    receptor_list = sorted(receptor_ids)
    negatives: set[tuple[int, int]] = set()
    while len(negatives) < count:
        edge = (rng.choice(ligand_list), rng.choice(receptor_list))
        if edge not in positives:
            negatives.add(edge)

    return sorted(negatives)


def _split_samples(
    samples: list[tuple[int, int, int]],
    split_ratio: tuple[float, float, float],
) -> tuple[list[tuple[int, int, int]], list[tuple[int, int, int]], list[tuple[int, int, int]]]:
    total_ratio = sum(split_ratio)
    if abs(total_ratio - 1.0) > 1e-8:
        raise ValueError(f"split_ratio must sum to 1.0, got {total_ratio}")

    n_total = len(samples)
    n_train = int(n_total * split_ratio[0])
    n_val = int(n_total * split_ratio[1])
    train = samples[:n_train]
    val = samples[n_train : n_train + n_val]
    test = samples[n_train + n_val :]
    return train, val, test


def _edge_tensor(samples: list[tuple[int, int, int]]) -> tuple[torch.Tensor, torch.Tensor]:
    edges = [(src, dst) for src, dst, _ in samples]
    labels = [label for _, _, label in samples]
    if edges:
        edge_tensor = torch.tensor(edges, dtype=torch.long).t().contiguous()
        label_tensor = torch.tensor(labels, dtype=torch.float32)
    else:
        edge_tensor = torch.zeros((2, 0), dtype=torch.long)
        label_tensor = torch.zeros((0,), dtype=torch.float32)
    return edge_tensor, label_tensor


def build_message_graph(num_nodes: int, train_pos_edges: torch.Tensor) -> dgl.DGLGraph:
    """Build the directed message-passing graph from training positive edges."""
    if train_pos_edges.numel() == 0:
        raise ValueError("train_pos_edges is empty")
    src = train_pos_edges[0]
    dst = train_pos_edges[1]
    graph = dgl.graph(
        (torch.cat([src, dst]), torch.cat([dst, src])),
        num_nodes=num_nodes,
    )
    return dgl.add_self_loop(graph)


def build_dataset(
    nodes_path: str | Path = config.NODES_PATH,
    labels_path: str | Path = config.LABELS_PATH,
    neg_ratio: int = config.NEG_RATIO,
    split_ratio: tuple[float, float, float] = config.SPLIT_RATIO,
    seed: int = config.RANDOM_SEED,
) -> LinkPredictionDataset:
    """Build the minimal LR-GNN dataset from nodes and LR labels."""
    node_mapping, num_nodes = load_node_mapping(nodes_path)
    positive_edges, ligand_ids, receptor_ids = load_positive_edges(node_mapping, labels_path)
    negative_edges = negative_sample(
        positive_edges,
        ligand_ids,
        receptor_ids,
        count=len(positive_edges) * int(neg_ratio),
        seed=seed,
    )

    samples = [(src, dst, 1) for src, dst in positive_edges]
    samples.extend((src, dst, 0) for src, dst in negative_edges)
    rng = random.Random(seed)
    rng.shuffle(samples)

    train_samples, val_samples, test_samples = _split_samples(samples, split_ratio)
    train_edges, train_labels = _edge_tensor(train_samples)
    val_edges, val_labels = _edge_tensor(val_samples)
    test_edges, test_labels = _edge_tensor(test_samples)

    train_pos = [(src, dst, label) for src, dst, label in train_samples if label == 1]
    train_pos_edges, _ = _edge_tensor(train_pos)
    graph = build_message_graph(num_nodes, train_pos_edges)

    # This is the literal one-hot node feature matrix requested in the first design.
    node_features = torch.eye(num_nodes, dtype=torch.float32)

    return LinkPredictionDataset(
        graph=graph,
        node_features=node_features,
        train_edges=train_edges,
        train_labels=train_labels,
        val_edges=val_edges,
        val_labels=val_labels,
        test_edges=test_edges,
        test_labels=test_labels,
        train_pos_edges=train_pos_edges,
        node_mapping=node_mapping,
    )
