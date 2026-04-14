from pathlib import Path

from src.lr_gnn.dataset import build_dataset
from src.lr_gnn.model import LinkPredictorGCN
from src.lr_gnn.train import evaluate


def test_gcn_forward_and_evaluate_smoke() -> None:
    dataset = build_dataset(
        nodes_path=Path("data/lr_gnn/gnn_data/nodes.csv"),
        labels_path=Path("data/lr_gnn/gnn_data/labels_lr.csv"),
        seed=11,
    )
    model = LinkPredictorGCN(
        input_dim=dataset.node_features.shape[1],
        hidden_dim=8,
        num_layers=2,
        dropout=0.0,
    )

    embeddings = model(dataset.graph, dataset.node_features)
    probabilities = model.decode(embeddings, dataset.train_edges[:, :4]).detach()
    metrics = evaluate(model, dataset, "val")

    assert embeddings.shape == (dataset.node_features.shape[0], 8)
    assert probabilities.shape == (4,)
    assert 0.0 <= float(probabilities.min())
    assert float(probabilities.max()) <= 1.0
    assert "auc" in metrics
    assert "ap" in metrics
