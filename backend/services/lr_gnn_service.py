"""LR-GNN 演示与预测服务层工具。"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from ..schemas.responses import read_json_file
from src.lr_gnn.demo import (
    DEFAULT_CHECKPOINT_DIR,
    DEFAULT_GNN_DIR,
    DEFAULT_OUTPUT_PATH,
    DEFAULT_PROCESSED_DIR,
    build_demo_payload,
    build_ligand_model,
    build_receptor_model,
    index_rows,
    read_csv_rows,
    resolve_row_label,
)
from src.lr_gnn.domain import Ligand, ProteinLigand, Receptor
from src.lr_gnn.gnn import GNNBindingPredictor


@lru_cache(maxsize=4)
def _cached_predictor(checkpoint_dir: str) -> GNNBindingPredictor:
    return GNNBindingPredictor(checkpoint_dir)


@lru_cache(maxsize=4)
def _cached_processed_tables(processed_dir: str) -> tuple[dict[str, dict[str, str]], dict[str, dict[str, str]]]:
    processed_root = Path(processed_dir)
    ligands_by_id = index_rows(read_csv_rows(processed_root / "ligands.csv"), "ligand_id")
    receptors_by_id = index_rows(read_csv_rows(processed_root / "receptors.csv"), "receptor_id")
    return ligands_by_id, receptors_by_id


def _build_fallback_ligand(ligand_id: str, ligand_gene_symbol: str) -> Ligand:
    if ligand_gene_symbol:
        return ProteinLigand(
            ligand_id=ligand_id,
            name=ligand_gene_symbol,
            gene_symbol=ligand_gene_symbol,
        )
    return Ligand(ligand_id=ligand_id, name=ligand_id)


def _build_fallback_receptor(receptor_id: str, receptor_gene_symbol: str) -> Receptor:
    label = receptor_gene_symbol or receptor_id
    return Receptor(
        receptor_id=receptor_id,
        gene_symbol=label,
        name=label,
    )


def get_demo_payload(
    *,
    output_path: Path = DEFAULT_OUTPUT_PATH,
    checkpoint_dir: Path = DEFAULT_CHECKPOINT_DIR,
    processed_dir: Path = DEFAULT_PROCESSED_DIR,
    gnn_dir: Path = DEFAULT_GNN_DIR,
) -> dict[str, Any]:
    if output_path.exists():
        return read_json_file(output_path)
    return build_demo_payload(
        checkpoint_dir=checkpoint_dir,
        processed_dir=processed_dir,
        gnn_dir=gnn_dir,
    )


def predict_pair(
    *,
    ligand_id: str,
    receptor_id: str,
    ligand_gene_symbol: str = "",
    receptor_gene_symbol: str = "",
    checkpoint_dir: Path = DEFAULT_CHECKPOINT_DIR,
    processed_dir: Path = DEFAULT_PROCESSED_DIR,
) -> dict[str, Any]:
    if not ligand_id:
        raise ValueError("ligand_id 不能为空")
    if not receptor_id:
        raise ValueError("receptor_id 不能为空")

    ligands_by_id, receptors_by_id = _cached_processed_tables(str(processed_dir))
    ligand_row = ligands_by_id.get(ligand_id)
    receptor_row = receptors_by_id.get(receptor_id)
    ligand = build_ligand_model(ligand_row) if ligand_row is not None else _build_fallback_ligand(
        ligand_id,
        ligand_gene_symbol,
    )
    receptor = (
        build_receptor_model(receptor_row)
        if receptor_row is not None
        else _build_fallback_receptor(receptor_id, receptor_gene_symbol)
    )

    predictor = _cached_predictor(str(checkpoint_dir))
    score = predictor.pair_binding_prob(ligand, receptor)

    return {
        "ligand_id": ligand_id,
        "receptor_id": receptor_id,
        "ligand_gene_symbol": ligand_gene_symbol or getattr(ligand, "gene_symbol", "") or (
            resolve_row_label(ligand_row, id_key="ligand_id") if ligand_row is not None else ""
        ),
        "receptor_gene_symbol": receptor_gene_symbol or receptor.gene_symbol,
        "score": round(float(score), 6),
        "checkpoint_dir": str(checkpoint_dir),
        "known_ligand": ligand_row is not None,
        "known_receptor": receptor_row is not None,
    }
