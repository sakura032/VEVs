"""供脚本与后端服务共用的 LR-GNN 前端演示数据构建工具。"""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .domain import Ligand, ProteinLigand, Receptor
from .gnn import GNNBindingPredictor


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CHECKPOINT_DIR = PROJECT_ROOT / "outputs" / "lr_gnn" / "checkpoints" / "gcn_v1"
DEFAULT_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "v1"
DEFAULT_GNN_DIR = DEFAULT_PROCESSED_DIR / "gnn_v1"
DEFAULT_OUTPUT_PATH = PROJECT_ROOT / "frontend" / "visualization" / "lr_gnn" / "demo.json"


@dataclass(frozen=True)
class DemoLigandSpec:
    ligand_id: str
    story: str


@dataclass(frozen=True)
class DemoReceptorSpec:
    receptor_id: str
    story: str


DEMO_LIGANDS = [
    DemoLigandSpec(
        ligand_id="lig_protein_a2m",
        story="Protein ligand example with strong curated evidence and a classic uptake receptor partner.",
    ),
    DemoLigandSpec(
        ligand_id="lig_protein_apoe",
        story="Protein ligand with multiple lipid-transport-related receptors, useful for high-score comparison.",
    ),
    DemoLigandSpec(
        ligand_id="lig_protein_sema3f",
        story="Protein ligand from the semaphorin family, convenient for demonstrating receptor specificity.",
    ),
    DemoLigandSpec(
        ligand_id="lig_nonprotein_acetylcholine_chat_chebi_15355",
        story="Non-protein ligand example that proves the pipeline is not limited to protein-only LR pairs.",
    ),
]

DEMO_RECEPTORS = [
    DemoReceptorSpec(
        receptor_id="rec_lrp1",
        story="High-frequency uptake receptor often used as a positive comparison target.",
    ),
    DemoReceptorSpec(
        receptor_id="rec_ldlr",
        story="A classical lipid uptake receptor that pairs well with APOE for demonstration.",
    ),
    DemoReceptorSpec(
        receptor_id="rec_trem2",
        story="Immune-related receptor that helps show cross-context protein pair scoring.",
    ),
    DemoReceptorSpec(
        receptor_id="rec_nrp1",
        story="Semaphorin co-receptor useful for a known-positive contrast with SEMA3F.",
    ),
    DemoReceptorSpec(
        receptor_id="rec_plxna3",
        story="Semaphorin receptor that produces another recognizable known-positive pair.",
    ),
    DemoReceptorSpec(
        receptor_id="rec_chrm1",
        story="A muscarinic receptor that provides an intuitive non-protein example with acetylcholine.",
    ),
]

FEATURED_PAIR_ORDER: list[tuple[str, str]] = [
    ("lig_protein_a2m", "rec_lrp1"),
    ("lig_protein_apoe", "rec_ldlr"),
    ("lig_protein_apoe", "rec_trem2"),
    ("lig_protein_sema3f", "rec_nrp1"),
    ("lig_protein_sema3f", "rec_plxna3"),
    ("lig_nonprotein_acetylcholine_chat_chebi_15355", "rec_chrm1"),
]

FEATURED_PAIR_NOTES: dict[tuple[str, str], str] = {
    ("lig_protein_a2m", "rec_lrp1"): "已知阳性配对，同时具备 ConnectomeDB 与 legacy labels 的整理证据。",
    ("lig_protein_apoe", "rec_ldlr"): "已知阳性配对，适合解释类脂运输相关的经典结合关系。",
    ("lig_protein_apoe", "rec_trem2"): "已知阳性配对，可补充免疫受体场景下的展示案例。",
    ("lig_protein_sema3f", "rec_nrp1"): "已知阳性配对，适合说明 semaphorin 家族的受体特异性。",
    ("lig_protein_sema3f", "rec_plxna3"): "已知阳性配对，可与同一配体的 NRP1 案例形成对照。",
    ("lig_nonprotein_acetylcholine_chat_chebi_15355", "rec_chrm1"): "来自 CellPhoneDB 的已知非蛋白阳性配对，可展示流程并不限于蛋白配体。",
}


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def index_rows(rows: list[dict[str, str]], key: str) -> dict[str, dict[str, str]]:
    return {row[key]: row for row in rows}


def parse_pmids(value: str) -> list[str]:
    if not value:
        return []
    return [token for token in value.split(";") if token]


def resolve_row_label(row: dict[str, str], *, id_key: str) -> str:
    return row.get("gene_symbol") or row.get("name") or row[id_key]


def build_ligand_model(row: dict[str, str]) -> Ligand:
    label = resolve_row_label(row, id_key="ligand_id")
    if row.get("ligand_type") == "protein":
        return ProteinLigand(
            ligand_id=row["ligand_id"],
            name=label,
            gene_symbol=row.get("gene_symbol") or None,
        )
    return Ligand(
        ligand_id=row["ligand_id"],
        name=label,
    )


def build_receptor_model(row: dict[str, str]) -> Receptor:
    label = resolve_row_label(row, id_key="receptor_id")
    return Receptor(
        receptor_id=row["receptor_id"],
        gene_symbol=row.get("gene_symbol") or label,
        name=label,
    )


def build_ligand_payload(row: dict[str, str], story: str) -> dict[str, Any]:
    pmids = parse_pmids(row.get("pmid", ""))
    return {
        "ligand_id": row["ligand_id"],
        "label": resolve_row_label(row, id_key="ligand_id"),
        "ligand_type": row.get("ligand_type", ""),
        "source_db": row.get("source_db", ""),
        "gene_symbol": row.get("gene_symbol", ""),
        "proxy_gene_symbol": row.get("proxy_gene_symbol", ""),
        "chebi_id": row.get("chebi_id", ""),
        "molecule_class": row.get("molecule_class", ""),
        "pmid_count": len(pmids),
        "pmid_preview": pmids[:3],
        "story": story,
    }


def build_receptor_payload(row: dict[str, str], story: str) -> dict[str, Any]:
    return {
        "receptor_id": row["receptor_id"],
        "label": resolve_row_label(row, id_key="receptor_id"),
        "gene_symbol": row.get("gene_symbol", ""),
        "story": story,
    }


def describe_pair(ligand_id: str, receptor_id: str, is_known_pair: bool) -> str:
    note = FEATURED_PAIR_NOTES.get((ligand_id, receptor_id))
    if note:
        return note
    if is_known_pair:
        return "该配对已存在于整理后的阳性 LR 表中，可作为模型训练与展示样例。"
    return "该配对不在当前整理的阳性 LR 表中，适合在演示中作为对照探索样例。"


def load_demo_source_tables(
    *,
    checkpoint_dir: Path,
    processed_dir: Path,
    gnn_dir: Path,
) -> dict[str, Any]:
    return {
        "summary": read_json(checkpoint_dir / "summary.json"),
        "history": read_json(checkpoint_dir / "history.json"),
        "config": read_json(checkpoint_dir / "config.json"),
        "build_summary": read_json(processed_dir / "build_summary.json"),
        "dataset_summary": read_json(gnn_dir / "dataset_summary.json"),
        "ligand_rows": read_csv_rows(processed_dir / "ligands.csv"),
        "receptor_rows": read_csv_rows(processed_dir / "receptors.csv"),
        "edge_rows": read_csv_rows(gnn_dir / "lr_edges.csv"),
    }


def select_demo_entities(
    rows_by_id: dict[str, dict[str, str]],
    specs: list[DemoLigandSpec] | list[DemoReceptorSpec],
    *,
    id_key: str,
    kind_label: str,
    payload_builder,
    model_builder,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    payloads = []
    models = {}

    for spec in specs:
        row = rows_by_id.get(getattr(spec, id_key))
        if row is None:
            raise KeyError(f"结构化表中缺少演示{kind_label}：{getattr(spec, id_key)}")
        payloads.append(payload_builder(row, spec.story))
        models[getattr(spec, id_key)] = model_builder(row)

    return payloads, models


def build_pair_payloads(
    *,
    ligands: list[dict[str, Any]],
    receptors: list[dict[str, Any]],
    positive_pairs: set[tuple[str, str]],
    ligand_models: dict[str, Ligand],
    receptor_models: dict[str, Receptor],
    predictor: GNNBindingPredictor,
) -> list[dict[str, Any]]:
    featured_rank = {pair: index for index, pair in enumerate(FEATURED_PAIR_ORDER)}
    pair_payloads = []

    for ligand in ligands:
        for receptor in receptors:
            ligand_id = ligand["ligand_id"]
            receptor_id = receptor["receptor_id"]
            is_known_pair = (ligand_id, receptor_id) in positive_pairs
            score = predictor.pair_binding_prob(
                ligand_models[ligand_id],
                receptor_models[receptor_id],
            )
            pair_payloads.append(
                {
                    "pair_key": f"{ligand_id}__{receptor_id}",
                    "ligand_id": ligand_id,
                    "receptor_id": receptor_id,
                    "ligand_label": ligand["label"],
                    "receptor_label": receptor["label"],
                    "ligand_type": ligand["ligand_type"],
                    "score": round(float(score), 6),
                    "is_known_pair": is_known_pair,
                    "note": describe_pair(ligand_id, receptor_id, is_known_pair),
                    "video_rank": featured_rank.get((ligand_id, receptor_id), 999),
                }
            )

    return pair_payloads


def build_overview_payload(
    *,
    summary: dict[str, Any],
    dataset_summary: dict[str, Any],
    build_summary: dict[str, Any],
) -> dict[str, Any]:
    return {
        "ligand_nodes": int(summary["graph"]["ligand_nodes"]),
        "receptor_nodes": int(summary["graph"]["receptor_nodes"]),
        "train_positive_edges": int(summary["graph"]["train_positive_edges"]),
        "total_edges": int(dataset_summary["edge_table"]["total"]),
        "protein_edges": int(dataset_summary["edge_table"]["by_ligand_type"]["protein"]),
        "non_protein_edges": int(dataset_summary["edge_table"]["by_ligand_type"]["non_protein"]),
        "cell_types": int(build_summary["processed"]["cell_types"]["total"]),
        "cell_receptors": int(build_summary["processed"]["cell_receptors"]["total"]),
        "best_epoch": int(summary["best_epoch"]),
        "best_val_auc": float(summary["best_val_auc"]),
        "best_val_ap": float(summary["best_val_ap"]),
        "best_test_auc": float(summary["best_checkpoint_metrics"]["test"]["auc"]),
        "best_test_ap": float(summary["best_checkpoint_metrics"]["test"]["ap"]),
    }


def build_demo_payload(
    checkpoint_dir: Path = DEFAULT_CHECKPOINT_DIR,
    processed_dir: Path = DEFAULT_PROCESSED_DIR,
    gnn_dir: Path = DEFAULT_GNN_DIR,
) -> dict[str, Any]:
    source_tables = load_demo_source_tables(
        checkpoint_dir=checkpoint_dir,
        processed_dir=processed_dir,
        gnn_dir=gnn_dir,
    )
    summary = source_tables["summary"]
    history = source_tables["history"]
    config = source_tables["config"]
    build_summary = source_tables["build_summary"]
    dataset_summary = source_tables["dataset_summary"]

    ligands_by_id = index_rows(source_tables["ligand_rows"], "ligand_id")
    receptors_by_id = index_rows(source_tables["receptor_rows"], "receptor_id")
    positive_pairs = {
        (row["ligand_id"], row["receptor_id"])
        for row in source_tables["edge_rows"]
    }

    predictor = GNNBindingPredictor(checkpoint_dir)

    selected_ligands, ligand_models = select_demo_entities(
        ligands_by_id,
        DEMO_LIGANDS,
        id_key="ligand_id",
        kind_label="配体",
        payload_builder=build_ligand_payload,
        model_builder=build_ligand_model,
    )
    selected_receptors, receptor_models = select_demo_entities(
        receptors_by_id,
        DEMO_RECEPTORS,
        id_key="receptor_id",
        kind_label="受体",
        payload_builder=build_receptor_payload,
        model_builder=build_receptor_model,
    )
    pair_payloads = build_pair_payloads(
        ligands=selected_ligands,
        receptors=selected_receptors,
        positive_pairs=positive_pairs,
        ligand_models=ligand_models,
        receptor_models=receptor_models,
        predictor=predictor,
    )

    featured_pairs = sorted(
        pair_payloads,
        key=lambda item: (
            item["video_rank"],
            0 if item["is_known_pair"] else 1,
            -item["score"],
            item["ligand_label"],
            item["receptor_label"],
        ),
    )[:8]

    return {
        "meta": {
            "title": "LR-GNN 训练与预测演示",
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "checkpoint_dir": str(checkpoint_dir),
            "processed_dir": str(processed_dir),
            "gnn_dir": str(gnn_dir),
        },
        "pipeline": [
            "原始 LR 数据源",
            "processed/v1 结构化表",
            "gnn_v1 节点与边表",
            "异构图模型检查点",
            "前端可直接使用的演示载荷",
        ],
        "overview": build_overview_payload(
            summary=summary,
            dataset_summary=dataset_summary,
            build_summary=build_summary,
        ),
        "training": {
            "config": summary["training_config"],
            "model": config,
            "split_summary": summary["split_summary"],
            "best_checkpoint_metrics": summary["best_checkpoint_metrics"],
            "last_epoch_metrics": summary["last_epoch_metrics"],
            "history": history["history"],
        },
        "data_summary": {
            "processed": build_summary["processed"],
            "gnn": dataset_summary,
        },
        "prediction_demo": {
            "default_pair": {
                "ligand_id": FEATURED_PAIR_ORDER[0][0],
                "receptor_id": FEATURED_PAIR_ORDER[0][1],
            },
            "ligands": selected_ligands,
            "receptors": selected_receptors,
            "pairs": pair_payloads,
            "featured_pairs": featured_pairs,
        },
    }


def export_demo_bundle(
    output_path: Path = DEFAULT_OUTPUT_PATH,
    checkpoint_dir: Path = DEFAULT_CHECKPOINT_DIR,
    processed_dir: Path = DEFAULT_PROCESSED_DIR,
    gnn_dir: Path = DEFAULT_GNN_DIR,
) -> Path:
    payload = build_demo_payload(
        checkpoint_dir=checkpoint_dir,
        processed_dir=processed_dir,
        gnn_dir=gnn_dir,
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    write_json(output_path, payload)
    return output_path
