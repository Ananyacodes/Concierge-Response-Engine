"""
Simple QUBO problem wrapper.

This class accepts a dictionary mapping (i,j) -> coefficient and
exposes a dense numpy matrix via get_matrix(). It's minimal and
intended for examples and small experiment workflows.
"""
import numpy as np


class QuboProblem:
    def __init__(self):
        # store as dict {(i,j): value}
        self._dict = {}
        self._Q = None

    def set_problem(self, coeffs):
        """Set the QUBO coefficients.

        coeffs: dict with keys (i,j) and numeric values. Example:
          {(0,0): -1, (1,1): -1, (0,1): 2}
        """
        self._dict = dict(coeffs)
        self._Q = None

    def _build_matrix(self):
        if self._Q is not None:
            return self._Q
        if not self._dict:
            self._Q = np.zeros((0, 0), dtype=float)
            return self._Q

        max_idx = 0
        for (i, j) in self._dict.keys():
            max_idx = max(max_idx, i, j)
        N = max_idx + 1
        Q = np.zeros((N, N), dtype=float)

        for (i, j), v in self._dict.items():
            Q[i, j] += v
            if i != j:
                Q[j, i] += v  # keep symmetric for solvers that expect it

        self._Q = Q
        return Q

    def get_matrix(self):
        """Return the dense numpy QUBO matrix."""
        return self._build_matrix()
        
    # Legacy test-friendly API expected by workspace tests
    def set_parameters(self, matrix):
        """Compatibility wrapper used by tests (accepts 2D list)."""
        # If given a nested list / array, store directly as matrix
        arr = np.asarray(matrix)
        if arr.ndim == 2 and arr.shape[0] == arr.shape[1]:
            self._Q = arr.astype(float)
            self._dict = {}
        else:
            # fallback to dict-style set_problem
            self.set_problem(matrix)
        
    def get_parameters(self):
        """Compatibility wrapper that returns nested lists."""
        Q = self.get_matrix()
        if Q is None:
            return None
        return Q.tolist()
