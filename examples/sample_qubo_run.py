import sys
import os

# ensure src package is importable when running the script directly
here = os.path.dirname(__file__)
proj = os.path.abspath(os.path.join(here, ".."))
if proj not in sys.path:
    sys.path.insert(0, proj)

from src.qubo.problem import build_qubo
from src.qubo.solvers import sample_qubo_random
import numpy as np

def main():
    scores = [0.9, 0.4, 0.7, 0.2]
    sims = [[0,0.8,0.2,0],[0.8,0,0.3,0.1],[0.2,0.3,0,0.5],[0,0.1,0.5,0]]
    Q = build_qubo(scores, sims)
    try:
        # prefer QAOA runner if available
        from src.qubo.qaoa_runner import run_qaoa
        res = run_qaoa(Q, p=1, shots=512)
        print("QAOA best:", res)
    except Exception:
        sol, energy = sample_qubo_random(Q, shots=512)
        print("Best sample (random):", sol, "energy:", energy)

if __name__ == "__main__":
    main()
