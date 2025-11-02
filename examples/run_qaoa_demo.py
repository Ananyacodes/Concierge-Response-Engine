import os
import sys
import numpy as np

# ensure project src is importable when running the script directly
here = os.path.dirname(__file__)
proj = os.path.abspath(os.path.join(here, ".."))
if proj not in sys.path:
    sys.path.insert(0, proj)

from src.qubo.problem import build_qubo
try:
    from src.qubo.qaoa_runner import run_qaoa
except Exception as e:
    run_qaoa = None
    print("Warning: qaoa_runner not available:", e)

def main():
    scores = [0.9, 0.4, 0.7, 0.2]
    sims = np.array([
        [0.0, 0.8, 0.2, 0.0],
        [0.8, 0.0, 0.3, 0.1],
        [0.2, 0.3, 0.0, 0.5],
        [0.0, 0.1, 0.5, 0.0],
    ])
    Q = build_qubo(scores, sims)
    print("QUBO matrix:")
    print(Q)

    if run_qaoa is None:
        print("QAOA runner not installed; falling back to random sampler.")
        from src.qubo.solvers import sample_qubo_random
        sol, energy = sample_qubo_random(Q, shots=1024)
        print("Random best sample:", sol, "energy:", energy)
        return

    print("Running QAOA (may take a minute)...")
    res = run_qaoa(Q, p=1, shots=1024)
    print("QAOA result:")
    print(res)

if __name__ == "__main__":
    main()
