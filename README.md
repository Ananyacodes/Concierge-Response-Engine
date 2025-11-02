# Concierge-Response-Engine

Concierge-Response-Engine is a lightweight QUBO tooling and benchmarking framework that evaluates classical solvers for combinatorial optimization problems. It provides QUBO converters, multiple solver backends (simulated annealing, Tabu search, and an optional Gurobi adapter), a reproducible benchmark harness and an automated rich report generator that emits CSV, PNG and interactive HTML artifacts.

This repository is intended for researchers and engineers who want a portable, classical baseline for QUBO-style problems, reproducible benchmarking, and quick visual reporting for solver comparisons.

## Why this project exists

Modern optimization and research in hybrid quantum-classical methods often needs a strong, well-documented classical baseline. This project was created to:

- Provide a compact, reproducible infrastructure for generating and benchmarking QUBO problems.
- Offer multiple, pluggable solver backends to compare performance and behavior.
- Produce publication-friendly artifacts (CSV, plots, and interactive HTML) and integrate them into CI workflows.

## Key features

- QUBO utilities and converters to build problem instances.
- Solver implementations: simulated annealing, Tabu search, random baseline, and an optional Gurobi adapter (requires `gurobipy` and a license).
- Reproducible benchmark harness (`bench/qubo_benchmark.py`) with CLI for sizes, repeats and output paths.
- Rich report generator (`bench/generate_rich_report.py`) that writes summary JSON/CSV, static boxplots, interactive Plotly HTML (if installed), and a final `bench/report_rich.html` viewer with an interactive table.
- Tests and example scripts under `examples/` and `tests/`.

## Repository layout (top-level)

- `bench/` - benchmark scripts, CSV results and generated report artifacts.
- `src/qubo/` - QUBO problem utilities, converters, and solver implementations.
- `examples/` - small runnable examples demonstrating usage.
- `notebooks/` - Jupyter notebooks for interactive visualization.
- `tests/` - unit tests.
- `requirements.txt` - recommended Python dependencies for core operation.

## Requirements

The project is primarily Python-based. For basic usage the following are recommended (see `requirements.txt`):

- Python 3.10+ (the environment used for development may vary)
- numpy
- matplotlib

Optional packages for enhanced reports and statistics:

- pandas (faster CSV handling and nicer tables)
- plotly (interactive plots: `plot_*_interactive.html`)
- scipy (pairwise statistical tests)
- gurobipy (optional solver adapter; requires a Gurobi license)

Install recommended packages with:

```powershell
python -m pip install -r requirements.txt
```

Install optional extras as needed, for example:

```powershell
python -m pip install pandas plotly scipy
```

## Quickstart - run a benchmark

From the repository root, produce a sample benchmark CSV and static plots:

```powershell
python bench/qubo_benchmark.py --sizes 8,10,12 --repeats 3 --out bench/results_qubo_sample.csv --plot
```

This will write a CSV to `bench/results_qubo_sample.csv` and static plots such as `bench/plot_energy.png` and `bench/plot_time.png`.

## Generate the rich report

After producing benchmark CSV(s), generate the richer report (summary JSON/CSV, boxplots and interactive HTML):

```powershell
python bench/generate_rich_report.py
```

By default the script looks for `bench/results_qubo_large.csv`, falling back to `bench/results_qubo_expanded.csv` and `bench/results_qubo_cli.csv`. It writes files into `bench/`: `stats_summary.json`, `stats_summary.csv`, `plot_energy_box.png`, `plot_time_box.png`, `plot_energy_interactive.html`, `plot_time_interactive.html`, and `report_rich.html`.

Notes:
- If `plotly` is not installed, the interactive HTML pages are replaced with a small fallback HTML that shows static PNGs.
- If `scipy` is installed, the enriched report will include pairwise statistical comparisons (Wilcoxon or Mann-Whitney) where applicable.

## Using solvers

Solvers live under `src/qubo/` and present a small API to evaluate a QUBO instance. The primary solver implementations are:

- Simulated annealing (portable pure-Python)
- Tabu search (portable pure-Python)
- Random baseline
- Gurobi adapter (optional)

Refer to `examples/sample_qubo_run.py` and `src/qubo/solvers.py` to see how to call the solvers programmatically.

## Running tests

Unit tests are available under `tests/`. Run them with pytest:

```powershell
python -m pytest -q
```

## CI

A GitHub Actions workflow is included under `.github/workflows/` which runs unit tests and a small benchmark smoke test, and uploads `bench/` artifacts. If you modify the report generator, consider adding a lightweight smoke test that generates artifacts from a tiny, deterministic CSV to avoid long CI benchmarks.

## Contributing

- Keep changes small and focused. If adding a new solver backend, add tests and a short example in `examples/`.
- Avoid adding emojis to the repository or documentation (project rule).
- Add code comments only to explain complex logic. Do not add frivolous inline comments; keep code readable and self-explanatory where possible.

## Troubleshooting

- If an interactive HTML is blank, confirm `plotly` is installed and that the `plot_*_interactive.html` file exists in `bench/`.
- If Gurobi usage fails, ensure `gurobipy` is available and your license is valid.

## License

This repository does not include a formal license file by default. If you intend to open-source the project, add a `LICENSE` file (for example, MIT or Apache 2.0) and document it here.

## Contact

For local development questions or to request features, open an issue or pull request in the repository.
