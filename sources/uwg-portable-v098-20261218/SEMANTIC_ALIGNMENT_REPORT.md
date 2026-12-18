# Semantic Alignment Report — V0.7

## Implemented

`worldgraph/semantic_alignment.py` provides explicit alias-based subject/property candidates, conservative assertion alignment and quantity normalization. It checks dimensions before converting supported length, mass, time, speed and temperature units. Original numerical value/unit and normalized value/unit are retained. Temperature conversions use an affine offset. Unknown and dimensionally incompatible units remain incomparable.

Assertions now retain `canonical_subject_candidate`, a bounded source excerpt and source location. The comprehension path invokes targeted measurement extraction, while verification and source confrontation use the same aligner. Candidate correspondences are persisted as relations and do not merge concepts.

## Evidence

Current tests cover equivalent 100 °C / 373.15 K source claims, dimensional mismatch, tolerance, Earth radius definitions, cross-source wording, false subjects, and false-friend concept pairs. The real live artifact aligns NIST's and BIPM's speed-of-light statements after unit cleanup. The implementation is deterministic pattern extraction, not general semantic comprehension.

## Limits

Supported units and aliases are finite. The live HTML sources contain encoding irregularities in some unit strings; extraction normalized the observed speed units, but excerpts can show source decoding artifacts. No coordinates or absent fields are inferred. Similarity alone never establishes identity.
