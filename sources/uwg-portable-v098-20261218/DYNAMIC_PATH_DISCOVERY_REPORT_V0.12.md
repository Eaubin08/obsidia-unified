# Dynamic path discovery V0.12

**Status: TESTED_PASS for bounded planning on current graph structures; PARTIAL for semantic path quality.**

Paths are generated from retrieved graph relations, registered method candidates, applicable question dimensions and curated source capabilities. Multi-edge routes retain their relation IDs, predicates, node IDs, justification, and `asserted_composite_relation=false`. Source profiles carry supported domain tags, limits and access conditions. The planner ranks reuse feedback, but explicit profile preference can override ranking when provided.

The live held-out prompt batch generated a plan for all 20 prompts without acquisition; see `UNPREPARED_QUESTIONS_RESULTS_V0.12.json`. The routes are proposals. No evaluation established that every route is relevant or optimal. Computational operation/depth/runtime limits remain request-bounded.
