# Fractal / Multiscale Inference Report — V0.8

The implementation accepts explicit source/target record IDs and explicit scale labels, inspects graph adjacency, record kind/domain, relation predicates and selected property structure, then records a `MULTISCALE_STRUCTURAL_CORRESPONDENCE` candidate when relation predicates overlap. Conditions and scale labels persist on the candidate and exploration step.

The local/global fixture was exercised. The result states `structural_overlap_candidate=true`, `equivalence_asserted=false`, `invariance_assumed=false`. It does not recursively discover arbitrary scales, prove fractal self-similarity, infer missing levels, or transfer semantics automatically. General fractal inference remains PARTIAL.


## V0.9 doctrinal recovery

The Director V1 defines the intended exploration around relations between concepts, structures, representations and scales. It requires preserving what a transformation changes or preserves; analogies create candidate paths, not proofs. The V0.9 registry records this as a method candidate with source hash. The existing V0.8 explicit-scale comparison remains unchanged. No general fractal self-similarity discovery, automatic scale generation, point-cloud projection or native fractal memory was implemented.
