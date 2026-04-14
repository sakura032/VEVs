"""Project-level CLI for LR-GNN pair prediction."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.lr_gnn import GNNBindingPredictor, Ligand, Receptor
from src.lr_gnn import config


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Predict one ligand-receptor binding probability.")
    parser.add_argument("ligand", help="Ligand gene symbol, e.g. SEMA3F")
    parser.add_argument("receptor", help="Receptor gene symbol, e.g. PLXNA3")
    parser.add_argument("--checkpoint-dir", default=str(config.CHECKPOINT_DIR))
    return parser


def main() -> None:
    args = build_arg_parser().parse_args()
    predictor = GNNBindingPredictor(args.checkpoint_dir)
    prob = predictor.pair_binding_prob(Ligand(args.ligand), Receptor(args.receptor))
    print(f"{args.ligand},{args.receptor},{prob:.6f}")


if __name__ == "__main__":
    main()
