# Native Memory Architecture V0.10

The existing runtime remains the only execution architecture. `native_memory.*` handlers receive the shared runtime context and SQLite graph store through the existing capability registry. They use the existing typed node/edge/revision/event primitives.

| Representation | Shared graph kind | Responsibilities |
|---|---|---|
| World | existing UWG entity/knowledge/relation records | objects, phenomena, states, events |
| Paths | `PathMemoryRecord`, existing exploration/source-path records | access route, domain, outcome, utility, date and constraints |
| Concepts | `MemoryRepresentation`, existing `ConceptRecord` | contextual concept and representations |
| Methods | `MethodMemoryRecord`, existing `MethodRecord` | method experience, preconditions, outcome and limitations |
| Fractal levels | `FractalStructure`, `FractalLevel` | explicit scale levels, shared membership, retained/aggregated/lost IDs |
| Point cloud | `PointCloudRecord`, `PointCloudProjection` | named coordinate axes, declared units and frame, source links |
| Symbols | `SymbolRecord`, `SymbolInterpretation`, `ARSRepresentation` | observed sign/form separated from contextual candidate meaning |
| Context evolution | `ARDState`, `ContinuumContext`, `ContinuumTransition` | context-specific state and append-only transitions |
| Branching | `CognitiveBranch` | human or runtime candidate branches and status |
| Coordination | `CollectiveSignal` | route preference only; no truth or epistemic-status effect |
| Governance | `MemoryRevision`, `MemoryRetentionDecision` | audit and retention intent; existing revision/forget controls remain authoritative |

References are represented by graph edges. Coordinate distance and radius groups are computed only among records with the same `space_id`, requested axes, and matching axis definitions/units. A projection retains source point IDs. Distance and groups are geometric candidates, not semantic evidence. Explicit fractal-structure comparison records overlap and differences without asserting equivalence. There is no automatic pruning, merge, or verification promotion.

The fifteen doctrinal dimensions remain an optional V0.9 catalog. Native records may reference materialized dimension labels through `context.questioning_dimensions`, creating provenance-linked `EXAMINED_UNDER_OPTIONAL_DIMENSION` edges. V0.10 does not create fifteen agents or require a fixed sequence. Ouroboros exploration records remain the trajectory store; Continuum adds context transitions rather than duplicating path orchestration.
