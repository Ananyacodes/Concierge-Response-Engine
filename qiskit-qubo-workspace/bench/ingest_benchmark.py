"""Very small ingest benchmark harness.

Measures how many synthetic events per second can be tokenized and hashed.
"""
import time
from src.stream.preproc import tokenize_raw, feature_hash


def run_benchmark(n_events=10000):
    start = time.time()
    for i in range(n_events):
        s = f"login attempt {i}"
        toks = tokenize_raw(s)
        _ = feature_hash(toks, dim=64)
    dt = time.time() - start
    print(f"Processed {n_events} events in {dt:.2f}s ({n_events/dt:.0f} evt/s)")


if __name__ == '__main__':
    run_benchmark(20000)
