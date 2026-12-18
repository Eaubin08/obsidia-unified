from __future__ import annotations

from worldgraph import RuntimeEngine
from worldgraph.contracts import SourceRecord, stable_identifier
from worldgraph.runtime import RuntimeContext


def test_unsupported_source_modality_is_preserved_as_partial_not_promoted(tmp_path):
    engine = RuntimeEngine(tmp_path / "modal-partial.sqlite3")
    try:
        source = SourceRecord(uri="https://example.org/modal-science", title="Modal science passage", domain="physics")
        engine.store.put_node(source, "source")
        digest = "a" * 64
        candidate = {
            "subject": "pressure", "predicate": "affects", "object": "boiling temperature",
            "relation_type": "property", "polarity": "negative", "modality": "ABILITY_OR_PERMISSION",
            "quantifier": "unspecified", "conditions": [{"text": "under the stated boundary condition", "kind": "condition_candidate", "scope": "clause"}],
            "qualifiers": {"hypothesis": "illustrative", "surface_predicate": "affects"}, "temporal": {},
            "domain": "physics", "language": "en", "source_id": source.id,
            "source_locator": "paragraph:2:sentence:1", "source_sentence_sha256": digest,
            "parse_status": "candidate", "context": {"origin_parser": "fixture", "truth_inferred": False},
        }
        original_invoke = engine.registry.invoke

        def invoke(name, ctx, payload):
            if name == "semantics.interpret_with_memory":
                return {"analysis": {
                    "proposition_candidates": [candidate], "linguistic_parse": {"clauses": [], "structures": []},
                    "sentence_count": 1, "language": "en", "status": "complete_for_supported_patterns",
                    "limitations": [], "unresolved_sentences": [],
                }}
            return original_invoke(name, ctx, payload)

        engine.registry.invoke = invoke
        result = original_invoke("semantics.compose", RuntimeContext(engine.store, "modal-partial-test"), {
            "source_id": source.id, "domain": "physics", "text": "fixture sentence with an unsupported modal.",
        })

        assert result["status"] == "partial"
        assert len(result["proposition_ids"]) == 1
        assert len(result["unresolved_semantic_candidate_ids"]) == 1
        proposition = engine.store.get_node(result["proposition_ids"][0])
        assert proposition["parse_status"] == "partially_resolved"
        assert proposition["modality"] == "unknown"
        assert proposition["context"]["source_modality_value"] == "ABILITY_OR_PERMISSION"
        assert proposition["context"]["unresolved_fields"] == ["modality"]
        assert proposition["polarity"] == "negative"
        assert proposition["conditions"] == ["under the stated boundary condition"]
        assert proposition["qualifiers"]["hypothesis"] == "illustrative"
        unresolved = engine.store.get_node(result["unresolved_semantic_candidate_ids"][0])
        assert unresolved["source_modality_value"] == "ABILITY_OR_PERMISSION"
        assert unresolved["raw_source_sentence_retained"] is False
        assert result["summary_id"] == ""
        assert not result.get("summary_content")
        assert engine.store.node_kind(unresolved["id"]) == "unresolved_semantic_candidate"
        assert engine.store.get_node(stable_identifier("worldgraph.v015.semantic_proposition", source.id, digest,
            candidate["subject"].casefold(), candidate["predicate"], candidate["object"].casefold())) is not None
    finally:
        engine.close()
