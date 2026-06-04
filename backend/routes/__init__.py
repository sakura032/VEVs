"""后端路由注册工具。"""

from __future__ import annotations

from .health import register_health_routes
from .lr_gnn import register_lr_gnn_routes
from .summary import register_summary_routes
from .vesicle import register_vesicle_routes

ROUTE_REGISTRARS = (
    register_health_routes,
    register_summary_routes,
    register_lr_gnn_routes,
    register_vesicle_routes,
)


def register_routes(app) -> None:
    """注册当前可用的全部后端路由。"""
    for register in ROUTE_REGISTRARS:
        register(app)
