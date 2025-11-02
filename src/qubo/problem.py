import numpy as np


class QuboProblem:
    """Simple QUBO problem holder for tests and examples.

    Provides set_parameters/get_parameters pair expected by the tests.
    Internally stores a numpy matrix.
    """

    def __init__(self):
        self._Q = None

    def set_parameters(self, matrix):
        """Accept a 2D list or numpy array as the QUBO matrix."""
        self._Q = np.asarray(matrix, dtype=float)

    def get_parameters(self):
        """Return the QUBO matrix as a nested list."""
        if self._Q is None:
            return None
        return self._Q.tolist()

    def get_matrix(self):
        """Return the internal numpy matrix (or None)."""
        return self._Q


def build_qubo(scores, sims, alpha=10.0, beta=0.01, gamma=5.0):
    # backward-compatible helper kept for other examples
    scores = np.asarray(scores, dtype=float)
    N = len(scores)
    Q = np.zeros((N, N), dtype=float)
    h = -alpha * scores + beta
    for i in range(N):
        Q[i, i] = h[i]
    for i in range(N):
        for j in range(i + 1, N):
            Q[i, j] = -gamma * sims[i][j]
            Q[j, i] = Q[i, j]
    return Q
