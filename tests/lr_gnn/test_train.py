import json
from pathlib import Path

from src.lr_gnn.data import build_gnn_tables
from src.lr_gnn.gnn import GNNBindingPredictor, train_model

from .conftest import write_minimal_processed_tables


def test_train_writes_checkpoint_history_and_summary(tmp_path: Path) -> None:
    processed = tmp_path / "processed"
    output = tmp_path / "gnn_v1"
    checkpoint_dir = tmp_path / "checkpoints"
    write_minimal_processed_tables(processed)
    build_gnn_tables(processed_dir=processed, output_dir=output)

    train_model(
        ligand_nodes_path=output / "ligand_nodes.csv",
        receptor_nodes_path=output / "receptor_nodes.csv",
        edges_path=output / "lr_edges.csv",
        checkpoint_dir=checkpoint_dir,
        epochs=2,
        hidden_dim=8,
        num_layers=2,
        dropout=0.1,
        eval_every=1,
        neg_ratio=1,
        seed=7,
    )

    history = json.loads((checkpoint_dir / "history.json").read_text(encoding="utf-8"))
    summary = json.loads((checkpoint_dir / "summary.json").read_text(encoding="utf-8"))
    config = json.loads((checkpoint_dir / "config.json").read_text(encoding="utf-8"))

    assert (checkpoint_dir / "model.pt").exists()
    assert (checkpoint_dir / "train_pos_edges.pt").exists()
    assert (checkpoint_dir / "node_features.pt").exists()
    assert "history" in history
    assert len(history["history"]) >= 1
    assert "best_epoch" in summary
    assert "last_epoch_metrics" in summary
    assert "best_checkpoint_metrics" in summary
    assert "split_summary" in summary
    assert config["input_dims"]["ligand"] > 0
    assert config["input_dims"]["receptor"] > 0

    predictor = GNNBindingPredictor(checkpoint_dir)
    probability = predictor.pair_binding_prob(
        ligand=type("Lig", (), {"ligand_id": "lig_protein_a2m", "name": "A2M"})(),
        receptor=type("Rec", (), {"receptor_id": "rec_lrp1", "gene_symbol": "LRP1", "name": "LRP1"})(),
    )
    assert 0.0 <= probability <= 1.0
