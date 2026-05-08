"""Direct raw-to-processed and processed-to-GNN data pipeline for LR-GNN."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import unquote


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_RAW_DIR = PROJECT_ROOT / "data" / "raw"
DEFAULT_LR_SOURCE_DIR = DEFAULT_RAW_DIR / "lr_sources"
DEFAULT_CONNECTOME_PATH = DEFAULT_LR_SOURCE_DIR / "ConnectomeDB2025_human.csv"
DEFAULT_OLD_LABELS_PATH = DEFAULT_LR_SOURCE_DIR / "legacy_labels_lr.csv"
DEFAULT_CELLPHONEDB_DIR = DEFAULT_LR_SOURCE_DIR / "cellphonedb"
DEFAULT_PROCESSED_DIR = PROJECT_ROOT / "data" / "processed" / "v1"
DEFAULT_GNN_DIR = DEFAULT_PROCESSED_DIR / "gnn_v1"

LIGAND_COLUMNS = [
    "ligand_id",
    "ligand_type",
    "name",
    "group",
    "source_db",
    "source_id",
    "pmid",
    "protein_id",
    "gene_symbol",
    "raw_ligand_name",
    "proxy_gene_symbol",
    "chebi_id",
    "ligand_type_guess",
    "molecule_class",
    "lipidmaps_id",
    "head_group",
    "glytoucan_id",
    "glycan_class",
]
RECEPTOR_COLUMNS = ["receptor_id", "gene_symbol", "name"]
ORGAN_COLUMNS = ["organ_id", "name"]
CELL_TYPE_COLUMNS = ["cell_type_id", "name", "major_class", "organ_id"]
CELL_RECEPTOR_COLUMNS = ["cell_receptor_id", "cell_type_id", "receptor_id"]
LR_PAIR_COLUMNS = ["lr_pair_id", "ligand_id", "receptor_id"]
LR_SOURCE_EVIDENCE_COLUMNS = [
    "lr_source_evidence_id",
    "vesicle_id",
    "vesicle_ligand_id",
    "ligand_id",
    "receptor_id",
    "lr_pair_id",
    "cell_type_id",
    "cell_receptor_id",
    "organ_id",
    "source_db",
    "source_id",
    "pmid",
]
VESICLE_COLUMNS = ["vesicle_id", "name"]
VESICLE_LIGAND_COLUMNS = ["vesicle_ligand_id", "vesicle_id", "ligand_id"]
LIGAND_NODE_COLUMNS = [
    "ligand_node_id",
    "ligand_id",
    "display_name",
    "gene_symbol",
    "ligand_type",
    "feat_is_protein",
    "feat_is_non_protein",
    "feat_has_gene_symbol",
    "feat_has_chebi_id",
    "feat_has_proxy_gene_symbol",
    "feat_source_connectome",
    "feat_source_legacy",
    "feat_source_cellphonedb",
    "feat_out_degree",
]
RECEPTOR_NODE_COLUMNS = [
    "receptor_node_id",
    "receptor_id",
    "display_name",
    "gene_symbol",
    "feat_in_cell_receptors",
    "feat_in_degree_total",
    "feat_in_degree_protein",
    "feat_in_degree_non_protein",
    "feat_has_protein_edges",
    "feat_has_non_protein_edges",
    "feat_source_connectome",
    "feat_source_legacy",
    "feat_source_cellphonedb",
]
LR_EDGE_COLUMNS = [
    "edge_id",
    "ligand_node_id",
    "receptor_node_id",
    "ligand_id",
    "receptor_id",
    "ligand_type",
]

DEFAULT_ORGAN_ROWS = [{"organ_id": "org_liver", "name": "liver"}]
DEFAULT_CELL_TYPE_ROWS = [
    {
        "cell_type_id": "cell_hepatocyte",
        "name": "hepatocyte",
        "major_class": "parenchymal",
        "organ_id": "org_liver",
    },
    {
        "cell_type_id": "cell_cholangiocyte",
        "name": "cholangiocyte",
        "major_class": "parenchymal",
        "organ_id": "org_liver",
    },
    {
        "cell_type_id": "cell_lsec_periportal",
        "name": "lsec_periportal",
        "major_class": "endothelial",
        "organ_id": "org_liver",
    },
    {
        "cell_type_id": "cell_lsec_central_venous",
        "name": "lsec_central_venous",
        "major_class": "endothelial",
        "organ_id": "org_liver",
    },
    {
        "cell_type_id": "cell_kupffer_tolerogenic",
        "name": "kupffer_tolerogenic",
        "major_class": "myeloid_immune",
        "organ_id": "org_liver",
    },
    {
        "cell_type_id": "cell_macrophage_inflammatory",
        "name": "macrophage_inflammatory",
        "major_class": "myeloid_immune",
        "organ_id": "org_liver",
    },
    {
        "cell_type_id": "cell_hepatic_stellate",
        "name": "hepatic_stellate_cell",
        "major_class": "stromal_support",
        "organ_id": "org_liver",
    },
]
DEFAULT_CELL_RECEPTOR_SPECS = [
    ("cell_hepatocyte", "ASGR1"),
    ("cell_hepatocyte", "ASGR2"),
    ("cell_hepatocyte", "GHR"),
    ("cell_cholangiocyte", "SCTR"),
    ("cell_cholangiocyte", "EPCAM"),
    ("cell_cholangiocyte", "ST14"),
    ("cell_lsec_periportal", "PECAM1"),
    ("cell_lsec_periportal", "CLEC14A"),
    ("cell_lsec_periportal", "TM4SF1"),
    ("cell_lsec_central_venous", "STAB1"),
    ("cell_lsec_central_venous", "STAB2"),
    ("cell_lsec_central_venous", "FCGR2B"),
    ("cell_lsec_central_venous", "LYVE1"),
    ("cell_lsec_central_venous", "CLEC4G"),
    ("cell_kupffer_tolerogenic", "MARCO"),
    ("cell_kupffer_tolerogenic", "VSIG4"),
    ("cell_kupffer_tolerogenic", "CD163"),
    ("cell_kupffer_tolerogenic", "MSR1"),
    ("cell_kupffer_tolerogenic", "TIMD4"),
    ("cell_macrophage_inflammatory", "CD74"),
    ("cell_macrophage_inflammatory", "FCER1G"),
    ("cell_macrophage_inflammatory", "FCN1"),
    ("cell_hepatic_stellate", "PDGFRA"),
    ("cell_hepatic_stellate", "PDGFRB"),
]


def _clean_symbol(value: str) -> str:
    return value.strip().upper()


def _join_values(values: set[str]) -> str:
    return ";".join(sorted(v for v in values if v))


def _split_values(value: str) -> list[str]:
    if not value:
        return []
    return [item.strip() for item in re.split(r"[;,]", value) if item.strip()]


def _merge_values(*values: str) -> str:
    merged: set[str] = set()
    for value in values:
        merged.update(_split_values(value))
    return ";".join(sorted(merged))


def _safe_key(value: str) -> str:
    safe = re.sub(r"[^a-zA-Z0-9]+", "_", value.strip().lower()).strip("_")
    return safe or "unknown"


def _hashed_id(prefix: str, *parts: str) -> str:
    digest = hashlib.sha1("|".join(parts).encode("utf-8")).hexdigest()[:12]
    return f"{prefix}_{digest}"


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _write_csv(path: Path, rows: list[dict[str, str]], columns: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def _as_bool_str(value: bool) -> str:
    return "1" if value else "0"


def _parse_connectome_pmids(ai_summary: str) -> str:
    pmids: set[str] = set()
    decoded = unquote(ai_summary)
    for chunk in re.findall(r"Pubmed-ID-([^&]+)", decoded):
        pmids.update(re.findall(r"\d+", chunk))
    return ";".join(sorted(pmids, key=int))


def _read_connectome(path: Path) -> dict[tuple[str, str], dict[str, Any]]:
    rows: dict[tuple[str, str], dict[str, Any]] = {}
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            tokens = row["LR Pair"].split()
            if len(tokens) != 2:
                continue
            ligand_gene = _clean_symbol(tokens[0])
            receptor_gene = _clean_symbol(tokens[1])
            key = (ligand_gene, receptor_gene)
            record = rows.setdefault(
                key,
                {
                    "ids": set(),
                    "evidence": set(),
                    "pmids": set(),
                    "ligand_hgnc_id": row.get("Ligand HGNC ID", ""),
                    "receptor_hgnc_id": row.get("Receptor HGNC ID", ""),
                    "ligand_ensembl_id": row.get("Ligand ENSEMBL ID", ""),
                    "receptor_ensembl_id": row.get("Receptor ENSEMBL ID", ""),
                    "ligand_location": row.get("Ligand Location", ""),
                    "receptor_location": row.get("Receptor Location", ""),
                },
            )
            record["ids"].add(row["Interaction ID"])
            record["evidence"].add(row["Evidence"])
            record["pmids"].update(_parse_connectome_pmids(row.get("AI summary", "")).split(";"))
    return rows


def _read_old_labels(path: Path) -> dict[tuple[str, str], dict[str, set[str]]]:
    rows: dict[tuple[str, str], dict[str, set[str]]] = defaultdict(
        lambda: {"evidence": set(), "receptor_in_ev": set()}
    )
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            key = (_clean_symbol(row["ligand"]), _clean_symbol(row["receptor"]))
            rows[key]["evidence"].add(row.get("evidence", ""))
            rows[key]["receptor_in_ev"].add(row.get("receptor_in_ev", ""))
    return dict(rows)


def _load_cellphonedb_metadata(cellphonedb_dir: Path) -> tuple[dict[str, str], dict[str, dict[str, str]]]:
    id_protein_to_symbol: dict[str, str] = {}
    for row in _read_csv(cellphonedb_dir / "gene_table.csv"):
        id_protein_to_symbol[row["protein_id"]] = _clean_symbol(row["hgnc_symbol"])

    multidata_to_symbol: dict[str, str] = {}
    for row in _read_csv(cellphonedb_dir / "protein_table.csv"):
        symbol = id_protein_to_symbol.get(row["id_protein"])
        if symbol:
            multidata_to_symbol[row["protein_multidata_id"]] = symbol

    multidata: dict[str, dict[str, str]] = {}
    for row in _read_csv(cellphonedb_dir / "multidata_table.csv"):
        multidata[row["id_multidata"]] = row

    return multidata_to_symbol, multidata


def _read_cellphonedb_simple_pairs(cellphonedb_dir: Path) -> dict[tuple[str, str], dict[str, set[str]]]:
    multidata_to_symbol, _ = _load_cellphonedb_metadata(cellphonedb_dir)
    rows: dict[tuple[str, str], dict[str, set[str]]] = defaultdict(
        lambda: {"interaction_ids": set(), "source": set()}
    )
    for row in _read_csv(cellphonedb_dir / "interaction_table.csv"):
        if row["directionality"] != "Ligand-Receptor":
            continue
        ligand = multidata_to_symbol.get(row["multidata_1_id"])
        receptor = multidata_to_symbol.get(row["multidata_2_id"])
        if not ligand or not receptor:
            continue
        key = (ligand, receptor)
        rows[key]["interaction_ids"].add(row["id_cp_interaction"])
        rows[key]["source"].add(row.get("source", ""))
    return dict(rows)


def _split_proxy_ligand_name(raw_name: str) -> tuple[str, str]:
    if "_by" not in raw_name:
        return raw_name, ""
    ligand_name, proxy_gene = raw_name.split("_by", 1)
    return ligand_name, proxy_gene


def _classification_to_molecule_class(classification: str) -> str:
    prefix = "Signaling by "
    if classification.startswith(prefix):
        return classification[len(prefix) :]
    return classification


def _read_cellphonedb_non_protein_ligands(cellphonedb_dir: Path) -> list[dict[str, str]]:
    multidata_to_symbol, multidata = _load_cellphonedb_metadata(cellphonedb_dir)
    rows: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    for row in _read_csv(cellphonedb_dir / "interaction_table.csv"):
        if row["directionality"] != "Ligand-Receptor":
            continue
        ligand = multidata.get(row["multidata_1_id"])
        receptor_gene = multidata_to_symbol.get(row["multidata_2_id"])
        if not ligand or not receptor_gene:
            continue
        if ligand.get("other_desc") != "biosynthesis_enzyme":
            continue

        raw_name = ligand["name"]
        ligand_name, proxy_gene = _split_proxy_ligand_name(raw_name)
        chebi_id = ligand.get("secreted_desc", "")
        key = (ligand_name, proxy_gene, chebi_id, receptor_gene)
        record = rows.setdefault(
            key,
            {
                "ligand_name": ligand_name,
                "raw_ligand_name": raw_name,
                "ligand_type_guess": "small_molecule",
                "molecule_class": _classification_to_molecule_class(row.get("classification", "")),
                "proxy_gene_symbol": proxy_gene,
                "chebi_id": chebi_id,
                "receptor_gene": receptor_gene,
                "interaction_ids": set(),
                "ligand_multidata_id": ligand["id_multidata"],
                "source": set(),
                "classification": set(),
            },
        )
        record["interaction_ids"].add(row["id_cp_interaction"])
        record["source"].add(row.get("source", ""))
        record["classification"].add(row.get("classification", ""))

    output: list[dict[str, str]] = []
    for record in rows.values():
        output.append(
            {
                "ligand_name": record["ligand_name"],
                "raw_ligand_name": record["raw_ligand_name"],
                "ligand_type_guess": record["ligand_type_guess"],
                "molecule_class": record["molecule_class"],
                "proxy_gene_symbol": record["proxy_gene_symbol"],
                "chebi_id": record["chebi_id"],
                "receptor_gene": record["receptor_gene"],
                "cellphonedb_interaction_ids": _join_values(record["interaction_ids"]),
                "cellphonedb_ligand_multidata_id": record["ligand_multidata_id"],
                "cellphonedb_source": _join_values(record["source"]),
                "cellphonedb_classification": _join_values(record["classification"]),
            }
        )
    return sorted(output, key=lambda row: (row["ligand_name"], row["receptor_gene"], row["proxy_gene_symbol"]))


def _priority_tier(
    *,
    connectome_evidence: str,
    in_old_labels: bool,
    in_cellphonedb_simple: bool,
) -> str:
    evidence_values = set(connectome_evidence.split(";")) if connectome_evidence else set()
    has_connectome = bool(evidence_values)
    has_overlap = in_old_labels or in_cellphonedb_simple

    if "Direct" in evidence_values and has_overlap:
        return "tier_a_core"
    if "Direct" in evidence_values:
        return "tier_b_expand"
    if "Inferred" in evidence_values and has_overlap:
        return "tier_b_expand"
    if not has_connectome and in_old_labels and in_cellphonedb_simple:
        return "tier_b_expand"
    return "tier_c_observe"


def collect_protein_lr_rows(
    *,
    connectome_path: Path = DEFAULT_CONNECTOME_PATH,
    old_labels_path: Path = DEFAULT_OLD_LABELS_PATH,
    cellphonedb_dir: Path = DEFAULT_CELLPHONEDB_DIR,
) -> list[dict[str, str]]:
    connectome = _read_connectome(connectome_path)
    old_labels = _read_old_labels(old_labels_path)
    cellphonedb = _read_cellphonedb_simple_pairs(cellphonedb_dir)

    keys = set(connectome) | set(old_labels) | set(cellphonedb)
    rows: list[dict[str, str]] = []
    for ligand_gene, receptor_gene in sorted(keys):
        connectome_record = connectome.get((ligand_gene, receptor_gene))
        old_record = old_labels.get((ligand_gene, receptor_gene))
        cpdb_record = cellphonedb.get((ligand_gene, receptor_gene))
        connectome_evidence = _join_values(connectome_record["evidence"]) if connectome_record else ""
        in_old_labels = old_record is not None
        in_cellphonedb_simple = cpdb_record is not None
        rows.append(
            {
                "pair_key": f"{ligand_gene}__{receptor_gene}",
                "priority": _priority_tier(
                    connectome_evidence=connectome_evidence,
                    in_old_labels=in_old_labels,
                    in_cellphonedb_simple=in_cellphonedb_simple,
                ),
                "ligand_gene": ligand_gene,
                "receptor_gene": receptor_gene,
                "connectome_id": _join_values(connectome_record["ids"]) if connectome_record else "",
                "connectome_evidence": connectome_evidence,
                "connectome_pmids": _join_values(connectome_record["pmids"]) if connectome_record else "",
                "ligand_hgnc_id": connectome_record["ligand_hgnc_id"] if connectome_record else "",
                "receptor_hgnc_id": connectome_record["receptor_hgnc_id"] if connectome_record else "",
                "ligand_ensembl_id": connectome_record["ligand_ensembl_id"] if connectome_record else "",
                "receptor_ensembl_id": connectome_record["receptor_ensembl_id"] if connectome_record else "",
                "ligand_location": connectome_record["ligand_location"] if connectome_record else "",
                "receptor_location": connectome_record["receptor_location"] if connectome_record else "",
                "in_old_labels": str(in_old_labels),
                "old_label_evidence": _join_values(old_record["evidence"]) if old_record else "",
                "old_receptor_in_ev": _join_values(old_record["receptor_in_ev"]) if old_record else "",
                "in_cellphonedb_simple": str(in_cellphonedb_simple),
                "cellphonedb_interaction_ids": _join_values(cpdb_record["interaction_ids"]) if cpdb_record else "",
                "cellphonedb_source": _join_values(cpdb_record["source"]) if cpdb_record else "",
            }
        )
    return rows


def collect_non_protein_lr_rows(
    *,
    cellphonedb_dir: Path = DEFAULT_CELLPHONEDB_DIR,
) -> list[dict[str, str]]:
    return _read_cellphonedb_non_protein_ligands(cellphonedb_dir)


def _protein_ligand_id(gene_symbol: str) -> str:
    return f"lig_protein_{_safe_key(gene_symbol)}"


def _non_protein_ligand_id(row: dict[str, str]) -> str:
    return (
        "lig_nonprotein_"
        f"{_safe_key(row['ligand_name'])}_"
        f"{_safe_key(row['proxy_gene_symbol'])}_"
        f"{_safe_key(row['chebi_id'])}"
    )


def _receptor_id(gene_symbol: str) -> str:
    return f"rec_{_safe_key(gene_symbol)}"


def _cell_receptor_id(cell_type_id: str, gene_symbol: str) -> str:
    return f"cellrec_{_safe_key(cell_type_id)}_{_safe_key(gene_symbol)}"


def _protein_pair_id(row: dict[str, str]) -> str:
    return f"lr_protein_{_safe_key(row['pair_key'])}"


def _non_protein_pair_id(row: dict[str, str]) -> str:
    key = f"{row['ligand_name']}|{row['proxy_gene_symbol']}|{row['chebi_id']}|{row['receptor_gene']}"
    return f"lr_nonprotein_{_safe_key(key)}"


def _empty_ligand_row() -> dict[str, str]:
    return {column: "" for column in LIGAND_COLUMNS}


def _empty_evidence_row() -> dict[str, str]:
    return {column: "" for column in LR_SOURCE_EVIDENCE_COLUMNS}


def _merge_ligand_rows(current: dict[str, str], incoming: dict[str, str]) -> dict[str, str]:
    merged = current.copy()
    for key in ("source_db", "source_id", "pmid"):
        merged[key] = _merge_values(current.get(key, ""), incoming.get(key, ""))
    for key in (
        "name",
        "ligand_type",
        "group",
        "protein_id",
        "gene_symbol",
        "raw_ligand_name",
        "proxy_gene_symbol",
        "chebi_id",
        "ligand_type_guess",
        "molecule_class",
        "lipidmaps_id",
        "head_group",
        "glytoucan_id",
        "glycan_class",
    ):
        merged[key] = current.get(key, "") or incoming.get(key, "")
    return merged


def _build_ligands(
    protein_rows: list[dict[str, str]],
    non_protein_rows: list[dict[str, str]],
) -> list[dict[str, str]]:
    ligands: dict[str, dict[str, str]] = {}

    for row in protein_rows:
        ligand_id = _protein_ligand_id(row["ligand_gene"])
        source_dbs: list[str] = []
        source_ids: list[str] = []
        pmids: list[str] = []
        if row["connectome_id"]:
            source_dbs.append("ConnectomeDB2025")
            source_ids.append(row["connectome_id"])
            pmids.append(row["connectome_pmids"])
        if row["in_old_labels"] == "True":
            source_dbs.append("legacy_labels")
            source_ids.append(row["pair_key"])
            pmids.append(row["old_label_evidence"])
        if row["in_cellphonedb_simple"] == "True":
            source_dbs.append("CellPhoneDB")
            source_ids.append(row["cellphonedb_interaction_ids"])

        incoming = _empty_ligand_row()
        incoming.update(
            {
                "ligand_id": ligand_id,
                "ligand_type": "protein",
                "name": row["ligand_gene"],
                "source_db": _merge_values(*source_dbs),
                "source_id": _merge_values(*source_ids),
                "pmid": _merge_values(*pmids),
                "gene_symbol": row["ligand_gene"],
            }
        )
        if ligand_id in ligands:
            ligands[ligand_id] = _merge_ligand_rows(ligands[ligand_id], incoming)
        else:
            ligands[ligand_id] = incoming

    for row in non_protein_rows:
        ligand_id = _non_protein_ligand_id(row)
        incoming = _empty_ligand_row()
        incoming.update(
            {
                "ligand_id": ligand_id,
                "ligand_type": "non_protein",
                "name": row["ligand_name"],
                "source_db": "CellPhoneDB",
                "source_id": row["cellphonedb_ligand_multidata_id"],
                "raw_ligand_name": row["raw_ligand_name"],
                "proxy_gene_symbol": row["proxy_gene_symbol"],
                "chebi_id": row["chebi_id"],
                "ligand_type_guess": row["ligand_type_guess"],
                "molecule_class": row["molecule_class"],
            }
        )
        if ligand_id in ligands:
            ligands[ligand_id] = _merge_ligand_rows(ligands[ligand_id], incoming)
        else:
            ligands[ligand_id] = incoming

    return sorted(ligands.values(), key=lambda row: row["ligand_id"])


def _build_receptors(
    protein_rows: list[dict[str, str]],
    non_protein_rows: list[dict[str, str]],
    cell_receptor_specs: list[tuple[str, str]],
) -> list[dict[str, str]]:
    genes = {row["receptor_gene"] for row in protein_rows}
    genes.update(row["receptor_gene"] for row in non_protein_rows)
    genes.update(gene_symbol for _, gene_symbol in cell_receptor_specs)
    return [
        {
            "receptor_id": _receptor_id(gene_symbol),
            "gene_symbol": gene_symbol,
            "name": gene_symbol,
        }
        for gene_symbol in sorted(genes)
    ]


def _build_lr_pairs(
    protein_rows: list[dict[str, str]],
    non_protein_rows: list[dict[str, str]],
) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for row in protein_rows:
        rows.append(
            {
                "lr_pair_id": _protein_pair_id(row),
                "ligand_id": _protein_ligand_id(row["ligand_gene"]),
                "receptor_id": _receptor_id(row["receptor_gene"]),
            }
        )
    for row in non_protein_rows:
        rows.append(
            {
                "lr_pair_id": _non_protein_pair_id(row),
                "ligand_id": _non_protein_ligand_id(row),
                "receptor_id": _receptor_id(row["receptor_gene"]),
            }
        )
    return sorted(rows, key=lambda row: row["lr_pair_id"])


def _build_evidence_rows(
    protein_rows: list[dict[str, str]],
    non_protein_rows: list[dict[str, str]],
) -> list[dict[str, str]]:
    evidence_rows: list[dict[str, str]] = []
    for row in protein_rows:
        ligand_id = _protein_ligand_id(row["ligand_gene"])
        receptor_id = _receptor_id(row["receptor_gene"])
        lr_pair_id = _protein_pair_id(row)
        if row["connectome_id"]:
            evidence = _empty_evidence_row()
            evidence.update(
                {
                    "lr_source_evidence_id": _hashed_id("eve", "connectome", row["pair_key"], row["connectome_id"]),
                    "ligand_id": ligand_id,
                    "receptor_id": receptor_id,
                    "lr_pair_id": lr_pair_id,
                    "source_db": "ConnectomeDB2025",
                    "source_id": row["connectome_id"],
                    "pmid": row["connectome_pmids"],
                }
            )
            evidence_rows.append(evidence)
        if row["in_old_labels"] == "True":
            evidence = _empty_evidence_row()
            evidence.update(
                {
                    "lr_source_evidence_id": _hashed_id("eve", "legacy", row["pair_key"]),
                    "ligand_id": ligand_id,
                    "receptor_id": receptor_id,
                    "lr_pair_id": lr_pair_id,
                    "source_db": "legacy_labels",
                    "source_id": row["pair_key"],
                    "pmid": row["old_label_evidence"],
                }
            )
            evidence_rows.append(evidence)
        if row["in_cellphonedb_simple"] == "True":
            evidence = _empty_evidence_row()
            evidence.update(
                {
                    "lr_source_evidence_id": _hashed_id(
                        "eve", "cellphonedb", row["pair_key"], row["cellphonedb_interaction_ids"]
                    ),
                    "ligand_id": ligand_id,
                    "receptor_id": receptor_id,
                    "lr_pair_id": lr_pair_id,
                    "source_db": "CellPhoneDB",
                    "source_id": row["cellphonedb_interaction_ids"],
                }
            )
            evidence_rows.append(evidence)

    for row in non_protein_rows:
        evidence = _empty_evidence_row()
        evidence.update(
            {
                "lr_source_evidence_id": _hashed_id(
                    "eve",
                    "cellphonedb_nonprotein",
                    row["ligand_name"],
                    row["proxy_gene_symbol"],
                    row["chebi_id"],
                    row["receptor_gene"],
                ),
                "ligand_id": _non_protein_ligand_id(row),
                "receptor_id": _receptor_id(row["receptor_gene"]),
                "lr_pair_id": _non_protein_pair_id(row),
                "source_db": "CellPhoneDB",
                "source_id": row["cellphonedb_interaction_ids"],
            }
        )
        evidence_rows.append(evidence)
    return sorted(evidence_rows, key=lambda row: row["lr_source_evidence_id"])


def _build_organs() -> list[dict[str, str]]:
    return [row.copy() for row in DEFAULT_ORGAN_ROWS]


def _build_cell_types() -> list[dict[str, str]]:
    return [row.copy() for row in DEFAULT_CELL_TYPE_ROWS]


def _build_cell_receptors(
    cell_receptor_specs: list[tuple[str, str]] = DEFAULT_CELL_RECEPTOR_SPECS,
) -> list[dict[str, str]]:
    rows = [
        {
            "cell_receptor_id": _cell_receptor_id(cell_type_id, gene_symbol),
            "cell_type_id": cell_type_id,
            "receptor_id": _receptor_id(gene_symbol),
        }
        for cell_type_id, gene_symbol in cell_receptor_specs
    ]
    return sorted(rows, key=lambda row: row["cell_receptor_id"])


def build_processed_tables(
    *,
    connectome_path: Path = DEFAULT_CONNECTOME_PATH,
    old_labels_path: Path = DEFAULT_OLD_LABELS_PATH,
    cellphonedb_dir: Path = DEFAULT_CELLPHONEDB_DIR,
    output_dir: Path = DEFAULT_PROCESSED_DIR,
    include_protein_priorities: tuple[str, ...] | None = None,
    cell_receptor_specs: list[tuple[str, str]] = DEFAULT_CELL_RECEPTOR_SPECS,
) -> dict[str, Any]:
    protein_rows = collect_protein_lr_rows(
        connectome_path=connectome_path,
        old_labels_path=old_labels_path,
        cellphonedb_dir=cellphonedb_dir,
    )
    non_protein_rows = collect_non_protein_lr_rows(cellphonedb_dir=cellphonedb_dir)
    selected_protein_rows = protein_rows
    if include_protein_priorities is not None:
        selected_protein_rows = [
            row for row in protein_rows if row["priority"] in set(include_protein_priorities)
        ]

    organs = _build_organs()
    cell_types = _build_cell_types()
    cell_receptors = _build_cell_receptors(cell_receptor_specs)
    ligands = _build_ligands(selected_protein_rows, non_protein_rows)
    receptors = _build_receptors(selected_protein_rows, non_protein_rows, cell_receptor_specs)
    lr_pairs = _build_lr_pairs(selected_protein_rows, non_protein_rows)
    evidence_rows = _build_evidence_rows(selected_protein_rows, non_protein_rows)

    output_dir.mkdir(parents=True, exist_ok=True)
    _write_csv(output_dir / "organs.csv", organs, ORGAN_COLUMNS)
    _write_csv(output_dir / "cell_types.csv", cell_types, CELL_TYPE_COLUMNS)
    _write_csv(output_dir / "ligands.csv", ligands, LIGAND_COLUMNS)
    _write_csv(output_dir / "receptors.csv", receptors, RECEPTOR_COLUMNS)
    _write_csv(output_dir / "cell_receptors.csv", cell_receptors, CELL_RECEPTOR_COLUMNS)
    _write_csv(output_dir / "lr_pairs.csv", lr_pairs, LR_PAIR_COLUMNS)
    _write_csv(output_dir / "lr_source_evidence.csv", evidence_rows, LR_SOURCE_EVIDENCE_COLUMNS)
    _write_csv(output_dir / "vesicles.csv", [], VESICLE_COLUMNS)
    _write_csv(output_dir / "vesicle_ligands.csv", [], VESICLE_LIGAND_COLUMNS)

    ligand_type_counts = Counter(row["ligand_type"] for row in ligands)
    protein_priority_counts = Counter(row["priority"] for row in protein_rows)
    summary = {
        "raw_support": {
            "protein_pairs_total": len(protein_rows),
            "protein_priority_breakdown": dict(sorted(protein_priority_counts.items())),
            "non_protein_pairs_total": len(non_protein_rows),
        },
        "selection": {
            "include_protein_priorities": list(include_protein_priorities) if include_protein_priorities else [],
            "selected_protein_pairs": len(selected_protein_rows),
        },
        "organs": {"total": len(organs)},
        "cell_types": {"total": len(cell_types)},
        "cell_receptors": {"total": len(cell_receptors)},
        "ligands": {
            "total": len(ligands),
            "by_type": dict(sorted(ligand_type_counts.items())),
        },
        "receptors": {"total": len(receptors)},
        "lr_pairs": {
            "total": len(lr_pairs),
            "protein": len(selected_protein_rows),
            "non_protein": len(non_protein_rows),
        },
        "lr_source_evidence": {"total": len(evidence_rows)},
    }
    _write_json(output_dir / "processed_summary.json", summary)
    return summary


def _build_ligand_nodes(
    ligands: list[dict[str, str]],
    ligand_degree: dict[str, int],
) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for index, ligand in enumerate(sorted(ligands, key=lambda row: row["ligand_id"])):
        sources = set(_split_values(ligand["source_db"]))
        rows.append(
            {
                "ligand_node_id": str(index),
                "ligand_id": ligand["ligand_id"],
                "display_name": ligand["gene_symbol"] or ligand["name"],
                "gene_symbol": ligand["gene_symbol"],
                "ligand_type": ligand["ligand_type"],
                "feat_is_protein": _as_bool_str(ligand["ligand_type"] == "protein"),
                "feat_is_non_protein": _as_bool_str(ligand["ligand_type"] == "non_protein"),
                "feat_has_gene_symbol": _as_bool_str(bool(ligand["gene_symbol"])),
                "feat_has_chebi_id": _as_bool_str(bool(ligand["chebi_id"])),
                "feat_has_proxy_gene_symbol": _as_bool_str(bool(ligand["proxy_gene_symbol"])),
                "feat_source_connectome": _as_bool_str("ConnectomeDB2025" in sources),
                "feat_source_legacy": _as_bool_str("legacy_labels" in sources),
                "feat_source_cellphonedb": _as_bool_str("CellPhoneDB" in sources),
                "feat_out_degree": str(ligand_degree.get(ligand["ligand_id"], 0)),
            }
        )
    return rows


def _build_receptor_nodes(
    receptors: list[dict[str, str]],
    receptor_degree_total: dict[str, int],
    receptor_degree_protein: dict[str, int],
    receptor_degree_non_protein: dict[str, int],
    receptor_sources: dict[str, set[str]],
    receptors_with_cell_mapping: set[str],
) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for index, receptor in enumerate(sorted(receptors, key=lambda row: row["receptor_id"])):
        receptor_id = receptor["receptor_id"]
        sources = receptor_sources.get(receptor_id, set())
        protein_degree = receptor_degree_protein.get(receptor_id, 0)
        non_protein_degree = receptor_degree_non_protein.get(receptor_id, 0)
        rows.append(
            {
                "receptor_node_id": str(index),
                "receptor_id": receptor_id,
                "display_name": receptor["gene_symbol"] or receptor["name"],
                "gene_symbol": receptor["gene_symbol"],
                "feat_in_cell_receptors": _as_bool_str(receptor_id in receptors_with_cell_mapping),
                "feat_in_degree_total": str(receptor_degree_total.get(receptor_id, 0)),
                "feat_in_degree_protein": str(protein_degree),
                "feat_in_degree_non_protein": str(non_protein_degree),
                "feat_has_protein_edges": _as_bool_str(protein_degree > 0),
                "feat_has_non_protein_edges": _as_bool_str(non_protein_degree > 0),
                "feat_source_connectome": _as_bool_str("ConnectomeDB2025" in sources),
                "feat_source_legacy": _as_bool_str("legacy_labels" in sources),
                "feat_source_cellphonedb": _as_bool_str("CellPhoneDB" in sources),
            }
        )
    return rows


def build_gnn_tables(
    *,
    processed_dir: Path = DEFAULT_PROCESSED_DIR,
    output_dir: Path = DEFAULT_GNN_DIR,
) -> dict[str, Any]:
    ligands = _read_csv(processed_dir / "ligands.csv")
    receptors = _read_csv(processed_dir / "receptors.csv")
    lr_pairs = _read_csv(processed_dir / "lr_pairs.csv")
    cell_receptors = _read_csv(processed_dir / "cell_receptors.csv")
    evidence_rows = _read_csv(processed_dir / "lr_source_evidence.csv")

    ligand_type_by_id = {row["ligand_id"]: row["ligand_type"] for row in ligands}
    ligand_degree: dict[str, int] = defaultdict(int)
    receptor_degree_total: dict[str, int] = defaultdict(int)
    receptor_degree_protein: dict[str, int] = defaultdict(int)
    receptor_degree_non_protein: dict[str, int] = defaultdict(int)
    for pair in lr_pairs:
        ligand_id = pair["ligand_id"]
        receptor_id = pair["receptor_id"]
        ligand_type = ligand_type_by_id[ligand_id]
        ligand_degree[ligand_id] += 1
        receptor_degree_total[receptor_id] += 1
        if ligand_type == "protein":
            receptor_degree_protein[receptor_id] += 1
        else:
            receptor_degree_non_protein[receptor_id] += 1

    receptor_sources: dict[str, set[str]] = defaultdict(set)
    for row in evidence_rows:
        receptor_sources[row["receptor_id"]].update(_split_values(row["source_db"]))
    receptors_with_cell_mapping = {row["receptor_id"] for row in cell_receptors}

    ligand_nodes = _build_ligand_nodes(ligands, ligand_degree)
    receptor_nodes = _build_receptor_nodes(
        receptors,
        receptor_degree_total,
        receptor_degree_protein,
        receptor_degree_non_protein,
        receptor_sources,
        receptors_with_cell_mapping,
    )

    ligand_index_by_id = {row["ligand_id"]: int(row["ligand_node_id"]) for row in ligand_nodes}
    receptor_index_by_id = {row["receptor_id"]: int(row["receptor_node_id"]) for row in receptor_nodes}
    lr_edges = [
        {
            "edge_id": row["lr_pair_id"],
            "ligand_node_id": str(ligand_index_by_id[row["ligand_id"]]),
            "receptor_node_id": str(receptor_index_by_id[row["receptor_id"]]),
            "ligand_id": row["ligand_id"],
            "receptor_id": row["receptor_id"],
            "ligand_type": ligand_type_by_id[row["ligand_id"]],
        }
        for row in lr_pairs
    ]

    output_dir.mkdir(parents=True, exist_ok=True)
    for obsolete_name in ("nodes.csv", "positive_edges.csv"):
        obsolete_path = output_dir / obsolete_name
        if obsolete_path.exists():
            obsolete_path.unlink()
    _write_csv(output_dir / "ligand_nodes.csv", ligand_nodes, LIGAND_NODE_COLUMNS)
    _write_csv(output_dir / "receptor_nodes.csv", receptor_nodes, RECEPTOR_NODE_COLUMNS)
    _write_csv(output_dir / "lr_edges.csv", lr_edges, LR_EDGE_COLUMNS)

    summary = {
        "node_tables": {
            "ligands": len(ligand_nodes),
            "receptors": len(receptor_nodes),
            "ligand_feature_columns": [col for col in LIGAND_NODE_COLUMNS if col.startswith("feat_")],
            "receptor_feature_columns": [col for col in RECEPTOR_NODE_COLUMNS if col.startswith("feat_")],
            "ligand_type_breakdown": dict(sorted(Counter(row["ligand_type"] for row in ligands).items())),
        },
        "edge_table": {
            "total": len(lr_edges),
            "by_ligand_type": dict(sorted(Counter(row["ligand_type"] for row in lr_edges).items())),
        },
        "cell_readout": {
            "cell_receptors": len(cell_receptors),
            "receptors_with_cell_mapping": len(receptors_with_cell_mapping),
            "receptor_cell_mapping_ratio": (
                len(receptors_with_cell_mapping) / len(receptor_nodes) if receptor_nodes else 0.0
            ),
        },
        "graph": {
            "node_types": ["ligand", "receptor"],
            "edge_types": ["binds", "rev_binds"],
        },
        "source": {
            "processed_dir": str(processed_dir),
            "output_dir": str(output_dir),
        },
    }
    _write_json(output_dir / "dataset_summary.json", summary)
    return summary


def build_all_data(
    *,
    connectome_path: Path = DEFAULT_CONNECTOME_PATH,
    old_labels_path: Path = DEFAULT_OLD_LABELS_PATH,
    cellphonedb_dir: Path = DEFAULT_CELLPHONEDB_DIR,
    processed_dir: Path = DEFAULT_PROCESSED_DIR,
    gnn_dir: Path = DEFAULT_GNN_DIR,
    include_protein_priorities: tuple[str, ...] | None = None,
) -> dict[str, Any]:
    processed_summary = build_processed_tables(
        connectome_path=connectome_path,
        old_labels_path=old_labels_path,
        cellphonedb_dir=cellphonedb_dir,
        output_dir=processed_dir,
        include_protein_priorities=include_protein_priorities,
    )
    gnn_summary = build_gnn_tables(processed_dir=processed_dir, output_dir=gnn_dir)
    summary = {"processed": processed_summary, "gnn": gnn_summary}
    _write_json(processed_dir / "build_summary.json", summary)
    return summary


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--connectome-path", type=Path, default=DEFAULT_CONNECTOME_PATH)
    parser.add_argument("--old-labels-path", type=Path, default=DEFAULT_OLD_LABELS_PATH)
    parser.add_argument("--cellphonedb-dir", type=Path, default=DEFAULT_CELLPHONEDB_DIR)
    parser.add_argument("--processed-dir", type=Path, default=DEFAULT_PROCESSED_DIR)
    parser.add_argument("--gnn-dir", type=Path, default=DEFAULT_GNN_DIR)
    parser.add_argument(
        "--include-protein-priorities",
        default="",
        help="Optional comma-separated protein priority filter. Default keeps all protein pairs.",
    )
    return parser


def main() -> None:
    args = build_arg_parser().parse_args()
    include_priorities = tuple(
        item.strip() for item in args.include_protein_priorities.split(",") if item.strip()
    )
    summary = build_all_data(
        connectome_path=args.connectome_path,
        old_labels_path=args.old_labels_path,
        cellphonedb_dir=args.cellphonedb_dir,
        processed_dir=args.processed_dir,
        gnn_dir=args.gnn_dir,
        include_protein_priorities=include_priorities or None,
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
