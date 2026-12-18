from worldgraph import RuntimeEngine
from worldgraph.contracts import SourceRecord
from worldgraph.runtime import RuntimeContext


def _proposition(pid, source_id, subject, predicate, obj, *, sid, oid, status="candidate", conditions=None, locator="sentence:1:token:1", relation_type="descriptive", context=None):
    return {"id": pid, "source_id": source_id, "subject": subject, "predicate": predicate,
        "object_value": obj, "relation_type": relation_type, "subject_concept_id": sid,
        "object_concept_id": oid, "conditions": conditions or [], "polarity": "positive",
        "modality": "asserted", "quantifier": "unspecified", "qualifiers": {}, "temporal": {},
        "domain": "science", "language": "en", "source_locator": locator,
        "source_sentence_sha256": pid, "epistemic_status": "asserted_in_source",
        "uncertainty": .3, "parse_status": status, "context": context or {"evidence_ids": []}}


def test_v020_composition_preserves_conditions_without_inventing_causality(tmp_path):
    engine = RuntimeEngine(tmp_path / "compose.sqlite3")
    try:
        source = SourceRecord(id="source-v020", uri="fixture:v020", allowed=True, status="retrieved", domain="physics", content_hash="h")
        engine.store.put_node(source, "source")
        engine.store.put_node(_proposition("p1", source.id, "water", "has_property", "temperature", sid="water", oid="temperature"), "semantic_proposition")
        engine.store.put_node(_proposition("p2", source.id, "viscosity", "depends_on", "temperature", sid="viscosity", oid="temperature", conditions=[{"text": "for many liquids"}], locator="sentence:2:token:5"), "semantic_proposition")
        result = engine.registry.invoke("knowledge.compose", RuntimeContext(engine.store, "compose"), {"proposition_ids": ["p1", "p2"]})
        assert result["status"] == "composed_candidate"
        assert any(edge["relation"] == "SHARES_CONCEPT" and "temperature" in edge["shared_concept_ids"] for edge in result["relations"])
        assert result["composition"]["context"]["conditions_and_scope"][1]["conditions"] == [{"text": "for many liquids"}]
        assert result["composition"]["context"]["causal_claims_added"] is False
        assert engine.registry.descriptors()[0]["name"]
    finally:
        engine.close()


def test_v020_model_and_summary_record_loss_and_keep_partial_claims_retrievable(tmp_path):
    engine = RuntimeEngine(tmp_path / "model.sqlite3")
    try:
        source = SourceRecord(id="source-v020", uri="fixture:v020", allowed=True, status="retrieved", domain="earth-science", content_hash="h")
        engine.store.put_node(source, "source")
        complete = _proposition("p1", source.id, "solar energy", "causes", "evaporation", sid="energy", oid="evaporation", relation_type="causal")
        partial = _proposition("p2", source.id, "It", "causes", "runoff", sid="energy", oid="runoff", status="partially_resolved", locator="sentence:2:token:8", context={"evidence_ids": [], "reference_status": "unresolved_pronoun"})
        engine.store.put_node(complete, "semantic_proposition"); engine.store.put_node(partial, "semantic_proposition")
        ctx = RuntimeContext(engine.store, "model")
        composition = engine.registry.invoke("knowledge.compose", ctx, {"proposition_ids": ["p1", "p2"]})
        model = engine.registry.invoke("knowledge.model_build", ctx, {"composition_id": composition["composition_id"]})
        summary = engine.registry.invoke("summary.compose", ctx, {"composition_id": composition["composition_id"], "model_id": model["model"]["id"]})
        assert model["model"]["payload"]["classifications"]
        assert summary["loss_register"]["included_proposition_ids"] == ["p1"]
        assert summary["loss_register"]["excluded_or_unresolved"] == [{"proposition_id": "p2", "reason": "partial_or_unresolved_structure", "reference_status": "unresolved_pronoun"}]
        loss = engine.registry.invoke("summary.loss_report", ctx, {"summary_id": summary["summary_id"]})
        assert loss["retrievable_exclusions"]
        assert engine.store.get_node("p2")["subject"] == "It"
    finally:
        engine.close()


def test_v020_reference_candidates_become_gaps_without_rewriting_original(tmp_path):
    engine = RuntimeEngine(tmp_path / "references.sqlite3")
    try:
        source = SourceRecord(id="source-v020", uri="fixture:v020", allowed=True, status="retrieved", domain="science", content_hash="h")
        engine.store.put_node(source, "source")
        engine.store.put_node(_proposition("p1", source.id, "solar energy", "drives", "evaporation", sid="energy", oid="evap", locator="sentence:1:token:1"), "semantic_proposition")
        engine.store.put_node(_proposition("p2", source.id, "It", "affects", "the cycle", sid="it", oid="cycle", status="partially_resolved", locator="sentence:2:token:2", context={"reference_status": "unresolved_pronoun"}), "semantic_proposition")
        result = engine.registry.invoke("semantics.resolve_references", RuntimeContext(engine.store, "refs"), {"proposition_ids": ["p1", "p2"]})
        assert result["count"] == 1 and result["automatically_resolved"] == 0
        assert result["results"][0]["knowledge_gap_id"]
        assert engine.store.node_kind(result["results"][0]["knowledge_gap_id"]) == "knowledge_gap"
        assert engine.store.get_node("p2")["subject"] == "It"
    finally:
        engine.close()
