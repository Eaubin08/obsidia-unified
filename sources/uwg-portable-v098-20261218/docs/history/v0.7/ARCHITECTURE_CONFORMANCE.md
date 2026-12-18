# Architecture Conformance — V0.7

| Invariant | Status | Evidence |
|---|---|---|
| One runtime and orchestrator | TESTED_PASS | New alignment/revision operations route through shared CapabilityRegistry and RuntimeEngine |
| One canonical graph | TESTED_PASS | Assertions, evidence, candidate relations, and revisions persist in existing SQLite store |
| Common contracts and provenance | TESTED_PASS | Assertion/Evidence/Revision records and source IDs are used |
| Candidate alignments do not merge nodes | TESTED_PASS | `automatic_merge=false`; dedicated negative tests |
| Comparisons do not resolve truth automatically | TESTED_PASS | `automatic_resolution=false`; review required for contradictions |
| Old revision state remains available | TESTED_PASS | Revision proposal adds a candidate and history entry; it does not overwrite prior assertion |
| HTTP optional and loopback restricted | TESTED_PASS | Existing API guard retained; revision-history route exercised over loopback |
| No Obsidia/runtime dependency | TESTED_PASS | No external service or Obsidia startup required |
| No external repository modifications or GitHub push | TESTED_PASS | Work confined to target workspace; no push performed |

No additional architecture exception was introduced in V0.7.
