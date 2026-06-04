"""LR-GNN 配体-受体组合预测命令行入口。"""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.lr_gnn.gnn import predict_main as run_prediction


if __name__ == "__main__":
    run_prediction()
