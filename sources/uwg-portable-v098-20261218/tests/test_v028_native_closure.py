from __future__ import annotations

from worldgraph import RuntimeEngine
from worldgraph.comprehension import analyze
from worldgraph.contracts import SourceRecord


def _concept(engine, record_id: str, label: str, domain: str = "earth_science"):
    engine.store.put_node({"id": record_id, "label": label, "record_type": "concept",
                           "domain": domain, "provenance_ids": ["source-a"]}, "concept")


def _edge(engine, record_id: str, subject_id: str, subject: str, predicate: str,
          object_id: str, obj: str, *, source: str, relation_type: str = "classification_relation_candidate",
          domain: str = "earth_science"):
    engine.store.put_node({"id": subject_id, "label": subject, "record_type": "concept",
                           "domain": domain, "provenance_ids": [source]}, "concept")
    engine.store.put_node({"id": object_id, "label": obj, "record_type": "concept",
                           "domain": domain, "provenance_ids": [source]}, "concept")
    engine.store.put_node({"id": record_id, "label": f"{subject} {predicate} {obj}",
        "record_type": "semantic_knowledge_candidate", "subject_id": subject_id,
        "object_id": object_id, "surface_subject": subject, "surface_object": obj,
        "predicate": predicate, "relation_type": relation_type,
        "relation_interpretation": {"selected_family": "classification", "confidence_margin": 1.0},
        "source_proposition_id": f"prop-{record_id}", "source_parse_status": "candidate",
        "source_id": source, "source_locator": f"paragraph:{record_id}", "domain": domain,
        "conditions": [], "polarity": "positive", "modality": "asserted",
        "epistemic_status": "source_attributed_candidate"}, "semantic_knowledge_candidate")


def test_bidirectional_path_closes_across_sources_without_reversing_relations(tmp_path):
    engine = RuntimeEngine(tmp_path / "v028-path.sqlite3")
    try:
        _edge(engine, "r1", "a", "Alpha", "is_a", "b", "Beta", source="source-a")
        _edge(engine, "r2", "b", "Beta", "is_a", "c", "Gamma", source="source-b")
        answer = engine.public_api.vertical_cognition("answer", question="What relations link Alpha with Gamma?", use_memories=False)
        assert answer["status"] == "explanation_composed_from_candidates"
        assert answer["path"]["path_closed_in_scope"] is True, answer
        assert [step["relation_id"] for step in answer["evidence"]] == ["r1", "r2"]
        assert answer["rules"] == ["classification_transitivity_candidate"]
        assert answer["path"]["steps"][0]["source_id"] != answer["path"]["steps"][1]["source_id"]
        assert "inverse" not in answer["path"]["search_status"]
    finally:
        engine.close()


def test_partial_path_reports_grounded_missing_target_not_unrelated_edges(tmp_path):
    engine = RuntimeEngine(tmp_path / "v028-gap.sqlite3")
    try:
        _edge(engine, "r1", "a", "Alpha", "is_a", "b", "Beta", source="source-a")
        _concept(engine, "c", "Gamma")
        # A separate, lexically tempting relation must not be used to pad the failed path.
        _edge(engine, "r-unrelated", "x", "Gamma", "is_a", "y", "Delta", source="source-c")
        answer = engine.public_api.vertical_cognition("answer", question="What relations link Alpha with Gamma?", use_memories=False)
        assert answer["status"] == "PARTIAL"
        assert answer["path"]["path_closed_in_scope"] is False, answer["path"].get("dependency_details")
        assert all(step["relation_id"] != "r-unrelated" for step in answer["evidence"])
        assert "Gamma" in answer["missing_information"][0]
        detail = answer["path"]["dependency_details"][0]
        assert detail["to_anchors"] == ["Gamma"]
        assert detail["target_classified_incident_relation_count"] >= 1
    finally:
        engine.close()


def test_direct_definition_question_closes_on_source_linked_definition(tmp_path):
    engine = RuntimeEngine(tmp_path / "v028-definition.sqlite3")
    try:
        _edge(engine, "definition", "condensation", "Condensation", "is_a", "phase-change",
              "a process changing water vapor into liquid water", source="source-a")
        answer = engine.public_api.vertical_cognition("answer", question="What is condensation?", use_memories=False)
        assert answer["status"] == "explanation_composed_from_candidates"
        assert answer["path"]["path_closed_in_scope"] is True, {"steps": answer["path"].get("steps"), "dependencies": answer["path"].get("dependency_details")}
        assert "water vapor" in answer["answer"]
        assert answer["evidence"][0]["relation_id"] == "definition"
    finally:
        engine.close()


def test_failed_experience_changes_next_partial_route_choice(tmp_path):
    engine = RuntimeEngine(tmp_path / "v028-learning.sqlite3")
    try:
        _edge(engine, "a-route", "a", "Alpha", "is_a", "b", "Beta", source="source-a")
        _edge(engine, "z-route", "a", "Alpha", "is_a", "d", "Delta", source="source-a")
        _concept(engine, "g", "Gamma")
        question = "What relations link Alpha with Gamma?"
        without_experience = engine.public_api.vertical_cognition("answer", question=question,
            use_memories=False, use_experiences=False, max_relations=1)
        assert without_experience["status"] == "PARTIAL"
        assert without_experience["premises"] == ["a-route"]
        with_experience = engine.public_api.vertical_cognition("answer", question=question,
            use_memories=False, use_experiences=True, max_relations=1)
        assert with_experience["premises"] == ["z-route"]
        assert with_experience["path"]["path_closed_in_scope"] is False
        assert with_experience["path"]["experience_reuse"]["decision_modified"] is True
        assert "a-route" in with_experience["path"]["experience_reuse"]["avoided_relation_ids"]
    finally:
        engine.close()


def test_mixed_expression_reaches_allowlisted_method_and_persists_result(tmp_path):
    engine = RuntimeEngine(tmp_path / "v028-math.sqlite3")
    try:
        segmented = engine.public_api.vertical_cognition("segment_mixed", text="expr = x ** 2 / exp ( x ) >>> expr")
        expression = next(item for item in segmented["fragments"] if item["type"] == "mathematical_expression_candidate")
        executed = engine.public_api.vertical_cognition("execute_math", expression_id=expression["id"], objective="differentiate")
        assert executed["status"] == "executed_and_result_checked"
        assert executed["original_expression"] == "x ** 2 / exp ( x )"
        assert executed["reconstructed_expression"] == "x**2*exp(-x)"
        assert executed["result_record"]["result"]["result"] == "-x**2*exp(-x) + 2*x*exp(-x)"
        assert executed["result_record"]["verification"]["deterministic_result_check"] is True
        assert executed["source_code_executed"] is False
        assert engine.store.get_node(executed["result_record"]["id"]) is not None
    finally:
        engine.close()


def test_campaign_resume_can_scope_jobs_without_touching_other_pending_jobs(tmp_path):
    source_file = tmp_path / "sample.txt"
    source_file.write_text("A graph has vertices and edges. A directed edge has an orientation.", encoding="utf-8")
    engine = RuntimeEngine(":memory:", allowed_hosts={"science.example.org"}, allowed_file_roots={str(tmp_path)})
    try:
        engine.source_registry.register("science.example.org", license="CC BY 4.0",
            terms_url="https://science.example.org/license", attribution="Example authors", source_role="primary")
        item = {"url":"https://science.example.org/a", "domain":"computer_science", "title":"Graph",
                "acquisition_compatible":True, "license_status":"identified",
                "source_policy":{"license":"CC BY 4.0", "terms_url":"https://science.example.org/license",
                                 "attribution":"Example authors", "source_role":"primary"}}
        created = engine.public_api.scientific_campaign("create", campaign_id="scoped-resume", items=[item, {**item, "url":"https://science.example.org/b"}])
        first, second = created["job_ids"]
        for job_id in (first, second):
            engine.public_api.scientific_campaign("attach_local_file", job_id=job_id, path=str(source_file))
            job = engine.store.get_node(job_id)
            job["status"] = "ACQUIRING"
            engine.store.put_node(job, "scientific_acquisition_job")
        result = engine.public_api.scientific_campaign("resume", campaign_id="scoped-resume", job_ids=[second], limit=1)
        assert result["processed_count"] == 1
        assert engine.store.get_node(first)["status"] == "ACQUIRING"
        assert engine.store.get_node(second)["status"] == "COMPLETED_IN_SCOPE"
    finally:
        engine.close()


def test_campaign_character_budget_reaches_primary_comprehension():
    text = "Condensation is a phase change. Water vapor cools and becomes liquid. " * 100
    source = SourceRecord(id="source-budget", uri="https://science.example.org/page", media_type="text/plain",
                          content_hash="budget-hash", allowed=True, status="retrieved", domain="hydrology")
    result = analyze(text, source, max_characters=2000)
    coverage = result.knowledge.context["input_coverage"]
    assert coverage["characters_available"] == len(text)
    assert coverage["characters_processed"] <= 2000
    assert coverage["truncated"] is True


def test_scientific_gap_acquisition_comprehension_and_same_problem_resume(monkeypatch):
    from worldgraph.acquisition import AcquiredContent
    from worldgraph.contracts import stable_identifier
    import worldgraph.capabilities as capability_module

    host="science.example.org"
    engine=RuntimeEngine(":memory:",allowed_hosts={host})
    try:
        engine.source_registry.register(host,license="CC BY 4.0",terms_url=f"https://{host}/terms",
            attribution="Synthetic test publisher",source_role="primary",provider="Synthetic test publisher")
        url=f"https://{host}/coastal-water-cycle"
        acquired_text=("Evaporation transfers liquid water to vapor at the surface. "
                       "Cooling water vapor can produce condensation and liquid droplets. "
                       "Precipitation returns water to land and ocean. ")*30
        def fake_acquire(request_url,*args,**kwargs):
            return AcquiredContent(url=request_url,text=acquired_text,media_type="text/plain",content_hash="synthetic-test-hash",
                status=200,metadata={"title":"Coastal water cycle test source"},
                source_id=stable_identifier("test.scientific-source",request_url),
                access_conditions={"license":"CC BY 4.0","terms_url":f"https://{host}/terms"})
        monkeypatch.setattr(capability_module,"acquire",fake_acquire)
        result=engine.public_api.vertical_cognition("solve",question="How does cooling water vapor form droplets in the coastal cycle?",
            allow_acquisition=True,acquisition_items=[{"url":url,"domain":"hydrology",
                "title":"Coastal water cycle test source","license_status":"open_license_identified",
                "acquisition_compatible":True,"source_policy":{"license":"CC BY 4.0","terms_url":f"https://{host}/terms",
                    "attribution":"Synthetic test publisher","provider":"Synthetic test publisher","source_role":"primary"}}])
        assert result["acquisition"]["performed"] is True
        assert result["same_problem_identity_preserved"] is True
        job=result["acquisition"]["result"]["results"][0]
        assert job["status"]=="COMPLETED_IN_SCOPE"
        assert job["characters_processed"]>0 and job["proposition_count"]>0
        assert result["problem_id"] and result["path"]["id"]
        stored=engine.store.get_node(result["problem_id"])
        assert stored["id"]==result["problem_id"] and stored["acquisition_history"]
        assert stored["attempts"][-1]["gap_recheck"]["previously_open"] is True
    finally:
        engine.close()


def test_nested_enumeration_and_passive_naming_create_auditable_candidates(tmp_path):
    engine = RuntimeEngine(tmp_path / "v028-nested-path.sqlite3")
    try:
        _concept(engine, "satellites", "Orbiting satellites")
        _concept(engine, "water-cycle", "the water cycle")
        _concept(engine, "condensation", "condensation")
        engine.store.put_node({"id": "nested-list", "record_type": "semantic_proposition",
            "subject": "Orbiting satellites", "predicate": "collect",
            "object_value": "data relevant to all aspects of the hydrologic cycle including evaporation transpiration condensation precipitation and runoff",
            "subject_concept_id": "satellites", "object_concept_id": "list-object",
            "source_id": "science-source", "source_locator": "paragraph:4",
            "source_parse_status": "candidate", "epistemic_status": "asserted_in_source",
            "conditions": [], "qualifiers": {"arguments": [{"role": "subject", "dependency": "nsubj"}, {"role": "object", "dependency": "dobj"}]}}, "semantic_proposition")
        _concept(engine, "list-object", "data relevant to all aspects of the hydrologic cycle including evaporation transpiration condensation precipitation and runoff")
        engine.store.put_node({"id": "alias", "record_type": "semantic_proposition", "subject": "the water cycle",
            "predicate": "call", "object_value": "the hydrologic cycle in many scientific textbooks and educational materials",
            "subject_concept_id": "water-cycle", "object_concept_id": "hydrologic-label", "source_id": "science-source",
            "source_locator": "paragraph:1", "source_parse_status": "candidate", "epistemic_status": "asserted_in_source",
            "conditions": [], "context": {"surface_predicate": "called"}, "qualifiers": {"arguments": [
                {"role": "subject", "dependency": "nsubjpass"}, {"role": "complement", "dependency": "oprd"}]}}, "semantic_proposition")
        _concept(engine, "hydrologic-label", "the hydrologic cycle in many scientific textbooks and educational materials")
        built = engine.public_api.vertical_cognition("g1_to_g2", proposition_ids=["nested-list", "alias"])
        assert any(item["surface_subject"] == "condensation" and item["surface_object"] == "hydrologic cycle"
                   for item in built["derived_nested_candidates"])
        assert any(item["surface_predicate"] == "also_named_as" for item in built["derived_nested_candidates"])
        persisted = [engine.store.get_node(item["id"]) for item in built["derived_nested_candidates"]]
        assert all(item and item["epistemic_status"].endswith("candidate") for item in persisted)
        assert all(item["context"].get("identity_merge_performed") is False
                   for item in persisted if item.get("surface_predicate") == "also_named_as")
    finally:
        engine.close()


def test_incidental_if_inside_noun_complement_does_not_make_condition_relation():
    from worldgraph.vertical_cognition import _relation_interpretations
    result = _relation_interpretations({"subject": "the water cycle", "predicate": "call",
        "object_value": "the hydrologic cycle in many scientific textbooks", "context": {"surface_predicate": "called"},
        "qualifiers": {"arguments": [{"role": "subject", "dependency": "nsubjpass"},
            {"role": "complement", "dependency": "oprd"}]}, "conditions": [], "domain": "hydrology"})
    assert result["selected_family"] == "identity"
    assert result["status"] == "relation_type_candidate"
