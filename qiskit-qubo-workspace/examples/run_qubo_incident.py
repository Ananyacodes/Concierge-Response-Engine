"""Example pipeline: synthesize simple auth logs, run preproc -> QUBO -> enrichment -> summary."""
import random
from src.stream.preproc import tokenize_raw, feature_hash
from src.stream.correlation import run_window_solver
from src.enrichment.enrich import enrich_alert
from src.llm.summary_stub import summarize_alert


def synth_auth_events(n=10):
    events = []
    for i in range(n):
        events.append({
            "ts": f"2025-11-02T12:00:{i:02d}Z",
            "host": f"srv{random.randint(1,3)}",
            "user": f"user{random.randint(1,10)}",
            "raw": f"login attempt {i}"
        })
    return events


def pipeline_demo():
    events = synth_auth_events(8)
    features = []
    for e in events:
        toks = tokenize_raw(e["raw"])
        features.append(feature_hash(toks, dim=16))

    res = run_window_solver(features)
    alert = {"title": "suspected_campaign", "score": 0.8, "hosts": ["srv1","srv2"]}
    enriched = enrich_alert(alert)
    summary = summarize_alert(enriched)
    print("QUBO solver result:", res)
    print("Enriched alert:", enriched)
    print("Summary:", summary)


if __name__ == "__main__":
    pipeline_demo()
