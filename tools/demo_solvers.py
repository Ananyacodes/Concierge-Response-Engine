"""Small demo runner to exercise QuboSolver methods."""
import sys
import os
here = os.path.dirname(__file__)
repo = os.path.abspath(os.path.join(here, ".."))
workspace_root = os.path.join(repo, "qiskit-qubo-workspace")
root_src = os.path.join(repo, "src")
# ensure workspace root and repo root are importable so 'src' package resolves
for p in (workspace_root, repo):
    if os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)

from src.qubo.solvers import QuboSolver
import numpy as np


def run_demo():
    Q = np.array([[1, -1], [-1, 2]], dtype=float)
    print("Q matrix:\n", Q)

    sa = QuboSolver(method="sa")
    print("Simulated annealing result:", sa.solve(Q))

    tabu = QuboSolver(method="tabu")
    print("Tabu search result:", tabu.solve(Q))

    gurobi = QuboSolver(method="gurobi")
    try:
        print("Gurobi result:", gurobi.solve(Q))
    except Exception as e:
        print("Gurobi unavailable or failed (expected on many dev machines):", e)


if __name__ == "__main__":
    run_demo()
