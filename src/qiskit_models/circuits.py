"""
Lightweight circuit utilities (quantum removed).

This module used to provide Qiskit circuit builders. To keep the
repository free of quantum dependencies while preserving the public
API, we implement small fallbacks that provide the shapes used by the
rest of the codebase (e.g., a mock circuit object with `.depth()` and
`__len__()` methods).
"""


def hardware_efficient_ansatz(num_qubits, reps=1):
    # No-op placeholder for a hardware-efficient ansatz.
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
