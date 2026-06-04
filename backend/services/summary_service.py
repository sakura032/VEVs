"""项目摘要服务层工具。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ..schemas.responses import read_json_file
from .vesicle_service import get_vesicle_catalog


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_BUILD_SUMMARY_PATH = PROJECT_ROOT / "data" / "processed" / "v1" / "build_summary.json"
DEFAULT_GNN_DATASET_SUMMARY_PATH = (
    PROJECT_ROOT / "data" / "processed" / "v1" / "gnn_v1" / "dataset_summary.json"
)
DEFAULT_CHECKPOINT_SUMMARY_PATH = (
    PROJECT_ROOT / "outputs" / "lr_gnn" / "checkpoints" / "gcn_v1" / "summary.json"
)


def get_project_summary(
    *,
    build_summary_path: Path = DEFAULT_BUILD_SUMMARY_PATH,
    gnn_dataset_summary_path: Path = DEFAULT_GNN_DATASET_SUMMARY_PATH,
    checkpoint_summary_path: Path = DEFAULT_CHECKPOINT_SUMMARY_PATH,
) -> dict[str, Any]:
    build_summary = read_json_file(build_summary_path)
    dataset_summary = read_json_file(gnn_dataset_summary_path)
    checkpoint_summary = read_json_file(checkpoint_summary_path)
    vesicle_catalog = get_vesicle_catalog()

    processed = build_summary.get("processed", {})
    graph = checkpoint_summary.get("graph", {})
    edge_table = dataset_summary.get("edge_table", {})
    by_type = edge_table.get("by_ligand_type", {})

    return {
        "pipeline": {
            "raw_sources": True,
            "processed_tables": True,
            "gnn_training": True,
            "vesicle_visualization": vesicle_catalog["dataset_count"] > 0,
        },
        "lr_gnn": {
            "ligand_nodes": int(graph.get("ligand_nodes", 0)),
            "receptor_nodes": int(graph.get("receptor_nodes", 0)),
            "train_positive_edges": int(graph.get("train_positive_edges", 0)),
            "total_edges": int(edge_table.get("total", 0)),
            "protein_edges": int(by_type.get("protein", 0)),
            "non_protein_edges": int(by_type.get("non_protein", 0)),
            "cell_types": int(processed.get("cell_types", {}).get("total", 0)),
            "cell_receptors": int(processed.get("cell_receptors", {}).get("total", 0)),
            "best_epoch": int(checkpoint_summary.get("best_epoch", 0)),
            "best_val_auc": float(checkpoint_summary.get("best_val_auc", 0.0)),
            "best_val_ap": float(checkpoint_summary.get("best_val_ap", 0.0)),
            "best_test_auc": float(
                checkpoint_summary.get("best_checkpoint_metrics", {}).get("test", {}).get("auc", 0.0)
            ),
            "best_test_ap": float(
                checkpoint_summary.get("best_checkpoint_metrics", {}).get("test", {}).get("ap", 0.0)
            ),
        },
        "vesicle": {
            "dataset_count": vesicle_catalog["dataset_count"],
            "datasets": vesicle_catalog["datasets"],
        },
        "sources": {
            "build_summary": str(build_summary_path),
            "gnn_dataset_summary": str(gnn_dataset_summary_path),
            "checkpoint_summary": str(checkpoint_summary_path),
            "vesicle_catalog": vesicle_catalog["source"],
        },
    }
