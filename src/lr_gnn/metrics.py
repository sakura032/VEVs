"""Small metric helpers without an sklearn dependency."""

from __future__ import annotations

import numpy as np


def binary_auc(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Compute ROC AUC with average ranks for ties."""
    y_true = np.asarray(y_true, dtype=np.int64)
    y_score = np.asarray(y_score, dtype=np.float64)
    pos_count = int(np.sum(y_true == 1))
    neg_count = int(np.sum(y_true == 0))
    if pos_count == 0 or neg_count == 0:
        return float("nan")

    order = np.argsort(y_score)
    sorted_scores = y_score[order]
    ranks = np.empty_like(sorted_scores, dtype=np.float64)
    start = 0
    while start < len(sorted_scores):
        end = start + 1
        while end < len(sorted_scores) and sorted_scores[end] == sorted_scores[start]:
            end += 1
        ranks[start:end] = (start + 1 + end) / 2.0
        start = end

    original_ranks = np.empty_like(ranks)
    original_ranks[order] = ranks
    pos_rank_sum = float(np.sum(original_ranks[y_true == 1]))
    return (pos_rank_sum - pos_count * (pos_count + 1) / 2.0) / (pos_count * neg_count)


def average_precision(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Compute average precision for binary labels."""
    y_true = np.asarray(y_true, dtype=np.int64)
    y_score = np.asarray(y_score, dtype=np.float64)
    pos_count = int(np.sum(y_true == 1))
    if pos_count == 0:
        return float("nan")

    order = np.argsort(-y_score)
    sorted_true = y_true[order]
    true_positive_cumsum = np.cumsum(sorted_true == 1)
    ranks = np.arange(1, len(sorted_true) + 1)
    precision = true_positive_cumsum / ranks
    return float(np.sum(precision[sorted_true == 1]) / pos_count)
