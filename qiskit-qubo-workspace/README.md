 # QUBO Workspace

 This project provides a framework for formulating and solving Quadratic Unconstrained Binary Optimization (QUBO) problems. It includes modules for defining QUBO problems, converting them to various formats, and solving them using pluggable solvers (classical by default).

## Project Structure

- **src/qubo**: Contains the core functionality for QUBO problems.
  - `problem.py`: Defines the `QuboProblem` class.
  - `converters.py`: Functions for converting QUBO problems.
  - `solvers.py`: Defines the `QuboSolver` class for solving QUBO problems.

- **src/qiskit_models**: Compatibility helpers and mock circuit builders (no Qiskit required).
  - `circuits.py`: Functions for creating quantum circuits.
  - `operators.py`: Classes for quantum operators.

- **src/experiments**: Contains scripts for running experiments.
  - `run_experiment.py`: Function to execute QUBO problems on quantum hardware or simulators.

- **src/utils**: Utility functions for various tasks.
  - `helpers.py`: Provides helper functions for data formatting and logging.

- **notebooks**: Jupyter notebooks for demonstration and exploration.
  - `demo.ipynb`: Demonstrates the usage of the QUBO workspace.
  - `qubo_exploration.ipynb`: Explores different QUBO problems and their solutions.

- **examples**: Example scripts for using the workspace.
  - `sample_qubo_run.py`: Example of setting up and solving a sample QUBO problem.

- **tests**: Unit tests for the project.
  - `test_qubo.py`: Tests for `QuboProblem` and `QuboSolver`.
  - `test_circuits.py`: Tests for quantum circuits.

## Installation

To install the required packages, you can use either `requirements.txt` or `environment.yml`.

### Using requirements.txt

```bash
pip install -r requirements.txt
```

### Using environment.yml

```bash
conda env create -f environment.yml
```

## Usage

1. Define a QUBO problem using the `QuboProblem` class.
2. Convert the problem to the desired format using the functions in `converters.py`.
3. Solve the problem using the `QuboSolver` class.
4. Optionally, run experiments using the `run_experiment` function.

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any enhancements or bug fixes.

## License

This project is licensed under the MIT License. See the LICENSE file for more details.