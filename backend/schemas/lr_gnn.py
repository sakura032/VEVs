"""LR-GNN 接口请求标准化工具。"""

from __future__ import annotations


def normalize_prediction_request(payload: dict | None) -> dict[str, str]:
    raw = payload if isinstance(payload, dict) else {}

    def _as_text(key: str) -> str:
        value = raw.get(key, "")
        return value.strip() if isinstance(value, str) else ""

    return {
        "ligand_id": _as_text("ligand_id"),
        "receptor_id": _as_text("receptor_id"),
        "ligand_gene_symbol": _as_text("ligand_gene_symbol"),
        "receptor_gene_symbol": _as_text("receptor_gene_symbol"),
    }
