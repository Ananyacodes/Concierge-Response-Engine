import unittest
from src.qiskit_models.circuits import create_circuit

class TestQuantumCircuits(unittest.TestCase):

    def test_create_circuit(self):
        # Test creating a simple circuit-compatible object for a QUBO problem
        qubo_matrix = [[0, -1], [-1, 0]]
        circuit = create_circuit(qubo_matrix)
        self.assertIsNotNone(circuit)
        self.assertEqual(len(circuit), 2)  # Assuming 2 qubits for the given matrix

    def test_circuit_depth(self):
        # Test the depth of the created circuit
        qubo_matrix = [[0, -1], [-1, 0]]
        circuit = create_circuit(qubo_matrix)
        self.assertGreaterEqual(circuit.depth(), 1)  # Ensure the circuit has depth

if __name__ == '__main__':
    unittest.main()
