# Knowledge provenance V0.12

**Status: TESTED_PASS for source IDs/hashes/links on exercised acquisitions; source lineage PARTIAL.**

Existing acquisition creates `SourceRecord`, content hash, provider, URI, media type, access and source policy, extraction status/limits, provenance records, evidence and `SOURCE_FOR` edges. Dynamic exploration stores selected provider, source result, exploration and path feedback, then invokes Anti-Ouroboros. The eight final acquisitions persisted one source record each (some later identical requests were served from the seven-day cache and correctly reported as reused rather than new network acquisition).

Provider independence is not established by distinct provider names. Publication ancestry and full-text citation dependencies are not inferred from arbitrary API JSON. Raw contents remain temporary; URI/hash/extraction representations are retained under existing policy.
