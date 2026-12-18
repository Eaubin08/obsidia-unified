# Architecture Conformance — V0.8

> Historical V0.8 assessment retained; V0.9 assessment follows.

## V0.10 native memory

**TESTED_PASS:** specialized records are registered on the existing capability registry, use the same `RuntimeContext` and `GraphStore`, and persist as typed nodes/edges/revisions in the existing SQLite schema. Python API, CLI and optional loopback HTTP route to those central capabilities. No second runtime/database or schema migration was introduced. Restart test confirms records and revision history are recoverable. See `NATIVE_MEMORY_ARCHITECTURE_V0.10.md` and `FINAL_TEST_RESULTS_V0.10.md`.

**PARTIAL:** specialized representations provide useful structures, but do not implement general fractal cognition, semantic embeddings, comprehensive symbol interpretation, full historical ARS/ARD semantics, automated retention dependency closure, or a biological coordination model. Historical source files were inspected read-only and were not imported.

| Invariant | Status | Evidence |
|---|---|---|
| One runtime/orchestrator | TESTED_PASS | New operations registered into existing capability registry and entered through `world.query` |
| One canonical SQLite graph | TESTED_PASS | Exploration records are typed nodes and edges in existing store; restart scenario |
| One canonical entry | TESTED_PASS | `WorldGraphRequest(mode="explore", context.exploration_action=...)`; CLI and HTTP delegate to it |
| Common versioned contracts | TESTED_PASS | V0.8 contracts use shared schema version and serializer; package version 0.8.0 |
| V0.7 capabilities retained | TESTED_PASS | Full regression suite |
| Native graph cycles preserved | TESTED_PASS | No cycle deletion; physical cycle fixture survives |
| Epistemic caution | TESTED_PASS | Findings and outcomes are candidates; no automatic truth promotion |
| Human governance | TESTED_PASS | Review response required before review-based resume |
| No auto network fetch in structured exploration actions | TESTED_PASS | Action branch rejects attached URLs/files; acquisition remains a separate authorized request |
| No Obsidia dependency or changes | TESTED_PASS | Runtime opens with SQLite/local configuration only; no external repo edited |
| No GitHub push or release promotion | TESTED_PASS | No push performed; FREEZE/RELEASE remain HOLD |

Schema changes are additive records stored in the existing generic graph tables. No migration of V0.7 data was necessary. V0.7 reports and README were copied to `docs/history/v0.7/` before replacing current-version reports.

## V0.9 assessment

| Invariant | Status | Evidence |
|---|---|---|
| Single runtime / canonical registry | TESTED_PASS | Doctrine handlers register in `RuntimeEngine.registry`; constructor bootstrap is idempotent and uses the same SQLite graph. |
| Shared graph | TESTED_PASS | Method records, archive references, optional dimensions, method links and exploration paths use existing `nodes`/`edges`. |
| Contract reuse | TESTED_PASS | Existing `MethodRecord`, `ExplorationPath`, `ExplorationStep`, `RelationRecord`; no schema migration. |
| Open paths | TESTED_PASS | Relationship-derived branches persist; conceptual branch limit is `None`; finite depth/operation budget are explicit. |
| Exact fifteen dimensions | TESTED_PASS | Output compared in unit test and available in CLI/API; optional prompts only. |
| Version/package | TESTED_PASS | Source and installed metadata report `0.9.0`. |
| Native memory recovery | BLOCKED / MISSING_NATIVE_IMPLEMENTATION | Archive describes historical concepts but supplies no native source code or full operational specs. |
| New HTTP doctrine routes | TESTED_PASS | GET dimensions and POST methods exercised over existing optional loopback server. |
| No external dependency / no Obsidia dependency | TESTED_PASS | Free dependency set unchanged; no external repository touched. |

Known boundary: `open_paths` enumerates stored graph edges. It does not implement unconstrained semantic relation generation, geometric point clouds, or complete fractal inference.

## V0.11 conformance

The new memory activation capability is a registry-installed component of the V0.10 central runtime. It uses the existing SQLite graph, existing typed native-memory records, provenance lineage and synthesis capability. `WorldGraphRequest(mode=activate_memory)` remains the single canonical request entry; Python, CLI and optional HTTP route through the same engine. No second graph, runtime, memory database, mandatory HTTP service, Obsidia dependency, or acquisition side effect was introduced. Activation source URLs/files are rejected and must use the separately authorized acquisition operation. See V0.11 reports for limits and tested evidence.
