# Q-Insight SOC Implementation Plan

This document maps the SOC program (data architecture, detection, analyst workflows, optimization) onto the current repository. It contains actionable stubs and example code to accelerate prototyping.

## Goals
- Tiered storage: Hot (SSD, 30 days) + Cold (Object store, 7 years)
- Columnar cold storage: Parquet with zstd/snappy
- Data catalog + unified query layer (Trino/Presto)
- Streaming detection (Flink/ksqlDB) with QUBO-based correlation
- ML detection (Isolation Forest, Autoencoders) and graph-based detection
- Analyst automation: enrichment, LLM summaries, SOAR playbooks

## Phase mapping

Phase 0 — Data Foundation (Weeks 0–4)
- Implement `src/ingest/storage.py` (hot/cold writers) and `scripts/retention.ps1`.
- Create `docs/data_catalog.yaml` describing ingested event types and OCSF mapping.

Phase 1 — Unified Query & Quality (Weeks 1–4)
- Provide `docs/integration.md` snippets for Trino and connector configs.
- Add `src/utils/data_quality.py` (basic schema & null checks).

Phase 2 — Detection & Analytics (Weeks 5–8)
- Streaming stubs in `src/stream/` to show event pre-processing and QUBO window assembly.
- Example notebooks for ML baselines (isolation forest/autoencoder) under `notebooks/`.

Phase 3 — Analyst Workflows (Weeks 9–12)
- Enrichment & LLM summary stubs in `src/enrichment/` and `src/llm/`.
- Playbooks under `playbooks/` and runner script `scripts/execute_playbook.py`.

Phase 4 — Optimization & Scale (Weeks 13–16)
- Benchmarks under `bench/` and scripts for index optimization and cost tagging.

## Quick wins (first 2 weeks)
- `examples/run_qubo_incident.py` demonstrates ingest -> QUBO correlation -> enrichment -> summary.

## Where to start
1. Implement ingest/storage and retention scripts.
2. Wire a streaming preproc that writes feature batches to hot store.
3. Implement QUBO window builder and call `src.qubo.solvers.QuboSolver`.

## References
- OCSF: https://www.ocsf.io/
- Trino: https://trino.io/
- MinIO: https://min.io/
