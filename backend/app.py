"""Flask 后端应用工厂。"""

from __future__ import annotations


def create_app():
    """延迟创建 Flask 应用，便于在未安装 Flask 时保留工程骨架。"""
    try:
        from flask import Flask
    except ImportError as exc:  # pragma: no cover - exercised only when Flask is absent.
        raise RuntimeError(
            "当前环境尚未安装 Flask，请先安装后再启动后端服务。"
        ) from exc

    app = Flask(__name__)
    app.config.update(
        JSON_AS_ASCII=False,
    )

    from .routes import register_routes

    register_routes(app)
    return app


if __name__ == "__main__":
    app = create_app()
    app.run(host="127.0.0.1", port=5000, debug=True)
