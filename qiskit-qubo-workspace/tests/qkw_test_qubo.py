import unittest
from src.qubo.problem import QuboProblem
from src.qubo.solvers import QuboSolver

class TestQubo(unittest.TestCase):

    def setUp(self):
        self.qubo_problem = QuboProblem()
        self.qubo_solver = QuboSolver()

    def test_qubo_problem_setup(self):
        # Example test for setting up a QUBO problem
        self.qubo_problem.set_parameters([[1, -1], [-1, 2]])
        self.assertEqual(self.qubo_problem.get_parameters(), [[1, -1], [-1, 2]])

    def test_qubo_solver_solution(self):
        # Example test for solving a QUBO problem
        self.qubo_problem.set_parameters([[1, -1], [-1, 2]])
        solution = self.qubo_solver.solve(self.qubo_problem)
        self.assertIsNotNone(solution)

if __name__ == '__main__':
    unittest.main()
