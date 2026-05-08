"""Project-level CLI for LR-GNN pair prediction."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.lr_gnn.gnn import predict_main


if __name__ == "__main__":
    predict_main()
