"""Benchmark harness for QUBO solvers.

Generates planted QUBO instances, runs multiple solvers (simulated
annealing, tabu search, random sampler, and optionally Gurobi), and
records runtime and objective values to a CSV file.

Usage: python bench/qubo_benchmark.py
"""
import time
import csv
import os
import sys
import math
import numpy as np

# Make repo src paths importable
here = os.path.dirname(__file__)
repo = os.path.abspath(os.path.join(here, ".."))
workspace_root = os.path.join(repo, "qiskit-qubo-workspace")
root_src = os.path.join(repo, "src")
for p in (workspace_root, repo):
    if os.path.isdir(p) and p not in sys.path:
        sys.path.insert(0, p)

from src.qubo.solvers import QuboSolver


def planted_qubo(n, k=3, weight=1.0, seed=None):
    """Create a symmetric QUBO matrix with a planted set of k correlated
    variables. The planted set has negative pairwise weights to encourage
    selecting those variables (minimization objective).
    """
    rng = np.random.default_rng(seed)
    Q = rng.normal(scale=0.1, size=(n, n))
    Q = (Q + Q.T) / 2.0
    # zero diagonal baseline
    np.fill_diagonal(Q, 0.0)

    # choose planted clique
    planted = rng.choice(n, size=k, replace=False)
    for i in range(k):
        for j in range(i + 1, k):
            a = planted[i]
            b = planted[j]
            Q[a, b] += -abs(weight)
            Q[b, a] = Q[a, b]

    return Q, planted.tolist()


def benchmark_once(Q, solver_name, method, timeout=None):
    solver = QuboSolver(method=method)
    t0 = time.perf_counter()
    res = solver.solve(Q)
    t1 = time.perf_counter()
    elapsed = t1 - t0
    sol = res.get("solution") or res.get("bitstring")
    if sol is None:
        energy = None
        sol_str = ""
    else:
        if isinstance(sol, str):
            sol_list = [int(c) for c in sol]
        else:
            sol_list = list(map(int, sol))
        energy = float(np.dot(sol_list, np.dot(Q, sol_list)))
        sol_str = "".join(map(str, sol_list))

    return {"solver": solver_name, "method": method, "time": elapsed, "energy": energy, "solution": sol_str}


def run_bench(output_csv="bench/results_qubo.csv", sizes=(10, 20), repeats=5, planted_k=3):
    os.makedirs(os.path.dirname(output_csv), exist_ok=True)
    fieldnames = ["n", "repeat", "solver", "method", "time", "energy", "solution", "planted", "gap_to_baseline", "error"]

    with open(output_csv, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for n in sizes:
            for rep in range(repeats):
                Q, planted = planted_qubo(n, k=planted_k, weight=1.0, seed=rep + n)

                # compute baseline best by exhaustive search for small n (n<=20)
                baseline_energy = None
                if n <= 20:
                    best = None
                    best_e = math.inf
                    for mask in range(1 << n):
                        x = [(mask >> i) & 1 for i in range(n)]
                        e = float(np.dot(x, np.dot(Q, x)))
                        if e < best_e:
                            best_e = e
                            best = x
                    baseline_energy = best_e

                solvers = [
                    ("SimAnneal", "sa"),
                    ("Tabu", "tabu"),
                    ("Random", "random"),
                    ("Gurobi", "gurobi"),
                ]

                for name, method in solvers:
                    try:
                        r = benchmark_once(Q, name, method)
                    except Exception as e:
                        r = {"solver": name, "method": method, "time": None, "energy": None, "solution": "", "error": str(e)}

                    row = {"n": n, "repeat": rep, "solver": r.get("solver"), "method": r.get("method"), "time": r.get("time"), "energy": r.get("energy"), "solution": r.get("solution"), "planted": ",".join(map(str, planted))}
                    # ensure keys exist for CSV schema
                    row.setdefault("gap_to_baseline", None)
                    row.setdefault("error", None)
                    if baseline_energy is not None and r.get("energy") is not None:
                        row["gap_to_baseline"] = float(r.get("energy") - baseline_energy)
                    if "error" in r:
                        row["error"] = r.get("error")
                    writer.writerow(row)
                    f.flush()
                    tstr = f"{r.get('time'):.4f}" if r.get('time') is not None else "N/A"
                    print(f"n={n} rep={rep} {name} time={tstr} energy={r.get('energy')}")


def plot_results(csv_path, out_dir="bench"):
    try:
        import matplotlib.pyplot as plt
    except Exception as e:
        print("matplotlib not available; skipping plots.")
        return

    # read CSV and group by solver and n
    data = {}
    with open(csv_path, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                n = int(row.get("n", 0))
            except Exception:
                continue
            solver = row.get("solver") or row.get("method")
            timev = None
            try:
                timev = float(row.get("time")) if row.get("time") not in (None, "", "N/A") else None
            except Exception:
                timev = None
            energy = None
            try:
                energy = float(row.get("energy")) if row.get("energy") not in (None, "") else None
            except Exception:
                energy = None

            key = (solver, n)
            data.setdefault(key, []).append({"time": timev, "energy": energy})

    # prepare plots
    os.makedirs(out_dir, exist_ok=True)

    # plot energy boxplots per solver for each n
    solvers = sorted(list(set(k[0] for k in data.keys())))
    ns = sorted(list(set(k[1] for k in data.keys())))

    # energy plot
    plt.figure(figsize=(8, 4))
    for solver in solvers:
        series = []
        for n in ns:
            vals = [d["energy"] for d in data.get((solver, n), []) if d.get("energy") is not None]
            series.append(vals)
        # plot as lines of median
        medians = [np.median(v) if v else np.nan for v in series]
        plt.plot(ns, medians, marker="o", label=solver)
    plt.xlabel("n")
    plt.ylabel("energy (median)")
    plt.title("Solver median energy vs n")
    plt.legend()
    out1 = os.path.join(out_dir, "plot_energy.png")
    plt.tight_layout()
    plt.savefig(out1)
    plt.close()

    # time plot
    plt.figure(figsize=(8, 4))
    for solver in solvers:
        series = []
        for n in ns:
            vals = [d["time"] for d in data.get((solver, n), []) if d.get("time") is not None]
            series.append(vals)
        medians = [np.median(v) if v else np.nan for v in series]
        plt.plot(ns, medians, marker="o", label=solver)
    plt.xlabel("n")
    plt.ylabel("time (s, median)")
    plt.title("Solver median runtime vs n")
    plt.legend()
    out2 = os.path.join(out_dir, "plot_time.png")
    plt.tight_layout()
    plt.savefig(out2)
    plt.close()

    print(f"Plots written: {out1}, {out2}")


def parse_sizes(s):
    parts = [p.strip() for p in s.split(",") if p.strip()]
    return tuple(int(p) for p in parts)


def main():
    import argparse

    parser = argparse.ArgumentParser(description="QUBO solver benchmark harness")
    parser.add_argument("--sizes", default="8,10", help="Comma-separated n sizes to benchmark, e.g. 8,10,12")
    parser.add_argument("--repeats", type=int, default=3, help="Repeats per size")
    parser.add_argument("--planted", type=int, default=3, help="Planted clique size k")
    parser.add_argument("--out", default="bench/results_qubo.csv", help="Output CSV path")
    parser.add_argument("--plot", action="store_true", help="Generate PNG plots after benchmarking")
    args = parser.parse_args()

    sizes = parse_sizes(args.sizes)
    run_bench(output_csv=args.out, sizes=sizes, repeats=args.repeats, planted_k=args.planted)
    print(f"Benchmark complete. Results written to {args.out}")
    if args.plot:
        plot_results(args.out, out_dir=os.path.dirname(args.out) or "bench")


if __name__ == "__main__":
    main()
