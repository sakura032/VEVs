"""项目摘要接口路由。"""

from __future__ import annotations

from ..schemas.responses import error_response, json_response
from ..services import get_project_summary


def register_summary_routes(app) -> None:
    """挂载项目摘要接口。"""

    @app.get("/api/summary")
    def summary():
        try:
            return json_response(get_project_summary())
        except FileNotFoundError as exc:
            return error_response("缺少生成项目摘要所需的文件。", status=404, details=str(exc))
        except Exception as exc:  # pragma: no cover - defensive route guard
            return error_response("构建项目摘要失败。", status=500, details=str(exc))
