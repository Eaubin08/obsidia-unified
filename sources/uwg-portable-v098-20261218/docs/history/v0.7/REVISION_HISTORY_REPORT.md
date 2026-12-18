# Revision History Report — V0.7

`verification.propose_revision` creates a new candidate assertion and a `RevisionRecord`, linked to the prior record through the shared graph. It validates that the referenced evidence exists and is scoped to the prior claim; the candidate carries the new evidence excerpt/source provenance. The prior assertion remains unchanged. Revision history can be read through the registry and Python public API. Optional HTTP includes `GET /v1/assertions/revisions?record_id=...&limit=...`.

Unit tests exercised proposed revision creation, evidence validation, preservation of the old assertion and history lookup. No human decision is automatically converted to verified truth. The HTTP route itself was compiled but not exercised in this pass.
