# Capability matrix V0.12

| Capability | State | Evidence / boundary |
|---|---|---|
| Single runtime/entry/shared graph | TESTED_PASS | Full suite; canonical `WorldGraphRequest` |
| Dynamic gap discovery | TESTED_PASS | 20 planning prompts and unit/integration tests; heuristic completeness unmeasured |
| Dynamic path planning | TESTED_PASS | Graph relation sequences, methods, sources; no composed facts asserted |
| Optional source acquisition | TESTED_PASS | 8 final real API calls; bounded and opt-in |
| Source allowlist isolation | TESTED_PASS | Regression test and real Wikidata call; no global allowlist widening |
| Method selection | PARTIAL | Existing doctrine catalog candidates; no expert grade/execution |
| Perspective changes | PARTIAL | Explicit field mapping only; no arbitrary valid transform discovery |
| 15 dimensions | TESTED_PASS | Optional reasoned subset returned; not a mandatory sequence |
| Stigmergic route preference | TESTED_PASS | Persisted success/failure signals, decay; not truth/biological simulation |
| Dynamic Anti-Ouroboros | PARTIAL | Analyzed during acquisition; no automatic semantic paraphrase/reorientation controller |
| Real multidomain graph enrichment | PARTIAL | Source-backed candidates across 8 tags; lexical and metadata noise remains |
| Held-out accuracy | BLOCKED | No independent answer key/annotator protocol executed |
| A/B retrieval comparison | TESTED_PASS | Baseline 0 records vs enriched 50; no accuracy gain established |
| Configs C/D/E comparison | NOT_IMPLEMENTED | No runtime controls to disable native memory or dynamic exploration cleanly |
| Restart/persistence | TESTED_PASS | Prior restart tests + existing suite; new dynamic artifacts persisted |
| Public API/CLI/HTTP | TESTED_PASS | Integration test exercises CLI and local HTTP route |
| Corpus goal 1k?5k unique entities / 5k?25k relations | PARTIAL | Raw graph counts cannot be interpreted as validated unique facts |
