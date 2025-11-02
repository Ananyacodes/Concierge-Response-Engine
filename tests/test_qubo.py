from src.qubo.problem import build_qubo
import numpy as np

def test_build_qubo_shape():
    scores = [0.1,0.2,0.3]
    sims = np.zeros((3,3))
    Q = build_qubo(scores, sims)
    assert Q.shape == (3,3)
