# Capability Matrix — V0.7

Status meanings: `TESTED_PASS` = exercised by current run; `IMPLEMENTED` = present without current dedicated execution; `PARTIAL` = real but bounded; `BLOCKED` = unable to demonstrate; `NOT_IMPLEMENTED` = absent.

| Capability | Status | Evidence / boundary |
|---|---|---|
| Single runtime, shared SQLite graph, canonical CLI | TESTED_PASS | Regression suite, full CLI-backed scenarios |
| Structured assertion provenance and excerpts | TESTED_PASS | V0.7 tests and live artifact |
| Unit conversion and dimension checks | TESTED_PASS | Temperature, speed, length; incompatible dimensions rejected |
| Candidate semantic assertion alignment | TESTED_PASS | Alias/context-aware; no automatic identity merge |
| Concept alignment without lexical-only merge | TESTED_PASS | False-friend test |
| Source confrontation | TESTED_PASS | Real NIST/BIPM agreement candidate; NASA/USGS context difference |
| Real factual contradiction | BLOCKED | No contradiction observed in the four real sources; synthetic comparison tests are separate |
| Revision proposals preserving prior state/history | TESTED_PASS | Revision tests; old record retained |
| Revision-history read via Python capability | TESTED_PASS | Public API + capability registry |
| Revision-history HTTP GET | TESTED_PASS | Loopback integration test for `/v1/assertions/revisions` |
| Cumulative alignment behavior | PARTIAL | One synthetic held-out case improves 0 to 1 correct candidate; no broad accuracy claim |
| Multisource source-independence assessment | PARTIAL | Declared groups distinguish candidates; independence is not proven |
| General open-domain semantic extraction | PARTIAL | Deterministic patterns; not general natural-language understanding |
| Broad factual contradiction benchmark | NOT_IMPLEMENTED | Requires a curated independent evaluation set |
| Automatic truth promotion / merge | NOT_IMPLEMENTED | Intentionally prohibited by design |
| Public HTTP service by default | NOT_IMPLEMENTED | Explicitly disabled; loopback opt-in only |
