# Real acquisition V0.12

**Status: TESTED_PASS on bounded public API calls; semantic interpretation PARTIAL.**

Eight final live calls, each a single HTTPS query and each routed by the dynamic planner into the existing `world.query` pipeline, completed with response status `ok` and no recorded request error:

| Domain/objective | Provider | Result |
|---|---|---|
| Water phase/temperature/pressure literature | Europe PMC | 1 source record consulted; 367 UWG response records |
| Symmetry/invariance/automorphism literature | OpenAlex | 1 source; 226 response records |
| *Lasius niger* taxonomy | GBIF | 1 source; 62 response records |
| Ant-colony/stigmergy ecology literature | Europe PMC | 1 source; 327 response records |
| Ada Lovelace/history search | Wikidata | 1 source; 76 response records |
| Recent open Earth events | NASA EONET | 1 source; 96 response records |
| Chinese character/context literature | OpenAlex | 1 source; 245 response records |
| Network-structure comparison literature | OpenAlex | 1 source; 369 response records |

?Response records? are records returned by UWG retrieval/comprehension (including graph records, evidence and representations), not the source API's raw result count, unique facts, or verified claims. The current JSON path flattener and deterministic lexical/model-independent comprehension can produce many candidate records from metadata. This is not a validated eight-domain knowledge corpus.

The ignored experimental graph snapshot contains 25 source records from 7 provider families across 8 stored domain tags, 10,136 graph nodes, 4,303 graph edges, 4,128 evidence nodes, 3,183 entity nodes and 54 assertions. The graph includes exploration traces and lexical candidates; counts are not counts of unique validated entities or factual relations. Full breakdown: `CORPUS_STATISTICS_V0.12.json`.

The first NCBI E-utilities taxonomy search was also consulted; it returned search IDs, not taxonomy assertions. GBIF species match is the more appropriate endpoint for a species match. API search schemas and successful status were exercised; content correctness was not independently audited. No raw content corpus is committed.

