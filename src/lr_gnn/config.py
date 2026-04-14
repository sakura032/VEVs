"""Default paths and hyperparameters for the ligand-receptor GNN."""

from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "lr_gnn" / "gnn_data"
NODES_PATH = DATA_DIR / "nodes.csv"
LABELS_PATH = DATA_DIR / "labels_lr.csv"

OUTPUT_DIR = PROJECT_ROOT / "outputs" / "lr_gnn"
CHECKPOINT_DIR = OUTPUT_DIR / "checkpoints" / "gcn_v1"

RANDOM_SEED = 42
NEG_RATIO = 1
SPLIT_RATIO = (0.8, 0.1, 0.1)

HIDDEN_DIM = 64
NUM_LAYERS = 2
DROPOUT = 0.3

LEARNING_RATE = 0.01
WEIGHT_DECAY = 5e-4
EPOCHS = 200
EVAL_EVERY = 5
PATIENCE = 20
