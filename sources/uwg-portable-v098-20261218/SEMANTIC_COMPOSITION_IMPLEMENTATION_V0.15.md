# Semantic composition implementation V0.15

Status: IMPLEMENTED; bounded behavior tested in the final suite (TESTED_PASS).

`worldgraph/semantic_composition.py` registers `language.analyze`, `semantics.compose`, `semantics.realize`, and `summary.compose` into the existing registry. The canonical `content.comprehend` invokes this path after the V0.14 lexical condensation. Propositions, source assertions, evidence records, analysis records, equations, structured procedures, summaries, relations, native representations, exploration paths, and audit events share the existing SQLite graph.

Source sentences are used transiently. Persisted semantic propositions retain source ID, line/sentence locator, sentence SHA-256, typed fields, and source-linked assertion/evidence records with empty excerpt fields. Generated summary wording is reconstructible from proposition fields. This resolves the old test's overbroad prohibition on any sentence-like wording while retaining the valid invariant that source bodies and raw excerpts are not stored.

The parser fails closed outside its finite relation patterns; it does not claim general understanding. See `LINGUISTIC_ANALYSIS_REPORT_V0.15.md`, `SEMANTIC_PROPOSITION_REPORT_V0.15.md`, and `V0.15_LIMITATIONS.md`.
