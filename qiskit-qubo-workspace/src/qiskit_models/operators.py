class QuantumOperator:
    def __init__(self, name, matrix):
        self.name = name
        self.matrix = matrix

    def apply(self, state):
        # Apply the quantum operator to a given quantum state
        pass

class PauliX(QuantumOperator):
    def __init__(self):
        super().__init__("Pauli-X", [[0, 1], [1, 0]])

class PauliY(QuantumOperator):
    def __init__(self):
        super().__init__("Pauli-Y", [[0, -1j], [1j, 0]])

class PauliZ(QuantumOperator):
    def __init__(self):
        super().__init__("Pauli-Z", [[1, 0], [0, -1]])