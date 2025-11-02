"""Gurobi adapter for solving QUBO using gurobipy.

This is an optional adapter that attempts to import gurobipy and solve
the QUBO as a binary quadratic program. If Gurobi is not installed
calling code should handle ImportError and fallback to classical solvers.
"""
def solve_qubo_with_gurobi(Q, time_limit=30):
    try:
        import gurobipy as gp
        from gurobipy import GRB
    except Exception as e:
        raise ImportError("gurobipy is not available: " + str(e))

    import numpy as np
    Q = np.asarray(Q, dtype=float)
    n = Q.shape[0]

    m = gp.Model()
    m.Params.OutputFlag = 0
    m.Params.TimeLimit = time_limit

    x = [m.addVar(vtype=GRB.BINARY, name=f"x{i}") for i in range(n)]
    m.update()

    # objective: sum_i Q_ii x_i + sum_{i<j} Q_ij x_i x_j
    obj = gp.QuadExpr()
    for i in range(n):
        obj.add(Q[i, i] * x[i])
    for i in range(n):
        for j in range(i + 1, n):
            obj.add(Q[i, j] * x[i] * x[j])

    m.setObjective(obj, GRB.MINIMIZE)
    m.optimize()

    if m.Status in (GRB.OPTIMAL, GRB.TIME_LIMIT, GRB.SUBOPTIMAL):
        sol = [int(v.X > 0.5) for v in x]
        energy = float(np.dot(sol, Q.dot(sol)))
        return sol, energy
    else:
        raise RuntimeError(f"Gurobi failed with status {m.Status}")
