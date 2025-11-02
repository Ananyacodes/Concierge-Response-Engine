import numpy as np


def sample_qubo_random(Q, shots=512, seed=None):
    """Random sampler baseline.

    Returns (best_solution_list, best_energy)
    """
    Q = np.asarray(Q, dtype=float)
    if Q.size == 0:
        return [], 0.0
    N = Q.shape[0]
    rng = np.random.default_rng(seed)
    samples = rng.integers(0, 2, size=(shots, N))
    energies = np.einsum("si,ij,sj->s", samples, Q, samples)
    idx = int(np.argmin(energies))
    return samples[idx].tolist(), float(energies[idx])


def simulated_annealing_qubo(Q, num_iters=1000, temp=10.0, cooling=0.995, seed=None):
    """Simple simulated annealing for QUBO (binary variables {0,1}).

    Returns (best_solution_list, best_energy).
    """
    Q = np.asarray(Q, dtype=float)
    N = Q.shape[0]
    rng = np.random.default_rng(seed)

    # start from random bitstring
    x = rng.integers(0, 2, size=N)
    def energy(vec):
        return float(np.dot(vec, Q.dot(vec)))

    current_energy = energy(x)
    best = x.copy()
    best_energy = current_energy

    T = temp
    for it in range(num_iters):
        # propose flip of a random bit
        i = rng.integers(0, N)
        x_new = x.copy()
        x_new[i] = 1 - x_new[i]
        e_new = energy(x_new)
        de = e_new - current_energy
        if de < 0 or rng.random() < np.exp(-de / max(1e-12, T)):
            x = x_new
            current_energy = e_new
            if current_energy < best_energy:
                best = x.copy()
                best_energy = current_energy
        T *= cooling

    return best.tolist(), float(best_energy)


def tabu_search_qubo(Q, num_iters=1000, tenure=10, seed=None):
    """Simple Tabu search for QUBO.

    This implementation uses single-bit flips as neighborhood moves and
    maintains a tabu list of flipped indices with a fixed tenure.
    """
    Q = np.asarray(Q, dtype=float)
    N = Q.shape[0]
    rng = np.random.default_rng(seed)

    # initialize random solution
    x = rng.integers(0, 2, size=N)

    def energy(vec):
        return float(np.dot(vec, Q.dot(vec)))

    current_energy = energy(x)
    best = x.copy()
    best_energy = current_energy

    # tabu list with tenure per index
    tabu_tenure = np.zeros(N, dtype=int)

    for it in range(num_iters):
        # evaluate all single-bit flips not tabu (or that satisfy aspiration)
        best_move = None
        best_move_energy = float("inf")
        for i in range(N):
            # candidate flip
            if tabu_tenure[i] > 0:
                # still tabu; allow if it would beat global best (aspiration)
                pass
            x_new = x.copy()
            x_new[i] = 1 - x_new[i]
            e_new = energy(x_new)
            if (tabu_tenure[i] == 0 and e_new < best_move_energy) or (e_new < best_energy):
                best_move = i
                best_move_energy = e_new

        if best_move is None:
            # nothing found (shouldn't happen), random perturbation
            i = rng.integers(0, N)
            x[i] = 1 - x[i]
            current_energy = energy(x)
        else:
            # perform move
            x[best_move] = 1 - x[best_move]
            current_energy = best_move_energy
            # update tabu tenures
            tabu_tenure = np.maximum(0, tabu_tenure - 1)
            tabu_tenure[best_move] = tenure

            if current_energy < best_energy:
                best = x.copy()
                best_energy = current_energy

    return best.tolist(), float(best_energy)


class QuboSolver:
    """QUBO solver wrapper providing a nicer API.

    Default method uses simulated annealing for better baseline quality
    than pure random sampling.
    """

    def __init__(self, method="sa"):
        self.method = method

    def solve(self, qubo):
        # Accept QuboProblem-like or raw matrix/dict
        if hasattr(qubo, "get_matrix"):
            Q = qubo.get_matrix()
        else:
            Q = np.asarray(qubo, dtype=float)

        if self.method == "random":
            sol, energy = sample_qubo_random(Q, shots=512)
        elif self.method == "tabu":
            sol, energy = tabu_search_qubo(Q, num_iters=2000, tenure=7, seed=42)
        elif self.method == "gurobi":
            # attempt to use Gurobi if available
            try:
                from .gurobi_adapter import solve_qubo_with_gurobi

                sol, energy = solve_qubo_with_gurobi(Q)
            except Exception as e:
                # fallback to simulated annealing if Gurobi not installed
                sol, energy = simulated_annealing_qubo(Q, num_iters=2000, temp=5.0, cooling=0.995)
        else:
            sol, energy = simulated_annealing_qubo(Q, num_iters=2000, temp=5.0, cooling=0.995)

        return {"solution": sol, "energy": energy}
