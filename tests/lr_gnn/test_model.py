from pathlib import Path

from src.lr_gnn.data import build_gnn_tables
from src.lr_gnn.gnn import LinkPredictorGCN, build_dataset, evaluate

from .conftest import write_minimal_processed_tables


def test_hetero_gcn_forward_and_evaluate_smoke(tmp_path: Path) -> None:
    processed = tmp_path / "processed"
    output = tmp_path / "gnn_v1"
    write_minimal_processed_tables(processed)

    build_gnn_tables(processed_dir=processed, output_dir=output)
    dataset = build_dataset(
        ligand_nodes_path=output / "ligand_nodes.csv",
        receptor_nodes_path=output / "receptor_nodes.csv",
        edges_path=output / "lr_edges.csv",
        neg_ratio=1,
        split_ratio=(0.6, 0.2, 0.2),
        seed=11,
    )
    model = LinkPredictorGCN(
        input_dims={ntype: features.shape[1] for ntype, features in dataset.node_features.items()},
        hidden_dim=8,
        num_layers=2,
        dropout=0.0,
    )

    embeddings = model(dataset.graph, dataset.node_features)
    sample_edges = dataset.train_edges[:, : min(4, dataset.train_edges.shape[1])]
    probabilities = model.decode(embeddings, sample_edges).detach()
    metrics = evaluate(model, dataset, "val")

    assert embeddings["ligand"].shape == (dataset.graph.num_nodes("ligand"), 8)
    assert embeddings["receptor"].shape == (dataset.graph.num_nodes("receptor"), 8)
    assert probabilities.shape == (sample_edges.shape[1],)
    assert 0.0 <= float(probabilities.min())
    assert float(probabilities.max()) <= 1.0
    assert "auc" in metrics
    assert "ap" in metrics
