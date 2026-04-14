"""DGL GCN encoder and dot-product decoder for LR link prediction."""

from __future__ import annotations

import os

os.environ.setdefault("DGLBACKEND", "pytorch")

import dgl
import torch
from dgl.nn import GraphConv
from torch import nn
from torch.nn import functional as F

from . import config


class LinkPredictorGCN(nn.Module):
    """Two-layer GCN link predictor for ligand-receptor pairs."""

    def __init__(
        self,
        input_dim: int,
        hidden_dim: int = config.HIDDEN_DIM,
        num_layers: int = config.NUM_LAYERS,
        dropout: float = config.DROPOUT,
    ) -> None:
        super().__init__()
        if num_layers < 1:
            raise ValueError("num_layers must be at least 1")

        self.dropout = float(dropout)
        self.layers = nn.ModuleList()
        self.layers.append(GraphConv(input_dim, hidden_dim, allow_zero_in_degree=True))
        for _ in range(num_layers - 1):
            self.layers.append(GraphConv(hidden_dim, hidden_dim, allow_zero_in_degree=True))

    def encode(self, graph: dgl.DGLGraph, node_features: torch.Tensor) -> torch.Tensor:
        """Run GCN message passing and return node embeddings."""
        hidden = node_features
        for index, layer in enumerate(self.layers):
            hidden = layer(graph, hidden)
            if index < len(self.layers) - 1:
                hidden = F.relu(hidden)
                hidden = F.dropout(hidden, p=self.dropout, training=self.training)
        return hidden

    @staticmethod
    def decode(embeddings: torch.Tensor, edge_index: torch.Tensor) -> torch.Tensor:
        """Decode LR edge probabilities with dot product plus sigmoid."""
        src = embeddings[edge_index[0]]
        dst = embeddings[edge_index[1]]
        return torch.sigmoid(torch.sum(src * dst, dim=1))

    def forward(self, graph: dgl.DGLGraph, node_features: torch.Tensor) -> torch.Tensor:
        return self.encode(graph, node_features)
