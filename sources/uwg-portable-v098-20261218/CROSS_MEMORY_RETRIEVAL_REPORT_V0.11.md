# Cross-Memory Retrieval V0.11

Status: IMPLEMENTED; tested with persisted synthetic graph records.

Retrieval covers world, conceptual, fractal, point-cloud, symbolic, ARS, ARD, Continuum, method, path, trajectory, revision, evidence, and shared graph record kinds. Explicit record/relation IDs, concept IDs, and previous exploration IDs can seed traversal. Results preserve graph kind, memory label, match basis, graph distance, relations, context assessment, provenance references, epistemic status and revision history. Same graph ID is counted once.

`precision` selects bounded defaults (overview/standard/deep); caller can configure retrieval limit and depth within contract bounds. Lexical matching selects candidates; relational traversal supplies neighbors and does not prove relevance. No vector index or second store was added. Tested by scenarios A-C, E-H, I-L and restart scenario L.
