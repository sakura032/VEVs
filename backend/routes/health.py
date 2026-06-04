"""后端健康检查路由。"""

from __future__ import annotations

from ..schemas.responses import json_response


def register_health_routes(app) -> None:
    """为 Flask 应用挂载轻量级健康检查接口。"""

    @app.get("/api/health")
    def health():
        return json_response(
            {
                "service": "vevs-backend",
                "status": "ready",
            }
        )
