"""Flask 接口通用响应工具。"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from flask import jsonify


def _build_payload(*, status: str, data=None, message: str | None = None, details=None) -> dict:
    """统一生成接口响应负载。"""
    payload = {"status": status}
    if data is not None:
        payload["data"] = data
    if message:
        payload["message"] = message
    if details is not None:
        payload["details"] = details
    return payload


def json_response(data, *, message: str | None = None):
    return jsonify(_build_payload(status="ok", data=data, message=message))


def error_response(message: str, *, status: int, details=None):
    return jsonify(_build_payload(status="error", message=message, details=details)), status


def read_json_file(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))
