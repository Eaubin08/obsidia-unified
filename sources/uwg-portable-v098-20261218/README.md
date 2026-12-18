# Universal World Graph

## Runtime V0.13

V0.13 adds registered interpreters for selected structured public-source schemas, typed source interpretations, cautious origin/independence analysis, non-destructive auditing of the V0.12 graph, and source-linked grounded answers with abstention. Live validation exercised GBIF taxonomy plus OpenAlex and Crossref bibliographic metadata. It did not establish general scientific extraction accuracy or independent corroboration; see `CAPABILITY_MATRIX_V0.13.md` and `V0.13_LIMITATIONS.md`.

## Runtime V0.12

UWG is a local provenance-first knowledge runtime: one canonical Python entry, one orchestrator, a shared typed SQLite graph, and a common capability registry. V0.12 adds bounded graph-guided exploration planning, explicit knowledge gaps, optional public-source acquisition through the existing `world.query` pipeline, source-path feedback, and human reorientation. The dynamic source allowlist is scoped to the selected acquisition and does not widen general acquisition permissions.

```powershell
python -m worldgraph status
python -m worldgraph ask "Investigate a system" --mode explore --context-json '{"exploration_action":"start","payload":{"domain":"systems","directions":["forward","reverse"]}}'
python -m worldgraph doctrine dimensions
python -m worldgraph doctrine methods "reciprocity" --limit 5
python -m worldgraph native-memory record '{"category":"representation","label":"example","payload":{"epistemic_status":"candidate"}}'
python -m worldgraph ask "Investigate a system" --mode activate_memory --context-json '{"memory_activation":{"persist":false}}'
```

Structured exploration actions use `mode=explore` and `context.exploration_action` through the same `WorldGraphRequest`. Python consumers use `WorldGraphAPI`; optional loopback HTTP routes to that same capability registry. HTTP stays disabled unless explicitly enabled and remains loopback-only. `exploration.open_paths` persists graph-derived branches under a configurable execution budget; there is no conceptual path ceiling.

## V0.8 interpretation boundaries

- Reciprocal predicates are a finite curated map. The reverse query remains a candidate and is not assumed symmetric.
- Multiscale comparison examines explicit graph structures and emits candidate correspondence only; no scale invariance is presumed.
- Ouroboros persists typed explorations, paths, steps, hypotheses, obstacles, outcomes, revisions and traces as nodes in the existing graph.
- Anti-Ouroboros distinguishes directed relation cycles from declared reasoning-dependency cycles. Exact fingerprints detect repeated steps; paraphrase equivalence is not inferred.
- Source ancestry follows declared `parent_source_ids` and `DERIVED_FROM` relations. It does not infer citation lineage from arbitrary article prose. Different declared roots still do not prove independent corroboration.
- The fifteen questions are sourced from the supplied UWG Director V1 archive, optional rather than sequential, and available through the doctrine API/CLI.
- At the V0.9 baseline, historical notes distinguished design, autobiographical origin, proposal and verified implementation; the native-memory families below were unimplemented or underspecified at that point.

## V0.10 native memory boundaries

- Specialized records use the same SQLite graph and central capability registry; they do not create a second memory backend.
- Point distances are geometric only within a declared coordinate space and matching axes/units; they are not semantic evidence.
- Symbols retain separate contextual interpretations; ARS and ARD remain distinct record kinds.
- Continuum transitions preserve prior contexts. Collective signals rank route preferences only and cannot validate claims.
- Historical local fragments were inspected but were not represented as a recovered operational engine. See `NATIVE_MEMORY_IMPLEMENTATION_REPORT_V0.10.md` and the per-capability reports.

## V0.11 activation boundaries

- Cross-memory activation consults existing typed records and graph edges; lexical matching only proposes seeds, and graph association does not establish semantic relevance.
- Activation does not perform source acquisition. Use the existing separately authorized acquisition request before activating newly acquired material.
- Cross-memory reasoning preserves divergent records and provenance; shared documentary roots are not independent corroboration. Synthesis remains candidate and source-linked.
- Geometric closeness is limited to declared compatible spaces and is never semantic proof. Continuum contexts are retrieved without replaying prior actions.

## Status and reports

- Package: `0.13.0`.
- `FREEZE=HOLD`, `RELEASE=HOLD`, `KX108_AUTHORITY=UNCHANGED`.
- No Obsidia runtime dependency, paid cloud model, or automatic GitHub push.
- V0.7 reports were copied to `docs/history/v0.7/` before the current reports were updated.
- See `IMPLEMENTATION_REPORT.md`, `CAPABILITY_MATRIX.md`, `FINAL_TEST_RESULTS.md`, `ARCHITECTURE_CONFORMANCE.md`, `RECIPROCITY_REPORT.md`, `FRACTAL_INFERENCE_REPORT.md`, `OUROBOROS_ANTI_REPORT.md`, `SOURCE_INDEPENDENCE_REPORT.md`, `EXPLORATION_PERSISTENCE_REPORT.md`, and `LIMITATIONS_REPORT.md`.
- V0.10 reports: `NATIVE_MEMORY_IMPLEMENTATION_REPORT_V0.10.md`, `NATIVE_MEMORY_ARCHITECTURE_V0.10.md`, `NATIVE_MEMORY_CAPABILITY_MATRIX_V0.10.md`, `FINAL_TEST_RESULTS_V0.10.md`, plus per-capability reports for fractal, point-cloud, symbolic, ARS/ARD, Continuum, bio-inspired, method and path memory.


## V0.12 dynamic exploration boundaries

- `dynamic_exploration.discover` retrieves current graph knowledge, records gaps, selects applicable doctrine dimensions and methods, and proposes graph/source paths. It does not assert composed graph relations.
- `dynamic_exploration.run` acquires only when `allow_acquisition=true`; only enabled, curated profiles can be selected. Dynamic source hosts are temporarily registered for the selected request and do not widen the general allowlist.
- Dynamic-source results use the existing `world.query` acquisition and comprehension capability. JSON flattening and lexical extraction produce candidates; API metadata is not treated as domain understanding.
- Perspective change currently supports explicit field mappings only. It does not invent mathematical transformations. Route signals affect source/path preference with decay and do not affect truth status.
- The measured live corpus resides in an ignored local SQLite file and is not included in the repository. See `REAL_ACQUISITION_REPORT_V0.12.md` for measured source and graph counts and quality limits.

## V0.13 semantic and epistemic boundaries

- Structured interpreters preserve source field paths and separate provider metadata from attributed assertions. Unknown schemas remain uninterpreted.
- Live checks exercised GBIF taxonomy and OpenAlex/Crossref bibliographic metadata. They did not demonstrate general semantic extraction or independent experimental corroboration.
- Grounded answers cite graph evidence and abstain when no usable assertion is available. The only live answer exercised was a narrow GBIF taxonomic response.
- Historical graph data was audited non-destructively; its unavailable raw payloads were not reconstructed. See `SEMANTIC_EXTRACTION_IMPLEMENTATION_REPORT_V0.13.md`, `FINAL_TEST_RESULTS_V0.13.md`, and `V0.13_LIMITATIONS.md`.

## Runtime V0.14

V0.14 adds bounded source-linked lexical condensation to the canonical comprehension path. Condensations, candidate definitions/method steps/equations/symbols, and native memory references are persisted in the existing SQLite graph; source sentences remain transient. This does not establish deep semantic comprehension or independent corroboration. See `NATIVE_COMPREHENSION_IMPLEMENTATION_REPORT_V0.14.md`, `CAPABILITY_MATRIX_V0.14.md`, and `V0.14_LIMITATIONS.md`.

## Runtime V0.15

V0.15 adds bounded deterministic English/French proposition composition to the same `content.comprehend` path. It preserves lexical condensation as an auxiliary index, stores source-attributed propositions and reconstructed summaries, and links equations and numbered procedures as candidates in the shared graph. Coverage is finite and domain-specific; this is not a general grammar, proof engine, or demonstrated deep understanding. Source text remains transient and only hashes/locators and structured content are persisted. Release remains HOLD.

## Runtime V0.16

V0.16 adds candidate-only active-memory retrieval before clause interpretation, persists observed predicate/argument structures with source-linked examples, composes persisted propositions through shared concept identities or explicit links, and records restricted transformations in the same SQLite graph. The native method executor accepts only named UWG operations; it never runs instructions extracted from documents. Point-cloud creation requires persisted observations with numeric values and declared units. Validation: 144 passed, 1 skipped. The parser still has finite pattern coverage; new grammar generalization, adaptive gap-driven acquisition, broad method execution and independently measured semantic accuracy remain incomplete. Four publicly accessible pages were exercised in three domains; this small corpus does not support general comprehension claims. `FREEZE=HOLD`, `RELEASE=HOLD`, `GIT_PUSH=FALSE`.


## V0.17 build

V0.17 adds model-backed English/French dependency parses as candidates alongside the V0.15 finite semantic patterns. The parser preserves clause markers, quantifier candidates, locators, and detected math spans; the composition path persists typed structures and source hashes rather than source sentences. Dependency signatures can be grouped across source examples as `GENERALIZED_CANDIDATE`; this is data-driven template reuse, not parser training or validated grammar.

The runtime also exposes an allowlisted `method.execute` family (safe arithmetic AST to SymPy, compatible Pint conversions, Euclidean distance, and descriptive statistics), a request-scoped adaptive exploration wrapper, a one-entry Wiktionary etymology reader, and bounded Open-Meteo reanalysis ingestion that creates provenance-linked observations and native points in the shared graph. Reanalysis values are not represented as direct station measurements; the temperature/pressure axes deliberately have no cross-axis distance metric.

Use a project-only environment: `.venv\Scripts\python.exe scripts\\prepare_environment.py` on Windows, or `.venv/bin/python scripts/prepare_environment.py` on POSIX. The bootstrap refuses to install outside a virtual environment. `requirements-runtime.lock` and `LINGUISTIC_MODEL_LOCK.md` record runtime and model pins. `language.analyze` exposes the parser through Python, CLI semantics analysis, and HTTP `/v1/semantics/analyze`; `semantic-learning execute_v017` and `weather_pointcloud` expose bounded runtime operations.

V0.17 remains `FREEZE=HOLD`, `RELEASE=HOLD`, `GIT_PUSH=FALSE` until review. The dependency parser is statistical, etymologies remain dictionary-attributed candidates, corpus coverage and independent summary fidelity are limited, full ARS/ARD, cross-domain scientific explanation, and the requested large corpus remain partial.

## Permanent Persistence Doctrine (V0.57+)

- Single permanent canonical database: `data/canonical/worldgraph.sqlite3` with `data/canonical/manifest.json`, `data/canonical/revisions/`, and independent restorable backups in `data/canonical/backups/`.
- All versions from V0.57 onward enrich `data/canonical/worldgraph.sqlite3` cumulatively and transactionally instead of creating per-version full SQLite copies in `artifacts/v0.xx/`.
- `artifacts/v0.xx/` stores versioned reports, metrics, receipts, capability registries, revision manifests, tests, and resume queues only. See `docs/PERSISTENCE_DOCTRINE.md`.
- **Unified Production Entrypoints (V0.86+)**: `RuntimeEngine`, `CLI`, and `HTTP` resolve exclusively to `CANONICAL_DB_PATH` (`data/canonical/worldgraph.sqlite3`); legacy `data/worldgraph.sqlite3` is forbidden and `WORLDGRAPH_DB` is restricted to isolated test databases.
