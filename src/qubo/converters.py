"""
Classical converter utilities for QUBO problems.

The original project produced PauliSumOp objects for Qiskit. With
quantum removed, we provide a lightweight representation of the
Pauli-like operator as a list of (pauli_string, coeff) terms and an
offset. This is useful for logging, debugging, or for any classical
simulator that might consume a similar representation.
"""
import numpy as np


def qubo_to_pauli_op(Q):
    """Convert a QUBO matrix Q into a list of Z-basis terms and offset.

    Returns (terms, offset) where terms is a list of (pauli_string, coeff).
    The pauli_string uses 'I' and 'Z' characters, length = n.
    """
    Q = np.asarray(Q, dtype=float)
    if Q.ndim != 2 or Q.shape[0] != Q.shape[1]:
        raise ValueError("Q must be a square matrix")
    n = Q.shape[0]

    const = 0.0
    linear = np.zeros(n, dtype=float)
    quad = np.zeros((n, n), dtype=float)

    # Diagonal terms: Q_ii * x_i
    for i in range(n):
        const += 0.5 * Q[i, i]
        linear[i] += -0.5 * Q[i, i]

    # Off-diagonal: Q_ij * x_i x_j (i<j)
    for i in range(n):
        for j in range(i + 1, n):
            qij = Q[i, j]
            const += 0.25 * qij
            linear[i] += -0.25 * qij
            linear[j] += -0.25 * qij
            quad[i, j] += 0.25 * qij
            quad[j, i] = quad[i, j]

    terms = []
    if abs(const) > 0:
        terms.append(("I" * n, float(const)))

    for i in range(n):
        if abs(linear[i]) > 0:
            pauli = ["I"] * n
            pauli[n - 1 - i] = "Z"
            terms.append(("".join(pauli), float(linear[i])))

    for i in range(n):
        for j in range(i + 1, n):
            coeff = quad[i, j]
            if abs(coeff) > 0:
                pauli = ["I"] * n
                pauli[n - 1 - i] = "Z"
                pauli[n - 1 - j] = "Z"
                terms.append(("".join(pauli), float(coeff)))

    return terms, float(const)
