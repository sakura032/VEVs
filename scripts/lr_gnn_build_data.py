"""从原始来源构建 LR 结构化表与 GNN 输入的命令行入口。"""

from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.lr_gnn.data import main as build_data_main


if __name__ == "__main__":
    build_data_main()
