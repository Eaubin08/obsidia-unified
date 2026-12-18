# Native memory provenance

Read-only inspection was limited to the accessible `obsidia-jarvis-advanced-integration-v0`
checkout and a bounded filename inventory in `obsidia-engine-proof-core`. No source
file or index was copied, imported, or modified.

## Identified candidates

- Reader candidate: `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\apps\obsidia_api\brody_obsidia_native_memory.py`
- SHA-256: `56D63675FBDC6271BEDEA2B02427EF90166CB96BB2881C715CB5E8C73F158FD5`
- Declares `OBSIDIA_NATIVE_MEMORY_RECORD_V1`, read-only/local-only/no-write/no-authority boundary, and exports `load_native_memory_index`, `query_native_memory`, and `build_native_memory_retrieval_snapshot`.
- Imports standard-library `json`, `re`, `unicodedata`, `pathlib`, `typing`.
- Associated index: `...\_obsidia_native_memory\OBSIDIA_NATIVE_MEMORY_INDEX_V1\obsidia_native_memory_records_v1.jsonl`
- Index SHA-256: `DBED6240A86CE71F1C6F144194ACB8C03718A9F82D449B31A221E5369D154540`.
- Associated reader test declares 3267 expected records; test was not executed in this new repository and this count is not independently verified here.
- The source checkout reports 142 commits ahead and multiple pre-existing untracked paths. Those are source-state observations, not changes made by this work.

## V0.2 comparative findings

Both readers have the same callable signatures for `load_native_memory_index(index_path=None)`, `query_native_memory(query, records=None, limit=8)`, and `build_native_memory_retrieval_snapshot(query, memory_required, limit=8, index_path=None)`. Both use only the Python standard library and validate the same `OBSIDIA_NATIVE_MEMORY_RECORD_V1` read-only / non-sovereign flags. Their associated JSONL index hashes are identical; both files have 3,267 lines. The three associated reader/index/runtime-boundary tests have matching SHA-256 values across these two checkouts. These tests were inspected but not run against source repositories in V0.2.

The readers are **interface-compatible but behaviorally divergent**:

| Area | Advanced integration reader | KX108 periphery reader |
|---|---|---|
| Query normalization | Accent folding and intake-wrapper cleanup | Lowercase/whitespace normalization |
| Ranking | Adds multi-token co-occurrence and fixed temporal-period heuristics | Exact phrase/tag substring weights |
| Default inputs | Native JSONL plus additional fixed Desktop corpus paths and a separate math-memory JSON file | Only the native JSONL index |
| Cache | Default-index mtime cache | Fresh file read on each call |
| Excerpt cap | 1,800 characters | 900 characters |
| Path commit | `92c1e13d4b7aa973aa3fb9b570aebf48c4822acc`, 2026-11-05 | `2dbe4c27191feb532ca397abfbfa0404736a870c`, 2026-09-22 |

The advanced reader is a later augmentation, but recency alone does not establish
it as the canonical native-memory contract. Its implicit Desktop corpus reads also
do not meet this new repository's autonomy boundary. The KX108 reader has narrower
inputs but loses the later retrieval behavior. Neither implements a fractal
point-cloud memory representation: both are read-only retrieval over records.
Consequently the canonicality decision remains **BLOCKED**. Both references remain
isolated here as provenance only; no private source code or index data was copied.

Second candidate reader: `C:\Users\User\Desktop\obsidia-engine-proof-core\obsidia-kx108-periphery-fix\apps\obsidia_api\brody_obsidia_native_memory.py`.
Its SHA-256 is `C59843D609B3859931BD0D9A575441B361092AB483D3BEEA05A172E34915B624`, which differs from the first reader. Its associated index has the same SHA-256 as the first index. A third checkout `obsidia-x108-proofs_REMOTE_A5F21C6B` has the same reader and index hashes as the KX108 periphery-fix checkout. No reader was executed as part of this bounded source review.

Point-cloud candidate: `C:\Users\User\Desktop\obsidia-jarvis-advanced-integration-v0\apps\obsidia_api\brody_point_cloud_21d_selector.py`; byte-identical copies are in `C:\Users\User\Desktop\obsidia-engine-proof-core\obsidia-kx108-periphery-fix\apps\obsidia_api\brody_point_cloud_21d_selector.py` and `C:\Users\User\Desktop\obsidia-engine-proof-core\obsidia-x108-proofs_REMOTE_A5F21C6B\apps\obsidia_api\brody_point_cloud_21d_selector.py`. All have SHA-256 `1C564DBD2BE61C91B8F0D5EB8554124A6518FCC685E6A00B4C09ADF4C939882E`. The inspected header/export describes a V3 21-axis advisory selector, no external IO, and no decision authority. Its runtime behavior was not integrated or independently tested here.

## Ambiguity and disposition

The bounded inventory found two different native-memory reader revisions, one
shared index hash, point-cloud code, and multiple candidate/test artifacts. This
pass did not establish which reader is canonical across all revisions, nor a
stable consumer-facing contract decoupled from Brody/KX108. Accordingly no one
candidate was selected or transplanted. The target exposes `MemoryAdapter` and an
honest unavailable implementation. Fractal hierarchy, multidimensional point
cloud, symbolic memory, ARS, ant/bee mechanisms, working/episodic/semantic/procedural
memory, forgetting/consolidation and relationship evolution are not claimed as
recovered operational components. Their implementation status is **UNKNOWN or
MISSING_NATIVE_IMPLEMENTATION** pending bounded source comparison and contract review.

## Status

Native memory integration: **BLOCKED** pending canonicality and contract resolution.
The target remains independent of startup services and has not been connected to
any Obsidia service.

## V0.2 target-side memory

The repository now has a concrete `GraphMemoryAdapter` stored in the same
canonical SQLite graph as knowledge and relations. It supports lexical recall by
memory layer, candidate consolidation with an n-ary `consolidates_candidate`
relation, and soft forgetting that changes visibility while recording a
`RevisionRecord`; tests verify source records remain in history. This is a new
target-side graph-memory implementation and **does not resolve or claim native
Obsidia memory recovery**. It contains no imported native reader or private index.

Accordingly, forgetting/consolidation exist only as target-side graph operations;
native fractal/point-cloud, symbolic, ARS, ant/bee mechanisms and any native
multidimensional memory remain **MISSING_NATIVE_IMPLEMENTATION** or unresolved.
