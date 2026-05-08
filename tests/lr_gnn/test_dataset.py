from pathlib import Path

from src.lr_gnn.data import build_gnn_tables
from src.lr_gnn.gnn import build_dataset

from .conftest import write_minimal_processed_tables


def test_build_dataset_from_heterograph_tables(tmp_path: Path) -> None:
    processed = tmp_path / "processed"
    output = tmp_path / "gnn_v1"
    write_minimal_processed_tables(processed)

    build_gnn_tables(processed_dir=processed, output_dir=output)
    dataset = build_dataset(
        ligand_nodes_path=output / "ligand_nodes.csv",
        receptor_nodes_path=output / "receptor_nodes.csv",
        edges_path=output / "lr_edges.csv",
        neg_ratio=0,
        split_ratio=(0.6, 0.2, 0.2),
        seed=3,
    )

    assert set(dataset.graph.ntypes) == {"ligand", "receptor"}
    assert dataset.graph.num_nodes("ligand") == 3
    assert dataset.graph.num_nodes("receptor") == 3
    assert dataset.graph.num_edges(("ligand", "binds", "receptor")) == dataset.train_pos_edges.shape[1]
    assert dataset.node_features["ligand"].shape[0] == 3
    assert dataset.node_features["receptor"].shape[0] == 3
    assert dataset.node_features["ligand"].shape[1] == len(dataset.feature_schema["ligand"])
    assert dataset.node_features["receptor"].shape[1] == len(dataset.feature_schema["receptor"])
    assert dataset.node_features["ligand"].shape != (dataset.graph.num_nodes("ligand"), dataset.graph.num_nodes("ligand"))
    assert dataset.node_features["receptor"].shape != (
        dataset.graph.num_nodes("receptor"),
        dataset.graph.num_nodes("receptor"),
    )
    assert dataset.train_pos_edges.shape[0] == 2
    assert set(dataset.split_summary) == {"train", "val", "test"}
