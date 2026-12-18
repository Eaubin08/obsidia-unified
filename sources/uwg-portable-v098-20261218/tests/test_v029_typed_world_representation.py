from worldgraph import RuntimeEngine
from worldgraph.contracts import SourceRecord
from worldgraph.runtime import RuntimeContext


def test_typed_world_representation_keeps_quantities_units_conditions_and_provenance(tmp_path):
    engine = RuntimeEngine(tmp_path / "typed-world.sqlite3")
    try:
        source = SourceRecord(id="source-flow", uri="fixture:streamflow", allowed=True,
            status="retrieved", domain="earth-sciences", content_hash="sha256:test")
        engine.store.put_node(source, "source")
        proposition = {
            "id": "flow-p1", "record_type": "semantic_proposition", "source_id": source.id,
            "source_locator": "paragraph:2:sentence:1", "subject": "discharge", "predicate": "compute_by",
            "object_value": "area times velocity", "subject_concept_id": "streamflow", "object_concept_id": "discharge",
            "relation_type": "measurement", "qualifiers": {"unit_mentions": ["cubic feet per second"]},
            "conditions": [{"text": "for the selected cross section"}], "parse_status": "candidate",
            "domain": "earth-sciences", "context": {"evidence_ids": ["evidence-1"]},
        }
        engine.store.put_node(proposition, "semantic_proposition")
        result = engine.registry.invoke("knowledge.world_representation_build", RuntimeContext(engine.store, "typed"),
            {"proposition_ids": [proposition["id"]], "source_id": source.id})
        rep = result["representation"]
        components = rep["payload"]["components"]
        assert result["status"] == "typed_world_representation_built"
        assert components["quantities"][0]["reported_value_text"] is None
        assert components["units"][0]["normalized_unit"] is None
        assert components["conditions"][0]["conditions"] == proposition["conditions"]
        assert components["operations"][0]["operation_candidate"] == "compute_by"
        assert components["methods"][0]["protocol_completeness"] == "not_established"
        assert rep["provenance_ids"] == [source.id]
        assert rep["payload"]["source_assertions_independently_verified"] is False
        assert rep["payload"]["components"]["states"] == []
        assert engine.store.node_kind(rep["id"]) == "typed_world_representation"
        assert engine.store.search_relations(predicate="REPRESENTS_SOURCE_PROPOSITION", participants=[rep["id"], proposition["id"]])
    finally:
        engine.close()


def test_typed_world_representation_accepts_only_explicit_same_source_states_and_transforms(tmp_path):
    engine = RuntimeEngine(tmp_path / "typed-world-states.sqlite3")
    try:
        source = SourceRecord(id="source-ocean", uri="fixture:ocean-chemistry", allowed=True,
            status="retrieved", domain="chemistry", content_hash="sha256:ocean")
        engine.store.put_node(source, "source")
        propositions = []
        for pid, sentence in (("ocean-p1", "Seawater contains dissolved carbon dioxide."),
                              ("ocean-p2", "Dissolved carbon dioxide reacts with seawater to form carbonic acid.")):
            proposition = {"id": pid, "record_type": "semantic_proposition", "source_id": source.id,
                "source_locator": "section:Seawater chemistry", "subject": sentence,
                "predicate": "source_asserts", "object_value": sentence, "domain": "chemistry",
                "parse_status": "candidate", "epistemic_status": "asserted_in_source"}
            engine.store.put_node(proposition, "semantic_proposition")
            propositions.append(proposition)
        states = []
        for sid, label, pids in (("state-co2", "dissolved CO2 in surface seawater", ["ocean-p1"]),
                                 ("state-carbonic", "carbonic acid formed in seawater", ["ocean-p2"])):
            state = {"id": sid, "record_type": "world_state_candidate", "semantic_type": "world_state",
                "label": label, "domain": "chemistry", "provenance_ids": [source.id],
                "source_proposition_ids": pids, "epistemic_status": "source_attributed_candidate",
                "context": {"simulation_claimed": False}}
            engine.store.put_node(state, "world_state")
            states.append(state)
        transition = {"id": "transition-ocean", "record_type": "world_transformation_candidate",
            "source_endpoint_id": "state-co2", "target_endpoint_id": "state-carbonic",
            "transformation_relation": "reacts with seawater to form", "domain": "chemistry",
            "provenance_ids": [source.id], "source_proposition_ids": ["ocean-p2"],
            "epistemic_status": "source_attributed_transformation_candidate",
            "execution_status": "DESCRIPTIVE_NOT_SIMULATED"}
        engine.store.put_node(transition, "world_transformation")
        result = engine.registry.invoke("knowledge.world_representation_build", RuntimeContext(engine.store, "typed-states"),
            {"proposition_ids": [p["id"] for p in propositions], "source_id": source.id,
             "state_ids": [s["id"] for s in states], "transformation_ids": [transition["id"]]})
        components = result["representation"]["payload"]["components"]
        assert components["states"] == ["state-co2", "state-carbonic"]
        assert components["transformations"] == ["transition-ocean"]
        assert engine.store.search_relations(predicate="REPRESENTS_EXPLICIT_WORLD_STATE", participants=[result["representation"]["id"], "state-co2"])
        assert engine.store.search_relations(predicate="REPRESENTS_SOURCE_ATTRIBUTED_TRANSFORMATION", participants=[result["representation"]["id"], "transition-ocean"])
        try:
            engine.registry.invoke("knowledge.world_representation_build", RuntimeContext(engine.store, "typed-states-invalid"),
                {"proposition_ids": [p["id"] for p in propositions], "source_id": source.id,
                 "state_ids": ["state-co2"], "transformation_ids": ["transition-ocean"]})
        except ValueError as exc:
            assert "endpoints" in str(exc)
        else:
            raise AssertionError("a transformation missing its endpoint state must be rejected")
    finally:
        engine.close()
