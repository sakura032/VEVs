from pathlib import Path

from src.lr_gnn.dataset import build_dataset


def test_build_dataset_from_migrated_lr_tables() -> None:
    dataset = build_dataset(
        nodes_path=Path("data/lr_gnn/gnn_data/nodes.csv"),
        labels_path=Path("data/lr_gnn/gnn_data/labels_lr.csv"),
        seed=7,
    )

    assert dataset.graph.num_nodes() == dataset.node_features.shape[0]
    assert dataset.node_features.shape[0] == dataset.node_features.shape[1]
    assert dataset.train_edges.shape[0] == 2
    assert dataset.val_edges.shape[0] == 2
    assert dataset.test_edges.shape[0] == 2
    assert len(dataset.node_mapping) == dataset.node_features.shape[0]
