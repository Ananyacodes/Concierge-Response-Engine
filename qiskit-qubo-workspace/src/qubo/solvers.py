"""Solvers for QUBO problems (workspace copy).

Provides a lightweight QuboSolver implementation used by tests in this
workspace. It includes a random sampling fallback. This file mirrors the
implementation in the outer workspace.
"""
import numpy as np


def sample_qubo_random(Q, shots=512, rng=None):
    Q = np.asarray(Q, dtype=float)
    if Q.size == 0:
        return [], 0.0
    N = Q.shape[0]
    if rng is None:
        rng = np.random.default_rng()
    samples = rng.integers(0, 2, size=(shots, N))
    energies = np.einsum("si,ij,sj->s", samples, Q, samples)
    idx = int(np.argmin(energies))
    return samples[idx].tolist(), float(energies[idx])


class QuboSolver:
    def __init__(self, method="auto"):
        self.method = method

    def solve(self, qubo):
        # Accept either QuboProblem-like or raw matrix
        if hasattr(qubo, "get_matrix"):
            Q = qubo.get_matrix()
        else:
            Q = np.asarray(qubo, dtype=float)

        sol, energy = sample_qubo_random(Q, shots=256)
        return {"solution": sol, "energy": energy}
