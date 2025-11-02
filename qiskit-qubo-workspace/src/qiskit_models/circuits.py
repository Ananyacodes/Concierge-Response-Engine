"""
Circuit helpers (quantum removed).

Provide lightweight fallbacks so the rest of the codebase can import
`create_circuit` and `hardware_efficient_ansatz` without requiring Qiskit.
"""


def hardware_efficient_ansatz(num_qubits, reps=1):
    # Placeholder; real ansatz removed with Qiskit.
    return None


class _MockCircuit:
    def __init__(self, n):
        self._n = n

    def __len__(self):
        return self._n

    def depth(self):
        return 1


def create_circuit(qubo_matrix):
    n = len(qubo_matrix)
    return _MockCircuit(n)