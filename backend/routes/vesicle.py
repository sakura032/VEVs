"""囊泡数据集接口路由。"""

from __future__ import annotations

from ..schemas.responses import error_response, json_response
from ..services import get_vesicle_catalog


def register_vesicle_routes(app) -> None:
    """挂载囊泡数据集目录接口。"""

    @app.get("/api/vesicle/datasets")
    def vesicle_datasets():
        try:
            return json_response(get_vesicle_catalog())
        except FileNotFoundError as exc:
            return error_response("缺少囊泡数据集目录文件。", status=404, details=str(exc))
        except Exception as exc:  # pragma: no cover - defensive route guard
            return error_response("加载囊泡数据集目录失败。", status=500, details=str(exc))
