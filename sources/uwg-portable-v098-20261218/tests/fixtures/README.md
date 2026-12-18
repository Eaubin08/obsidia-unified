# Reproducible reference fixtures

Image fixtures are generated inside `test_v04_visual_pipeline_uses_shared_graph_and_spatial_boxes`
using Pillow primitives (white canvases, colored rectangles, synthetic model
responses). They contain no sourced people, artwork, copyrighted photographs or
personal data. The generated images are project test data dedicated to the public
domain/CC0. The expected object/OCR labels come from a deterministic test adapter,
not from a vision model; these fixtures verify the shared runtime, contract
validation, provenance and geometry pipeline, not visual-model accuracy.

The live integration test uses Wikidata's public `Special:EntityData/Q42.json`
endpoint only when `WORLDGRAPH_LIVE_TESTS=1`. Wikidata's official
[licensing policy](https://www.wikidata.org/wiki/Wikidata:Licensing) releases
structured data under CC0 1.0; the test does not save the response body. It records only
the extracted graph representation, request source URI, metadata and SHA-256
content hash. Access is still gated by the explicit `www.wikidata.org` host
allowlist and redirect revalidation.
