"""Training loop for the first ligand-receptor GNN."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import torch
from torch import nn

from . import config
from .dataset import LinkPredictionDataset, build_dataset
from .metrics import average_precision, binary_auc
from .model import LinkPredictorGCN


@torch.no_grad()
def evaluate(model: LinkPredictorGCN, dataset: LinkPredictionDataset, split: str = "test") -> dict[str, float]:
    """Evaluate AUC and AP on a named split."""
    model.eval()
    embeddings = model(dataset.graph, dataset.node_features)
    edges = getattr(dataset, f"{split}_edges")
    labels = getattr(dataset, f"{split}_labels")
    pred = model.decode(embeddings, edges)
    y_true = labels.cpu().numpy()
    y_score = pred.cpu().numpy()
    return {
        "auc": binary_auc(y_true, y_score),
        "ap": average_precision(y_true, y_score),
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
    """Save model weights and the graph metadata needed for inference."""
    checkpoint_path = Path(checkpoint_dir)
    checkpoint_path.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), checkpoint_path / "model.pt")
    torch.save(dataset.train_pos_edges, checkpoint_path / "train_pos_edges.pt")
    (checkpoint_path / "node_mapping.json").write_text(
        json.dumps(dataset.node_mapping, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (checkpoint_path / "config.json").write_text(
        json.dumps(
            {
                "num_nodes": dataset.node_features.shape[0],
                "input_dim": dataset.node_features.shape[1],
                "hidden_dim": hidden_dim,
                "num_layers": num_layers,
                "dropout": dropout,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def train_model(
    *,
    nodes_path: str | Path = config.NODES_PATH,
    labels_path: str | Path = config.LABELS_PATH,
    checkpoint_dir: str | Path = config.CHECKPOINT_DIR,
    epochs: int = config.EPOCHS,
    hidden_dim: int = config.HIDDEN_DIM,
    num_layers: int = config.NUM_LAYERS,
    dropout: float = config.DROPOUT,
    learning_rate: float = config.LEARNING_RATE,
    weight_decay: float = config.WEIGHT_DECAY,
    seed: int = config.RANDOM_SEED,
    eval_every: int = config.EVAL_EVERY,
) -> tuple[LinkPredictorGCN, LinkPredictionDataset]:
    """Train a DGL GCN link predictor."""
    torch.manual_seed(seed)
    dataset = build_dataset(nodes_path=nodes_path, labels_path=labels_path, seed=seed)
    model = LinkPredictorGCN(
        input_dim=dataset.node_features.shape[1],
        hidden_dim=hidden_dim,
        num_layers=num_layers,
        dropout=dropout,
    )
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate, weight_decay=weight_decay)
    criterion = nn.BCELoss()

    best_val_auc = float("-inf")
    for epoch in range(1, int(epochs) + 1):
        model.train()
        embeddings = model(dataset.graph, dataset.node_features)
        pred = model.decode(embeddings, dataset.train_edges)
        loss = criterion(pred, dataset.train_labels)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        if epoch == 1 or epoch % int(eval_every) == 0 or epoch == int(epochs):
            val_metrics = evaluate(model, dataset, "val")
            print(
                f"epoch={epoch:03d} loss={loss.item():.4f} "
                f"val_auc={val_metrics['auc']:.4f} val_ap={val_metrics['ap']:.4f}"
            )
            if val_metrics["auc"] > best_val_auc:
                best_val_auc = val_metrics["auc"]
                save_checkpoint(
                    model,
                    dataset,
                    checkpoint_dir,
                    hidden_dim=hidden_dim,
                    num_layers=num_layers,
                    dropout=dropout,
                )

    for split in ("train", "val", "test"):
        metrics = evaluate(model, dataset, split)
        print(f"{split}: auc={metrics['auc']:.4f} ap={metrics['ap']:.4f}")

    return model, dataset


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Train the first ligand-receptor GCN link predictor.")
    parser.add_argument("--nodes-path", default=str(config.NODES_PATH))
    parser.add_argument("--labels-path", default=str(config.LABELS_PATH))
    parser.add_argument("--checkpoint-dir", default=str(config.CHECKPOINT_DIR))
    parser.add_argument("--epochs", type=int, default=config.EPOCHS)
    parser.add_argument("--hidden-dim", type=int, default=config.HIDDEN_DIM)
    parser.add_argument("--num-layers", type=int, default=config.NUM_LAYERS)
    parser.add_argument("--dropout", type=float, default=config.DROPOUT)
    parser.add_argument("--learning-rate", type=float, default=config.LEARNING_RATE)
    parser.add_argument("--weight-decay", type=float, default=config.WEIGHT_DECAY)
    parser.add_argument("--seed", type=int, default=config.RANDOM_SEED)
    parser.add_argument("--eval-every", type=int, default=config.EVAL_EVERY)
    return parser


def main() -> None:
    args = build_arg_parser().parse_args()
    train_model(
        nodes_path=args.nodes_path,
        labels_path=args.labels_path,
        checkpoint_dir=args.checkpoint_dir,
        epochs=args.epochs,
        hidden_dim=args.hidden_dim,
        num_layers=args.num_layers,
        dropout=args.dropout,
        learning_rate=args.learning_rate,
        weight_decay=args.weight_decay,
        seed=args.seed,
        eval_every=args.eval_every,
    )


if __name__ == "__main__":
    main()
