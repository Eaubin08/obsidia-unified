# Native Memory Implementation Report V0.10

**Version:** 0.10.0 · **Release:** HOLD · **Freeze:** HOLD · **Git push:** FALSE

## Result

V0.10 adds typed native-memory operations to the existing `RuntimeEngine`, `CapabilityRegistry`, and SQLite `GraphStore`. Records are stored as typed nodes in the existing `nodes` table; their references are typed edges in the existing `edges` table. Revision history uses the existing `revisions` table. No second database, runtime, orchestrator, external service, or new dependency was introduced.

Operational scope added: specialized memory records; multiscale representation and links; declared-coordinate point records, projections and same-space distance ranking; context-specific symbol interpretations; distinct ARS/ARD records; persistent Continuum context transitions; cognitive branches; method/path experience records; candidate reactivation with revision history; retention-decision records; and cumulative route-preference signals that cannot affect epistemic status.

These are UWG implementations of bounded responsibilities, **not certified recovery of an historical native engine**. They do not prove broad cognitive competence, fractal invariance, general semantic point-cloud quality, biological equivalence, or method execution.

## Integration

- Contracts: `worldgraph/native_memory_contracts.py`, re-exported by `worldgraph`.
- Runtime capabilities: `worldgraph/native_memory.py`, installed from `worldgraph/capabilities.py`.
- Public API: `WorldGraphAPI.native_memory()` in `worldgraph/public_api.py`.
- CLI: `python -m worldgraph native-memory <operation> '<JSON>'`.
- Optional loopback HTTP: `POST /v1/native-memory`, `GET /v1/native-memory/records`.
- Tests: `tests/test_native_memory_v010.py` (synthetic integration scenarios).

Operations: `record`, `get`, `list`, `project`, `neighbors`, `clusters`, `compare_fractal`, `continuum_transition`, `signal`, `signal_rank`, `reactivate`.

## Source recovery and status distinctions

The provided ZIP was readable; `zipfile.testzip()` returned no damaged member and its manifest declares six attachments. Prior V0.9 provenance reports all six SHA-256 values matching. The ZIP contains the UWG direction document, Anti-Ouroboros report, reciprocity origin account, historical method map, AVDR declaration and scientific review. It does **not** contain the separately named `1.txt`, `2.txt`, `3.txt`, or `debut-du-chantier-doctrine.txt`.

Read-only local inspection found `proto_continuum.py` (a process-local list append, no persistence/retrieval), `Continuum.py` (50-byte placeholder), and a three-row `memoire_fractale.json` example. The 34-tree candidate contains a useful registry and fragments, but also modules that are explicitly non-decision probes, empty samples, and a point-distance function returning constant `0.0`; those were not imported. V0.9 provenance already records divergent historical memory readers and a 21-axis point-cloud selector; no historical source code or private index was copied into this public repository.

## Validation

Final campaign results are recorded in `FINAL_TEST_RESULTS_V0.10.md`. Synthetic behavior is labeled synthetic; archive integrity is documentary integrity, not validation of historical implementations. See the capability matrix and limitation report before using the implementation as a cognitive authority.
