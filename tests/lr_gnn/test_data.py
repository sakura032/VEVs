import csv
import json
from pathlib import Path

from src.lr_gnn.data import build_all_data

from .conftest import write_csv


def test_build_all_data_runs_without_interim_candidate_tables(tmp_path: Path) -> None:
    raw_dir = tmp_path / "raw" / "lr_sources"
    connectome = raw_dir / "ConnectomeDB2025_human.csv"
    old_labels = raw_dir / "legacy_labels_lr.csv"
    cpdb = raw_dir / "cellphonedb"
    processed = tmp_path / "processed"
    gnn_dir = processed / "gnn_v1"

    write_csv(
        connectome,
        [
            {
                "Interaction ID": "CDB15:0000001",
                "LR Pair": "A2M LRP1",
                "Evidence": "Direct",
                "AI summary": "https://example.test/Pubmed-ID-10652313,%2012194978",
                "Ligand Symbols": "A2M",
                "Receptor Symbols": "LRP1",
                "Ligand HGNC ID": "HGNC:7",
                "Receptor HGNC ID": "HGNC:6692",
                "Ligand ENSEMBL ID": "ENSG00000175899",
                "Receptor ENSEMBL ID": "ENSG00000123384",
                "Human Ligand Symbols": "A2M",
                "Human Receptor Symbols": "LRP1",
                "Ligand Location": "secreted",
                "Receptor Location": "cell membrane",
            }
        ],
        [
            "Interaction ID",
            "LR Pair",
            "Evidence",
            "AI summary",
            "Ligand Symbols",
            "Receptor Symbols",
            "Ligand HGNC ID",
            "Receptor HGNC ID",
            "Ligand ENSEMBL ID",
            "Receptor ENSEMBL ID",
            "Human Ligand Symbols",
            "Human Receptor Symbols",
            "Ligand Location",
            "Receptor Location",
        ],
    )
    write_csv(
        old_labels,
        [{"ligand": "A2M", "receptor": "LRP1", "evidence": "10652313", "receptor_in_ev": "True"}],
        ["ligand", "receptor", "evidence", "receptor_in_ev"],
    )
    write_csv(
        cpdb / "gene_table.csv",
        [
            {
                "id_gene": "0",
                "ensembl": "ENSG00000175899",
                "gene_name": "A2M",
                "hgnc_symbol": "A2M",
                "protein_name": "A2M_HUMAN",
                "protein_id": "0",
            },
            {
                "id_gene": "1",
                "ensembl": "ENSG00000123384",
                "gene_name": "LRP1",
                "hgnc_symbol": "LRP1",
                "protein_name": "LRP1_HUMAN",
                "protein_id": "1",
            },
            {
                "id_gene": "2",
                "ensembl": "ENSG00000105329",
                "gene_name": "CHAT",
                "hgnc_symbol": "CHAT",
                "protein_name": "CLAT_HUMAN",
                "protein_id": "2",
            },
            {
                "id_gene": "3",
                "ensembl": "ENSG00000168539",
                "gene_name": "CHRM1",
                "hgnc_symbol": "CHRM1",
                "protein_name": "ACM1_HUMAN",
                "protein_id": "3",
            },
        ],
        ["id_gene", "ensembl", "gene_name", "hgnc_symbol", "protein_name", "protein_id"],
    )
    write_csv(
        cpdb / "protein_table.csv",
        [
            {"id_protein": "0", "protein_name": "A2M_HUMAN", "tags": "", "tags_reason": "", "tags_description": "", "protein_multidata_id": "10"},
            {"id_protein": "1", "protein_name": "LRP1_HUMAN", "tags": "", "tags_reason": "", "tags_description": "", "protein_multidata_id": "11"},
            {"id_protein": "3", "protein_name": "ACM1_HUMAN", "tags": "", "tags_reason": "", "tags_description": "", "protein_multidata_id": "12"},
        ],
        ["id_protein", "protein_name", "tags", "tags_reason", "tags_description", "protein_multidata_id"],
    )
    write_csv(
        cpdb / "multidata_table.csv",
        [
            {"id_multidata": "10", "name": "P01023", "receptor": "False", "receptor_desc": "", "other": "False", "other_desc": "", "secreted_highlight": "False", "secreted_desc": "", "transmembrane": "False", "secreted": "True", "peripheral": "False", "integrin": "False", "is_complex": "False"},
            {"id_multidata": "11", "name": "Q07954", "receptor": "True", "receptor_desc": "", "other": "False", "other_desc": "", "secreted_highlight": "False", "secreted_desc": "", "transmembrane": "True", "secreted": "False", "peripheral": "False", "integrin": "False", "is_complex": "False"},
            {"id_multidata": "12", "name": "P11229", "receptor": "True", "receptor_desc": "", "other": "False", "other_desc": "", "secreted_highlight": "False", "secreted_desc": "", "transmembrane": "True", "secreted": "False", "peripheral": "False", "integrin": "False", "is_complex": "False"},
            {"id_multidata": "20", "name": "Acetylcholine_byCHAT", "receptor": "False", "receptor_desc": "", "other": "True", "other_desc": "biosynthesis_enzyme", "secreted_highlight": "True", "secreted_desc": "CHEBI:15355", "transmembrane": "False", "secreted": "True", "peripheral": "False", "integrin": "False", "is_complex": "True"},
        ],
        [
            "id_multidata",
            "name",
            "receptor",
            "receptor_desc",
            "other",
            "other_desc",
            "secreted_highlight",
            "secreted_desc",
            "transmembrane",
            "secreted",
            "peripheral",
            "integrin",
            "is_complex",
        ],
    )
    write_csv(
        cpdb / "interaction_table.csv",
        [
            {
                "id_interaction": "0",
                "id_cp_interaction": "CPI-A2M-LRP1",
                "multidata_1_id": "10",
                "multidata_2_id": "11",
                "source": "uniprot",
                "annotation_strategy": "curated",
                "is_ppi": "True",
                "curator": "tester",
                "directionality": "Ligand-Receptor",
                "classification": "Signaling",
            },
            {
                "id_interaction": "1",
                "id_cp_interaction": "CPI-ACH-CHRM1",
                "multidata_1_id": "20",
                "multidata_2_id": "12",
                "source": "reactome",
                "annotation_strategy": "curated",
                "is_ppi": "False",
                "curator": "tester",
                "directionality": "Ligand-Receptor",
                "classification": "Signaling by Acetylcholine",
            },
        ],
        [
            "id_interaction",
            "id_cp_interaction",
            "multidata_1_id",
            "multidata_2_id",
            "source",
            "annotation_strategy",
            "is_ppi",
            "curator",
            "directionality",
            "classification",
        ],
    )

    summary = build_all_data(
        connectome_path=connectome,
        old_labels_path=old_labels,
        cellphonedb_dir=cpdb,
        processed_dir=processed,
        gnn_dir=gnn_dir,
    )

    assert summary["processed"]["selection"]["selected_protein_pairs"] == 1
    assert summary["processed"]["ligands"]["by_type"] == {"non_protein": 1, "protein": 1}
    assert summary["processed"]["cell_receptors"]["total"] == 24
    assert summary["gnn"]["edge_table"]["by_ligand_type"] == {"non_protein": 1, "protein": 1}
    assert summary["gnn"]["graph"]["node_types"] == ["ligand", "receptor"]

    ligand_rows = list(csv.DictReader((processed / "ligands.csv").open(encoding="utf-8")))
    assert {row["ligand_id"] for row in ligand_rows} == {
        "lig_nonprotein_acetylcholine_chat_chebi_15355",
        "lig_protein_a2m",
    }

    receptor_rows = list(csv.DictReader((processed / "receptors.csv").open(encoding="utf-8")))
    assert "LRP1" in {row["gene_symbol"] for row in receptor_rows}
    assert "ASGR1" in {row["gene_symbol"] for row in receptor_rows}

    saved_build_summary = json.loads((processed / "build_summary.json").read_text(encoding="utf-8"))
    assert saved_build_summary["gnn"]["node_tables"]["ligands"] == 2
    assert (gnn_dir / "ligand_nodes.csv").exists()
    assert (gnn_dir / "receptor_nodes.csv").exists()
    assert (gnn_dir / "lr_edges.csv").exists()
