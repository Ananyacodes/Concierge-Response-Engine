import os
import sys

# ensure project root is on sys.path so "src" package is importable when running this script
here = os.path.dirname(__file__)
project_root = os.path.abspath(os.path.join(here, ".."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.qubo.problem import QuboProblem
from src.qubo.solvers import QuboSolver

def main():
    # Define a sample QUBO problem
    qubo = QuboProblem()
    qubo.set_problem({
        (0, 0): -1,  # Coefficient for x0^2
        (1, 1): -1,  # Coefficient for x1^2
        (0, 1): 2    # Coefficient for x0 * x1
    })

    # Solve the QUBO problem
    solver = QuboSolver()
    result = solver.solve(qubo)

    # Print the solution
    print("Optimal solution:", result)

if __name__ == "__main__":
    main()