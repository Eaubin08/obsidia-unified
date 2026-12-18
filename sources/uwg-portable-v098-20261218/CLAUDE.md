# CLAUDE Instructions — Universal World Graph

- Read and follow `AGENTS.md` and `docs/PERSISTENCE_DOCTRINE.md`.
- **Canonical Storage Path**: `data/canonical/worldgraph.sqlite3` (manifest: `data/canonical/manifest.json`, revisions: `data/canonical/revisions/`).
- **Mandatory Rules**:
  - Open and enrich `data/canonical/worldgraph.sqlite3` cumulatively and transactionally; resume persisted cursors and prior results.
  - Never create per-version full SQLite copies in `artifacts/v0.xx/` (`uwg_v0xx_candidate.sqlite3` or `uwg_v0xx_final_checkpoint.sqlite3`).
  - Never rebuild the full memory per pass; keep `artifacts/v0.xx/` for reports, metrics, receipts, registries, tests, and resume queues.
  - Never delete files containing unintegrated unique data or active WAL/SHM files.
  - Preserve `KX108` authority unchanged; do not rebuild Obsidia engines; keep `FREEZE=HOLD` and `RELEASE=HOLD`.
  - **Unified Production Entrypoints (V0.86+)**: `RuntimeEngine`, `CLI`, and `HTTP` resolve exclusively to `CANONICAL_DB_PATH` (`data/canonical/worldgraph.sqlite3`); legacy `data/worldgraph.sqlite3` is forbidden and `WORLDGRAPH_DB` cannot divert production storage (test isolation only).
