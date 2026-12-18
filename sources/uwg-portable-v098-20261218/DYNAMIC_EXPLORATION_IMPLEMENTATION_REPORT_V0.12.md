# Dynamic Exploration ? implementation V0.12

**State:** IMPLEMENTED; selected paths and live acquisitions exercised. **Release:** HOLD.

## Runtime integration

The new capability is registered as `dynamic_exploration.*` in the existing capability registry. Public Python, CLI (`dynamic-explore`) and optional HTTP (`POST /v1/exploration/dynamic/{action}`) dispatch through `WorldGraphRequest` and the existing runtime/store. There is no second graph or runtime.

`discover` retrieves existing cross-memory records, records explicit `KnowledgeGap` candidates, activates only relevant doctrine dimensions, searches the existing method catalog, composes bounded sequences of existing graph relations without asserting composite facts, ranks curated source profiles, and persists path candidates. `run` performs external acquisition only with `allow_acquisition=true`; it calls the existing `world.query` acquisition/comprehension pipeline. Dynamic hosts are allowlisted for the selected request only. `progress`, `reorient`, `resume`, and `perspective` are registered.

The 15 dimensions are optional; relevance is rule-selected and the reason is retained. Branching is limited by configurable computational budgets, not by a doctrinal maximum.

## Evidence

- V0.12 targeted tests: 10 new tests; included in final suite.
- Full suite: 115 passed, 1 skipped, 0 failed (after the allowlist regression fix; final rerun recorded in `FINAL_TEST_RESULTS_V0.12.md`).
- Eight live, bounded API acquisitions across physics, mathematics, biology, ecology, history, environment, linguistics and a cross-domain science query; actual providers and persisted counts are in `REAL_ACQUISITION_REPORT_V0.12.md`.
- Twenty held-out prompts exercised through planning only; no answer key was exposed; no accuracy score claimed.
- A/B graph comparison changed retrieved-record count from 0 to 50 and path candidates from 12 to 28 for the selected question. This is a retrieval/structure difference, not measured answer accuracy.

No release promotion, Git push, or external repository modification occurred.

