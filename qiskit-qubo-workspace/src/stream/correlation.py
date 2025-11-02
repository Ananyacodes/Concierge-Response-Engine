"""Correlation pipeline: assemble sliding windows into QUBO and call solver.

This module shows how a streaming window of feature vectors could be
converted into a QUBO and solved using the workspace `QuboSolver`.
"""
import numpy as np
from typing import List

try:
    from src.qubo.solvers import QuboSolver
    from src.qubo.problem import build_qubo
except Exception:
    # workspace-local imports (when running inside package)
    from ..qubo.solvers import QuboSolver
    from ..qubo.problem import build_qubo


def build_similarity_matrix(features: List[List[float]]):
    # Cosine-sim-like placeholder using dot product
    arr = np.array(features)
    sim = arr @ arr.T
    # normalize
    norms = np.linalg.norm(arr, axis=1)
    norms[norms == 0] = 1.0
    sim = sim / norms[:, None] / norms[None, :]
    return sim


def window_to_qubo(features: List[List[float]], scores=None):
    N = len(features)
    if scores is None:
        scores = [float(np.mean(f)) for f in features]
    sims = build_similarity_matrix(features)
    Q = build_qubo(scores, sims)
    return Q


def run_window_solver(features: List[List[float]]):
    Q = window_to_qubo(features)
    solver = QuboSolver()
    res = solver.solve(Q)
    return res
