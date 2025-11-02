"""
Classical fallback for a QAOA runner API.

The original project included a QAOA runner using Qiskit. Since quantum
support is being removed, this module provides a compatible replacement
that runs a classical sampler (random or simple heuristic) and returns
the same result dictionary shape expected by callers.
"""
import numpy as np

from .solvers import simulated_annealing_qubo


def run_qaoa(Q, p=1, shots=1024, optimizer=None, seed=42):
    """Classical replacement for QAOA runner.

    Parameters are kept for API compatibility but ignored where not applicable.

    Returns a dict similar to the original QAOA wrapper:
      {"bitstring": str, "energy": float, "offset": 0.0}
    """
    Q = np.asarray(Q, dtype=float)
    n = Q.shape[0]

    # Use simulated annealing as a stronger classical baseline
    sol, energy = simulated_annealing_qubo(Q, num_iters=2000, temp=5.0, cooling=0.995, seed=seed)
    bitstr = "".join(map(str, sol)) if sol is not None else None
    return {"bitstring": bitstr, "energy": float(energy), "offset": 0.0}
