"""LR-GNN 接口路由。"""

from __future__ import annotations

from flask import request

from ..schemas.lr_gnn import normalize_prediction_request
from ..schemas.responses import error_response, json_response
from ..services import get_demo_payload, predict_pair


def register_lr_gnn_routes(app) -> None:
    """挂载 LR-GNN 演示与预测接口。"""

    @app.get("/api/lr-gnn/demo")
    def lr_gnn_demo():
        try:
            return json_response(get_demo_payload())
        except FileNotFoundError as exc:
            return error_response("缺少 LR-GNN 演示资源。", status=404, details=str(exc))
        except Exception as exc:  # pragma: no cover - defensive route guard
            return error_response("加载 LR-GNN 演示数据失败。", status=500, details=str(exc))

    @app.post("/api/lr-gnn/predict")
    def lr_gnn_predict():
        payload = normalize_prediction_request(request.get_json(silent=True))
        if not payload["ligand_id"] or not payload["receptor_id"]:
            return error_response("必须提供 ligand_id 与 receptor_id。", status=400, details=payload)

        try:
            return json_response(predict_pair(**payload))
        except ValueError as exc:
            return error_response(str(exc), status=400, details=payload)
        except FileNotFoundError as exc:
            return error_response("缺少预测所需资源文件。", status=404, details=str(exc))
        except Exception as exc:  # pragma: no cover - defensive route guard
            return error_response("执行 LR-GNN 预测失败。", status=500, details=str(exc))
