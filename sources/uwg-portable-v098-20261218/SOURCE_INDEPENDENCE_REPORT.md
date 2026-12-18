# Source Independence Report — V0.8

The new lineage capability follows persisted `SourceRecord.parent_source_ids` and outgoing `DERIVED_FROM` graph edges. It reports document paths separately from declared roots. If several documents converge on one declared primary source, it reports the path count, shared root, and `independent_corroboration="unverified"`. Incomplete or cyclic ancestry remains unverified. Distinct declared roots also do not prove independent authorship, methods or upstream evidence.

The required controlled case created three publication records, each pointing to one declared primary origin. Observed: `THREE_DOCUMENT_PATHS=TRUE`, three document paths, one declared origin, `INDEPENDENT_CORROBORATION=UNVERIFIED`. This is a synthetic fixture. No V0.8 live source consultation or citation-text extraction was performed.

The implementation does not parse bibliographies or resolve citations from arbitrary pages. Provenance quality and source reliability do not automatically validate any claim.


## V0.9 archive provenance

Six attachments in the supplied archive passed SHA-256 manifest comparison. Their hashes are represented by `doctrine_source_reference` nodes, deliberately separated from acquired source nodes. Method and dimension records point to those references. This records attachment provenance, not independence of the historical claims, authorship verification beyond supplied metadata, or validation of the described methods. Three documents repeating one originating assertion remains the motivating lineage case; no new citation-lineage extractor was implemented.
