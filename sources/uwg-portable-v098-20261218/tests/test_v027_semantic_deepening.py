from __future__ import annotations

from worldgraph import RuntimeEngine


def _put_relation(engine, pid, sid, oid, subject, predicate, obj, **extra):
    engine.store.put_node({"id": sid, "label": subject, "record_type": "concept", "provenance_ids": ["source-a"]}, "concept")
    engine.store.put_node({"id": oid, "label": obj, "record_type": "concept", "provenance_ids": ["source-a"]}, "concept")
    proposition = {"id": pid, "record_type": "semantic_proposition", "subject": subject, "subject_concept_id": sid,
                   "predicate": predicate, "object_value": obj, "object_concept_id": oid, "source_id": "source-a",
                   "source_locator": f"sentence:{pid}", "parse_status": "candidate", "epistemic_status": "asserted_in_source",
                   "domain": "earth_science", "conditions": [], "polarity": "positive", "modality": "asserted",
                   "qualifiers": {"arguments": [{"role": "subject", "dependency": "nsubj"}, {"role": "complement", "dependency": "attr"}], "structure_signature": "ROOT:AUX|nsubj:NOUN|attr:NOUN"}}
    proposition.update(extra)
    engine.store.put_node(proposition, "semantic_proposition")
    return proposition


def test_relation_classification_uses_construction_roles_conditions_and_unknowns(tmp_path):
    engine = RuntimeEngine(tmp_path / "semantic.sqlite3")
    try:
        definition = _put_relation(engine, "p-def", "c-cond", "c-process", "Condensation", "is_a", "a process of vapor changing into liquid water")
        part = _put_relation(engine, "p-part", "c-runoff", "c-cycle", "Runoff", "is_a", "an important component of the water cycle")
        property_prop = _put_relation(engine, "p-prop", "c-air", "c-cold", "Air", "be", "colder")
        transition = _put_relation(engine, "p-transform", "c-vapor", "c-liquid", "Vapor", "turn into", "liquid water",
                                   conditions=[{"text": "when the vapor reaches the dew point", "kind": "conditional_clause_candidate"}])
        unknown = _put_relation(engine, "p-unknown", "c-a", "c-b", "A", "engages", "B")
        observed = [engine.public_api.vertical_cognition("classify_relation", proposition_id=p["id"]) for p in (definition, part, property_prop, transition, unknown)]
        assert observed[0]["selected_family"] == "classification"
        assert observed[1]["selected_family"] == "part_whole"
        assert observed[2]["selected_family"] == "property"
        assert observed[3]["selected_family"] == "transformation"
        assert observed[3]["conditions"][0]["text"] == "when the vapor reaches the dew point"
        assert observed[4]["selected_family"] == "unclassified"
        assert all(item["epistemic_status"] == "candidate_interpretation" for item in observed)
    finally:
        engine.close()


def test_g1_g2_g3_and_explanatory_answer_select_without_relation_ids(tmp_path):
    engine = RuntimeEngine(tmp_path / "path.sqlite3")
    try:
        _put_relation(engine, "p1", "a", "b", "Alpha", "is_a", "Beta")
        _put_relation(engine, "p2", "b", "c", "Beta", "is_a", "Gamma")
        g2 = engine.public_api.vertical_cognition("g1_to_g2", proposition_ids=["p1", "p2"])
        assert len(g2["items"]) == 2
        path = engine.public_api.vertical_cognition("build_path", question="What relations link Alpha with Gamma?", use_memories=False)
        assert path["selection_origin"] == "native_graph_search_and_relation_expansion"
        assert path["path_found_between_anchors"] is True
        assert len(path["steps"]) == 2
        assert path["inference_performed"] is True
        assert path["inferences"][0]["rule"] == "classification_transitivity_candidate"
        assert "scientific_validation" not in path or path["scientific_validation"] == "not_independently_evaluated"
        answer = engine.public_api.vertical_cognition("answer", question="What relations link Alpha with Gamma?", use_memories=False)
        assert answer["status"] == "explanation_composed_from_candidates"
        assert "classification_transitivity_candidate" in answer["answer"]
        assert answer["inference_performed"] is True
        assert answer["experience"]["record_type"] == "explanatory_path_experience"
    finally:
        engine.close()


def test_native_memory_types_are_adapted_without_renaming_and_contribute(tmp_path):
    engine = RuntimeEngine(tmp_path / "memory.sqlite3")
    try:
        _put_relation(engine, "p1", "a", "b", "Condensation", "is_a", "water phase transition")
        engine.public_api.vertical_cognition("g1_to_g2", proposition_ids=["p1"])
        memory = engine.public_api.native_memory("record", category="fractal", label="Condensation process multiscale structure",
                                                 referenced_ids=["a", "b"], payload={"levels": [{"level": "process", "record_id": "a"}]},
                                                 context={"domain": "earth_science"})
        path = engine.public_api.vertical_cognition("build_path", question="Explain condensation process", use_memories=True)
        assert memory["kind"] == "FractalStructure"
        assert any(item["memory_type"] == "FractalStructure" for item in path["memory_activation"]["contributions"])
        registry = engine.public_api.vertical_cognition("memory_types")
        assert registry["observed_counts"]["FractalStructure"] == 1
        assert registry["historical_ids_preserved"] is True
        assert registry["destructive_renaming"] is False
    finally:
        engine.close()


def test_missing_dependency_persists_problem_and_does_not_fetch_implicitly(tmp_path):
    engine = RuntimeEngine(tmp_path / "gap.sqlite3")
    try:
        result = engine.public_api.vertical_cognition("solve", question="Explain an undocumented mechanism", allow_acquisition=False)
        assert result["status"] == "PARTIAL"
        assert result["gaps"]
        assert result["acquisition"]["performed"] is False
        assert engine.store.get_node(result["problem_id"])["current_path_id"] == result["path"]["id"]
    finally:
        engine.close()
