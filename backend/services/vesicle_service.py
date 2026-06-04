"""囊泡数据集目录服务层工具。"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from ..schemas.responses import read_json_file

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_VESICLE_INDEX_PATH = PROJECT_ROOT / "frontend" / "visualization" / "vesicle" / "index.json"


def list_vesicle_datasets(index_path: Path = DEFAULT_VESICLE_INDEX_PATH) -> list[dict[str, Any]]:
    if not index_path.exists():
        return []

    payload = read_json_file(index_path)
    datasets = payload.get("datasets", [])
    if not isinstance(datasets, list):
        raise ValueError(f"囊泡数据集索引格式无效：{index_path}")

    normalized = [
        entry
        for entry in datasets
        if isinstance(entry, dict)
        and isinstance(entry.get("dataset_id"), str)
        and isinstance(entry.get("structure_url"), str)
        and isinstance(entry.get("topology_url"), str)
    ]
    return sorted(
        normalized,
        key=lambda entry: str(entry.get("updated_at", "")),
        reverse=True,
    )


def get_vesicle_catalog(index_path: Path = DEFAULT_VESICLE_INDEX_PATH) -> dict[str, Any]:
    datasets = list_vesicle_datasets(index_path=index_path)
    return {
        "datasets": datasets,
        "dataset_count": len(datasets),
        "source": str(index_path),
    }
