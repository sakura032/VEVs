"""Inference interface for trained ligand-receptor GNN checkpoints."""

from __future__ import annotations

import json
from pathlib import Path

import torch

from . import config
from .dataset import build_message_graph
from .domain import ProteinLigand, Receptor, TargetCell, Vesicle
from .model import LinkPredictorGCN


class GNNBindingPredictor:
    """Load a trained GCN and predict ligand-receptor binding probabilities."""

    def __init__(self, checkpoint_dir: str | Path = config.CHECKPOINT_DIR) -> None:
        checkpoint_path = Path(checkpoint_dir)
        model_config = json.loads((checkpoint_path / "config.json").read_text(encoding="utf-8"))
        self.node_mapping: dict[str, int] = json.loads(
            (checkpoint_path / "node_mapping.json").read_text(encoding="utf-8")
        )
        train_pos_edges = torch.load(checkpoint_path / "train_pos_edges.pt", weights_only=True)
        self.graph = build_message_graph(model_config["num_nodes"], train_pos_edges)
        self.node_features = torch.eye(model_config["num_nodes"], dtype=torch.float32)
        self.model = LinkPredictorGCN(
            input_dim=model_config["input_dim"],
            hidden_dim=model_config["hidden_dim"],
            num_layers=model_config["num_layers"],
            dropout=model_config["dropout"],
        )
        self.model.load_state_dict(torch.load(checkpoint_path / "model.pt", weights_only=True))
        self.model.eval()
        with torch.no_grad():
            self.embeddings = self.model(self.graph, self.node_features)

    def pair_binding_prob(self, ligand: ProteinLigand, receptor: Receptor) -> float:
        """Predict binding probability for one ligand-receptor pair."""
        if ligand.gene_symbol not in self.node_mapping:
            return 0.0
        if receptor.gene_symbol not in self.node_mapping:
            return 0.0
        edge = torch.tensor(
            [[self.node_mapping[ligand.gene_symbol]], [self.node_mapping[receptor.gene_symbol]]],
            dtype=torch.long,
        )
        with torch.no_grad():
            return float(self.model.decode(self.embeddings, edge).item())

    def binding_probability(self, vesicle: Vesicle, cell: TargetCell) -> float:
        """Aggregate all pair probabilities as P(at least one pair binds)."""
        prob_none = 1.0
        for ligand in vesicle.ligands:
            if not isinstance(ligand, ProteinLigand):
                continue
            for receptor in cell.receptors:
                prob_none *= 1.0 - self.pair_binding_prob(ligand, receptor)
        return 1.0 - prob_none
