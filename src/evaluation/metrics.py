"""Ranking metrics for filtered link-prediction experiments."""
import numpy as np

def ranking_metrics(ranks):
    ranks = np.asarray(ranks, dtype=float)
    if ranks.size == 0:
        raise ValueError("ranks must not be empty")
    return {
        "MRR": float(np.mean(1.0 / ranks)),
        "Hits@1": float(np.mean(ranks <= 1)),
        "Hits@3": float(np.mean(ranks <= 3)),
        "Hits@10": float(np.mean(ranks <= 10)),
    }
