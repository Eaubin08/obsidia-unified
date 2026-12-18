# Capability Matrix — V0.8

## V0.10 native memory

See `NATIVE_MEMORY_CAPABILITY_MATRIX_V0.10.md` for detailed status. V0.10 adds typed native-memory graph records, multiscale structures, declared-space point-cloud projections, contextual symbols, distinct ARS/ARD records, Continuum transitions, method/path records, revisions and route-preference signals. Validation: 90 passed, 1 skipped in 12.26s; synthetic-only for the new native-memory scenarios. Historical-engine recovery and semantic efficacy remain blocked/not implemented as specified in the V0.10 matrix.

| Capability | Status | Current evidence and boundary |
|---|---|---|
| V0.7 package/runtime/graph interfaces retained | TESTED_PASS | Regression suite; shared RuntimeEngine and SQLite store |
| Exploration lifecycle start, step, stop, resume, trace and listing | TESTED_PASS | Canonical RuntimeEngine scenarios; restart fixture |
| Structured trajectory/path/hypothesis/obstacle/outcome/revision records | TESTED_PASS | V0.8 scenario suite and graph persistence |
| Reciprocal relation candidate | TESTED_PASS | `CAUSES` → reverse `CAUSED_BY` inquiry; no symmetry claim |
| Multiscale structural comparison | TESTED_PASS | Synthetic graph comparison; correspondence candidate only |
| Source ancestry dependency analysis | TESTED_PASS | Three documents, one declared primary root; unknown independence retained |
| Real-world citation-lineage extraction | NOT_IMPLEMENTED | No general citation parser; only declared parent IDs and `DERIVED_FROM` edges |
| Relation-cycle detection | TESTED_PASS | Physical cycle preserved and classified separately |
| Cognitive dependency-cycle candidate | TESTED_PASS | Explicit cyclic step-dependency annotation fixture |
| Repeated exact path and blocker detection | TESTED_PASS | Fingerprint and obstacle code scenarios |
| Natural-language paraphrase repetition detection | NOT_IMPLEMENTED | No broad semantic equivalence is inferred |
| Bounded reorientation suggestions | TESTED_PASS | Recommendations returned; no automatic route execution |
| Human orientation and resume | TESTED_PASS | Pending review, recorded decision, resumed trace |
| Human-stop reason and restart recovery | TESTED_PASS | SQLite close/reopen scenario |
| HTTP route through shared registry | TESTED_PASS | Loopback integration test |
| CLI canonical entry | TESTED_PASS | `python -m worldgraph status` and `ask --mode explore` |
| Fifteen protocol dimensions | BLOCKED | No effective definition located in repository docs; names/rules intentionally not invented |
| General fractal inference across arbitrary domains | PARTIAL | Explicit scale labels and finite graph-structure comparison only |
| Independence proof from provider diversity | NOT_IMPLEMENTED | Distinct roots/groups remain candidates, never proof |
| Automatic truth promotion, relation deletion, route execution | NOT_IMPLEMENTED | Deliberately absent |

## V0.9 doctrinal recovery

| Capability | Status | Evidence / boundary |
|---|---|---|
| Archive ZIP integrity and six manifest hashes | TESTED_PASS | `zipfile.testzip()` clean; 6 of 6 SHA-256 values matched. |
| Exact fifteen optional questions | TESTED_PASS | `doctrine.dimensions`, CLI and API; fixed by Director V1 source hash. |
| Sourced original-method catalog | TESTED_PASS | Fifteen MethodRecords auto-seeded in shared SQLite graph with six hash references; all candidate status. |
| Candidate relations between methods | TESTED_PASS | Six typed `RelationRecord` links; no method/entity merges. |
| Open relationship-derived paths | TESTED_PASS | Persisted Path/Step records; configurable depth and execution budget, no fixed conceptual branch ceiling. |
| Method reuse candidate lookup | TESTED_PASS | Deterministic catalog retrieval; transfer applicability not inferred. |
| Existing V0.8 reciprocal/fractal/Anti-Ouroboros | TESTED_PASS | Existing regression suite passes; implementations retained. |
| ARS / ARD operational memory | MISSING_NATIVE_IMPLEMENTATION | Archive provides short conceptual distinction, not executable specification/source. |
| Native fractal memory / point clouds / symbolic Chinese representation | BLOCKED | No reusable native implementation/specification in the supplied archive; UWG V0.8 graph remains distinct. |
| Ant/bee stigmergic runtime | NOT_IMPLEMENTED | Historical inspiration only; no algorithm or benchmark recovered. |
| General semantic open-path discovery | PARTIAL | Current path expansion traverses existing edges only. |
| Human-supplied new drawing/method integration | PARTIAL | Existing human orientation can choose options; unstructured artifact ingestion is not added here. |

## V0.11 — activation additions

| Capability | Status | Notes |
|---|---|---|
| Shared runtime cross-memory activation | IMPLEMENTED | Canonical `WorldGraphRequest(mode=activate_memory)` and registry |
| Typed cross-memory retrieval | IMPLEMENTED | Shared SQLite graph; retrieval tested by V0.11 integration scenarios |
| Context comparison and provenance | IMPLEMENTED | Explicit anchors and existing lineage; no automatic merge |
| Candidate multimemory synthesis | IMPLEMENTED | Reuses existing synthesis path; broad quality not benchmarked |
| Fractal, point, symbolic, ARS/ARD, Continuum retrieval | IMPLEMENTED | Specialized existing record kinds and operations |
| Methods and paths | IMPLEMENTED | Existing method-transfer and path records reused |
| Empirical four-domain real-knowledge coverage | BLOCKED | No external acquisitions; local doctrinal records only |
| Paraphrase-level duplicate detection | PARTIAL | No general semantic duplicate detector |
