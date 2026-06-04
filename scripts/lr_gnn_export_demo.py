"""导出供前端展示使用的 LR-GNN 演示数据包。"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.lr_gnn.demo import (
    DEFAULT_CHECKPOINT_DIR,
    DEFAULT_GNN_DIR,
    DEFAULT_OUTPUT_PATH,
    DEFAULT_PROCESSED_DIR,
    export_demo_bundle,
)


def _build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="导出前端可直接使用的 LR-GNN 演示 JSON 数据包。",
    )
    parser.add_argument("--checkpoint-dir", type=Path, default=DEFAULT_CHECKPOINT_DIR)
    parser.add_argument("--processed-dir", type=Path, default=DEFAULT_PROCESSED_DIR)
    parser.add_argument("--gnn-dir", type=Path, default=DEFAULT_GNN_DIR)
    parser.add_argument("--output-path", type=Path, default=DEFAULT_OUTPUT_PATH)
    return parser


def main() -> None:
    args = _build_arg_parser().parse_args()
    output_path = export_demo_bundle(
        output_path=args.output_path,
        checkpoint_dir=args.checkpoint_dir,
        processed_dir=args.processed_dir,
        gnn_dir=args.gnn_dir,
    )
    print(f"已生成 LR-GNN 演示数据: {output_path.as_posix()}")


if __name__ == "__main__":
    main()
