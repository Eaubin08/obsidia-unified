# Public P6 preservation evidence

This directory contains separate, sanitized derivatives of P6 A/B/C evidence.
The originals, local snapshots and checkpoints remain unpublished and unchanged,
except that the authorized P6-D revalidation regenerated the P6-C combined outputs;
the previous outputs were copied and hash-verified locally before that run.

`PUBLICATION_MANIFEST.json` records each original relative path and SHA-256,
the public path and SHA-256, and the transformation. Absolute local paths,
hostnames and UUID-shaped local identifiers have been redacted. No test outcome
was changed. Do not compare a sanitized XML/JSON hash to an original-file hash.

- [Initial P6 report](../../public_p6/BRODY_LANGUAGE_STRUCTURAL_FOUNDATION_P6_20261105.md)
- [P6 A/B resource reconciliation](../../public_p6/BRODY_P6_RESOURCES_AND_CLOSURE_20261105.md)
- [P6-C corpus recovery](../../public_p6/BRODY_P6_CORPUS_RECOVERY_AND_INGESTION_20261105.md)
- [Current consolidated XML: 144 tests, 0 failures](p6_c_20261105/combined/results.xml)
- [Current corpus integrity](p6_c_20261105/combined/critical_integrity.json)
- [Current offline guard](p6_c_20261105/combined/guard.json)

Historical 92/0 and 129/0 evidence, historical development failures and independent
probes are retained in their respective phase directories. Missing original
checkpoint/snapshot references in historical metadata refer to deliberately
unpublished local files. Validator commands continue to create their original
local output directories; public derivatives are not automatic validator output.

Excluded from this commit: SQLite corpus, lexical ZIP archives, original proof
directories and snapshots, local environments/caches, private data, and the three
pre-existing corpus-manifest WIP files. No corpus migration or P7 work.

Status: P0-P5 PRESERVED; P6 A/B/C PARTIAL; P6 OVERALL PARTIAL; P7_NOT_STARTED.
