def run_experiment(qubo_problem, backend=None, shots=1024):
    """Classical fallback experiment runner.

    Returns counts or a simple summary produced by running a classical
    sampler on the QUBO. Keeps the API surface but removes quantum
    dependencies.
    """
    from src.qubo.solvers import sample_qubo_random

    Q = qubo_problem.get_matrix()
    samples = sample_qubo_random(Q, num_reads=max(1, shots // 4), seed=42)
    # Convert samples into a counts-like dict for compatibility
    counts = {}
    for bitvec, energy in samples:
        key = "".join(map(str, bitvec))
        counts[key] = counts.get(key, 0) + 1
    return counts