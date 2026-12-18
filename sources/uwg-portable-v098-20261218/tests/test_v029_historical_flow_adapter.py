from worldgraph.ordered_meaning_flow import (
    CausalClaimLevel,
    FlowFamily,
    check_path_closure,
    find_temporal_path,
    flow_from_relation,
    validate_causal_promotion,
)
from worldgraph import RuntimeEngine
from worldgraph.contracts import KnowledgeSummary, SourceRecord
from worldgraph.runtime import RuntimeContext
from worldgraph.scientific_campaign import _substantive_comprehension
import pytest


def test_historical_flow_adapter_preserves_causal_claim_as_unverified():
    flow = flow_from_relation({
        "id": "g2-cause",
        "subject_id": "condensation",
        "object_id": "cycle",
        "predicate": "causes",
        "relation_interpretation": {"selected_family": "causal"},
        "provenance_ids": ["source-a"],
        "epistemic_status": "semantic_relation_candidate",
    }, flow_id="flow-cause")
    assert flow.family is FlowFamily.CAUSAL_CLAIM
    assert flow.relation_type == CausalClaimLevel.LINGUISTIC_CAUSAL_CLAIM.value
    assert flow.epistemic_status == "candidate_causal_claim"
    assert flow.provenance_ids == ("source-a",)
    assert validate_causal_promotion(CausalClaimLevel.PHYSICAL_CAUSAL_EVIDENCE.value)["valid"] is False
    assert validate_causal_promotion(CausalClaimLevel.VALIDATED_CAUSAL_PROOF.value,
                                     evidence_refs=["independent-evidence"])["truth_established"] is False


def test_temporal_path_composes_only_forward_temporal_edges():
    rows = [
        {"id": "f1", "family": "TEMPORAL_ORDER", "source_object": "a", "target_object": "b", "relation_type": "BEFORE"},
        {"id": "f2", "family": "TEMPORAL_ORDER", "source_object": "b", "target_object": "c", "relation_type": "PRECEDES"},
        {"id": "causal", "family": "CAUSAL_CLAIM", "source_object": "c", "target_object": "a", "relation_type": "LINGUISTIC_CAUSAL_CLAIM"},
    ]
    result = find_temporal_path(rows, "a", "c")
    assert result.status == "DIRECT_OR_COMPOSED_TEMPORAL_ORDER"
    assert result.flow_ids == ("f1", "f2")
    assert find_temporal_path(rows, "c", "a").status == "NO_SUPPORTED_TEMPORAL_PATH"


def test_semantic_closure_is_not_the_same_as_a_found_path():
    relation = {"id": "edge", "subject_id": "a", "object_id": "b", "conditions": []}
    closed = check_path_closure([relation], goal_satisfied=True, missing_dependencies=[], has_identity=lambda x: x in {"a", "b"})
    assert closed["status"] == "RESOLVED_IN_SCOPE"
    assert closed["scientific_truth_established"] is False
    partial = check_path_closure([relation], goal_satisfied=True, missing_dependencies=["condition unknown"], has_identity=lambda _: True)
    assert partial["status"] == "PARTIAL"
    conflicted = check_path_closure([relation | {"context": {"active_contradictions": ["claim-2"]}}],
        goal_satisfied=True, missing_dependencies=[], has_identity=lambda _: True)
    assert conflicted["status"] == "PARTIAL"
    assert conflicted["semantic_blockers"] == [{"record_id": "edge", "reason": "active_contradictions", "references": ["claim-2"]}]


def test_native_answer_composer_consumes_persisted_source_linked_summary(tmp_path):
    engine = RuntimeEngine(tmp_path / "summary-answer.sqlite3")
    try:
        source = SourceRecord(uri="https://example.org/water", title="Water phase source", domain="physics")
        engine.store.put_node(source, "source")
        summary = KnowledgeSummary(label="Water phase historical summary", content="Pressure changes the boiling point of water.",
            domain="physics", provenance_ids=[source.id], record_type="native_semantic_summary",
            context={"claims": [{"text": "Pressure changes the boiling point of water.", "source_record_ids": [source.id]}], "source_id": source.id})
        engine.store.put_node(summary, "knowledge_summary")
        result = engine.public_api.vertical_cognition("answer", question="How does pressure change water boiling point?")
        assert summary.id in {item["summary_id"] for item in result["historical_summary_contributions"]}
        assert "Persisted source-linked summary candidate" in result["answer"]
        assert source.id in result["historical_summary_contributions"][0]["provenance_ids"]
    finally:
        engine.close()


def test_source_placeholder_with_zero_processed_characters_is_not_completed_acquisition():
    assert not _substantive_comprehension("source-1", 0, knowledge=["empty-placeholder"])
    assert _substantive_comprehension("source-1", 1, knowledge=["structured-result"])
    assert not _substantive_comprehension("source-1", 100, knowledge=[])


def test_canonical_g2_to_g3_consumes_flow_and_world_transformation_candidate(tmp_path):
    engine = RuntimeEngine(tmp_path / "v029.sqlite3")
    try:
        engine.store.put_node({"id": "water-vapor", "label": "water vapor", "record_type": "concept",
            "semantic_type": "world_state"}, "concept")
        engine.store.put_node({"id": "liquid-water", "label": "liquid water", "record_type": "concept",
            "semantic_type": "world_state"}, "concept")
        proposition = {"id": "prop-condensation", "record_type": "semantic_proposition",
            "subject": "water vapor", "subject_concept_id": "water-vapor", "predicate": "condenses into",
            "object_value": "liquid water", "object_concept_id": "liquid-water", "source_id": "source-science",
            "source_locator": "section:1", "parse_status": "candidate", "epistemic_status": "asserted_in_source",
            "domain": "physics", "conditions": [{"text": "under stated conditions", "epistemic_status": "source_condition_candidate"}],
            "polarity": "positive", "modality": "asserted", "qualifiers": {"arguments": [
                {"role": "subject", "dependency": "nsubj"}, {"role": "complement", "dependency": "obl", "marker": "into"}]}}
        engine.store.put_node(proposition, "semantic_proposition")
        g2 = engine.public_api.vertical_cognition("g1_to_g2", proposition_ids=[proposition["id"]])
        assert len(g2["items"]) == 1
        g3 = engine.public_api.vertical_cognition("g2_to_g3", knowledge_ids=[g2["items"][0]["id"]], label="phase transition")
        structure = g3["structure"]
        assert structure["state_transformation_ids"]
        transition = structure["state_transformations"][0]
        assert transition["source_endpoint_id"] == "water-vapor"
        assert transition["target_endpoint_id"] == "liquid-water"
        assert transition["execution_status"] == "DESCRIPTIVE_NOT_SIMULATED"
        assert transition["context"]["physical_validity"] == "not_independently_evaluated"
    finally:
        engine.close()


def test_method_experience_is_a_fingerprint_checked_procedure_reference(tmp_path):
    engine = RuntimeEngine(tmp_path / "procedure-replay.sqlite3")
    try:
        executed = engine.public_api.execute_method("math.differentiate", expression="x**2", variable="x")
        assert executed["status"] == "executed_and_result_checked"
        bundle_id = executed["execution"]["payload"]["procedure_bundle_id"]
        bundle = engine.store.get_node(bundle_id)
        assert bundle["operation"] == "math.differentiate"
        assert bundle["code_fingerprint"]["module_sha256"]
        assert bundle["replay_policy"]["eval_exec"] is False
        listed = engine.public_api.semantic_learning("method_procedure_retrieve", query="differentiate expression", required_inputs=["expression"])
        assert any(item["bundle_id"] == bundle_id and item["compatible"] for item in listed["candidates"])
        selected = engine.public_api.semantic_learning("method_select", query="differentiate expression", required_inputs=["expression"])
        assert any(bundle_id in item["procedure_bundle_ids"] for item in selected["candidates"] if item["operation"] == "math.differentiate")
        replay = engine.public_api.semantic_learning("method_procedure_replay", bundle_id=bundle_id)
        assert replay["status"] == "replayed"
        assert replay["result"]["result"] == "2*x"
        assert replay["receipt"]["arbitrary_code_executed"] is False
        problem_id = "problem-composed-math"
        engine.store.put_node({"id": problem_id, "label": "differentiate a parsed expression", "method_composition_ids": [], "method_execution_ids": []}, "cognitive_problem")
        composed = engine.public_api.semantic_learning("method_compose", problem_id=problem_id, inputs={}, steps=[
            {"operation": "math.parse_explicit", "inputs": {"expression": "x**2"}},
            {"operation": "math.differentiate", "inputs": {"expression": "$previous_result.parsed_expression", "variable": "x"}},
        ])
        assert composed["status"] == "executed_and_checked"
        assert composed["reintegrated_problem_id"] == problem_id
        assert len(engine.store.get_node(problem_id)["method_execution_ids"]) == 2
        assert engine.store.get_node(problem_id)["method_composition_ids"] == [composed["plan"]["id"]]
        assert composed["results"][1]["result"]["result"] == "2*x"
    finally:
        engine.close()


def test_historical_exact_arithmetic_is_allowlisted_and_reintegrated(tmp_path):
    engine = RuntimeEngine(tmp_path / "exact-arithmetic.sqlite3")
    try:
        problem_id = "problem-exact-arithmetic"
        engine.store.put_node({"id": problem_id, "label": "evaluate exact rational expression",
            "method_composition_ids": [], "method_execution_ids": []}, "cognitive_problem")
        composed = engine.public_api.semantic_learning("method_compose", problem_id=problem_id, inputs={}, steps=[
            {"operation": "math.evaluate_arithmetic", "inputs": {"expression": "0.1 + 1/5"}}
        ])
        assert composed["status"] == "executed_and_checked"
        result = composed["results"][0]["result"]
        assert result["result"] == "3/10"
        assert result["numerator"] == 3 and result["denominator"] == 10
        assert result["arbitrary_code_executed"] is False
        assert composed["reintegrated_problem_id"] == problem_id
        execution = engine.store.get_node(composed["results"][0]["execution_id"])
        bundle_id = execution["payload"]["procedure_bundle_id"]
        new_problem_id = "problem-exact-arithmetic-reuse"
        engine.store.put_node({"id": new_problem_id, "label": "Reuse exact arithmetic method on new expression",
            "method_execution_ids": [], "method_replay_ids": [], "method_results": []}, "cognitive_problem")
        replay = engine.public_api.semantic_learning("method_procedure_replay", bundle_id=bundle_id,
            inputs={"expression": "0.25 + 3/8"}, problem_id=new_problem_id)
        assert replay["status"] == "replayed"
        assert replay["result"]["result"] == "5/8"
        assert replay["reintegrated_problem_id"] == new_problem_id
        assert engine.store.get_node(new_problem_id)["method_results"][0]["result"]["result"] == "5/8"
        with pytest.raises(ValueError, match="Unsupported arithmetic syntax"):
            engine.public_api.execute_method("math.evaluate_arithmetic", expression="__import__('os').system('x')")
    finally:
        engine.close()


def test_multidimensional_observation_delta_requires_compatible_units(tmp_path):
    engine = RuntimeEngine(tmp_path / "point-delta.sqlite3")
    try:
        dimensions = {"temperature": {"dimension": "temperature", "unit": "degC", "frame": "test"}}
        first = engine.public_api.native_memory("record", category="point", label="first", payload={
            "coordinates": {"temperature": 10.0}, "dimensions": dimensions, "space_id": "same-space"})
        second = engine.public_api.native_memory("record", category="point", label="second", payload={
            "coordinates": {"temperature": 12.5}, "dimensions": dimensions, "space_id": "same-space"})
        result = engine.public_api.native_memory("compare_points", left_point_id=first["id"], right_point_id=second["id"])
        assert result["status"] == "CANDIDATE_DATA_COMPARISON"
        assert result["comparison"]["deltas"]["temperature"]["delta"] == 2.5
        assert result["comparison"]["causality_established"] is False
        assert result["comparison"]["temporal_order_established"] is False
        answer = engine.public_api.vertical_cognition("answer", question="What changed in temperature between these two measured points?",
            use_memories=True, use_experiences=False)
        contribution = next(item for item in answer["path"]["memory_context_contributions"]
                            if item.get("memory_type") == "PointCloudComparisonV029")
        assert answer["quantitative_memory_consumed"] is True
        assert contribution["status"] == "CONTRIBUTION_CONSUMED"
        assert "neither temporal order nor causality" in answer["answer"]
    finally:
        engine.close()


def test_multidimensional_observation_delta_rejects_space_mismatch(tmp_path):
    engine = RuntimeEngine(tmp_path / "point-delta-space.sqlite3")
    try:
        dimensions = {"pressure": {"dimension": "pressure", "unit": "hPa", "frame": "test"}}
        first = engine.public_api.native_memory("record", category="point", payload={"coordinates": {"pressure": 1}, "dimensions": dimensions, "space_id": "A"})
        second = engine.public_api.native_memory("record", category="point", payload={"coordinates": {"pressure": 2}, "dimensions": dimensions, "space_id": "B"})
        with pytest.raises(ValueError, match="shared coordinate space"):
            engine.public_api.native_memory("compare_points", left_point_id=first["id"], right_point_id=second["id"])
    finally:
        engine.close()


def test_multidimensional_observation_delta_omits_corrupt_unit_axis(tmp_path):
    engine = RuntimeEngine(tmp_path / "point-delta-corrupt-unit.sqlite3")
    try:
        dimensions = {
            "pressure": {"dimension": "pressure", "unit": "hPa", "frame": "test"},
            "temperature": {"dimension": "temperature", "unit": "\ufffdC", "frame": "test"},
        }
        first = engine.public_api.native_memory("record", category="point", label="first", payload={
            "coordinates": {"pressure": 1.0, "temperature": 10.0}, "dimensions": dimensions, "space_id": "same"})
        second = engine.public_api.native_memory("record", category="point", label="second", payload={
            "coordinates": {"pressure": 2.0, "temperature": 11.0}, "dimensions": dimensions, "space_id": "same"})
        result = engine.public_api.native_memory("compare_points", left_point_id=first["id"], right_point_id=second["id"])
        assert result["comparison"]["deltas"]["pressure"]["delta"] == 1.0
        assert result["comparison"]["omitted_axes"] == [{"axis": "temperature", "reason": "dimension_unit_or_frame_not_well_formed"}]
    finally:
        engine.close()


def test_memzum_adaptation_consumes_only_an_explicit_upstream_signal(tmp_path):
    engine = RuntimeEngine(tmp_path / "memzum-adapter.sqlite3")
    try:
        unknown = engine.public_api.memory_activation_action("memzum_assess")
        assert unknown["status"] == "ACTIVATION_UNKNOWN"
        assert unknown["memory_required"] is None
        assert unknown["retrieval_performed"] is False

        required = engine.public_api.memory_activation_action("memzum_assess",
            memory_packet_required=True, axis_13_memory=0.8,
            memory_relevance_signal=0.7, domain_detected="mathematics")
        assert required["status"] == "MEMORY_REQUIRED_SIGNAL_PRESENT"
        assert required["memory_required"] is True
        assert required["activation_basis"]["axis_13_memory"] == 0.8
        assert required["memory_write"] is False

        blocked = engine.public_api.memory_activation_action("memzum_assess",
            memory_packet_required=True, is_adversarial=True)
        assert blocked["status"] == "BLOCKED_ADVERSARIAL"
        assert blocked["memory_required"] is False
        assert blocked["retrieval_performed"] is False
    finally:
        engine.close()


def test_memzum_adaptation_does_not_infer_activation_from_untyped_values(tmp_path):
    engine = RuntimeEngine(tmp_path / "memzum-adapter-invalid.sqlite3")
    try:
        with pytest.raises(ValueError, match="explicit boolean canonical signal"):
            engine.public_api.memory_activation_action("memzum_assess", memory_packet_required="yes")
        with pytest.raises(ValueError, match="finite numeric observation"):
            engine.public_api.memory_activation_action("memzum_assess", memory_packet_required=True,
                axis_13_memory=float("nan"))
    finally:
        engine.close()


def test_historical_fractal_nested_membership_contract_is_checked_explicitly(tmp_path):
    engine = RuntimeEngine(tmp_path / "fractal-hierarchy.sqlite3")
    try:
        valid = engine.public_api.native_memory("validate_fractal_hierarchy", levels=[
            {"level": "system", "members": ["a", "b", "c"]},
            {"level": "subsystem", "members": ["a", "b"]},
            {"level": "component", "members": ["a"]},
        ])
        assert valid["status"] == "NESTED_MEMBERSHIP_VALID"
        assert all(check["subset_holds"] for check in valid["checks"])
        assert valid["membership_inferred"] is False
        invalid = engine.public_api.native_memory("validate_fractal_hierarchy", levels=[
            {"level": "system", "members": ["a", "b"]},
            {"level": "subsystem", "members": ["a", "outside"]},
        ])
        assert invalid["status"] == "NESTED_MEMBERSHIP_NOT_VALID"
        assert invalid["checks"][0]["members_outside_parent"] == ["outside"]
    finally:
        engine.close()


def test_historical_continuum_context_comparison_preserves_prior_state(tmp_path):
    engine = RuntimeEngine(tmp_path / "continuum-compare.sqlite3")
    try:
        before = engine.public_api.native_memory("record", category="continuum_context",
            label="before", payload={"phase": "vapor", "conditions": {"temperature": 100}},
            referenced_ids=[])
        after = engine.public_api.native_memory("record", category="continuum_context",
            label="after", payload={"phase": "liquid", "conditions": {"temperature": 99}},
            referenced_ids=[])
        compared = engine.public_api.native_memory("compare_continuum",
            before_id=before["id"], after_id=after["id"])
        assert compared["status"] == "CONTEXTS_COMPARED"
        assert {item["path"] for item in compared["state_changes"]} == {"conditions.temperature", "phase"}
        assert compared["history_overwritten"] is False
        assert compared["actions_replayed"] is False
        assert compared["historical_divergence_value"]["status"] == "NOT_INTERPRETED"
    finally:
        engine.close()


def test_swarm_signal_rank_keeps_distinct_actor_counts_separate_from_truth(tmp_path):
    engine = RuntimeEngine(tmp_path / "swarm-actor-counts.sqlite3")
    try:
        target = {"id": "route-a", "record_type": "dynamic_path_candidate", "label": "candidate route"}
        engine.store.put_node(target, "dynamic_path_candidate")
        for actor, outcome in (("actor-1", "success"), ("actor-2", "success"), ("actor-1", "partial")):
            engine.public_api.native_memory("signal", referenced_ids=["route-a"], outcome=outcome,
                context={"actor_id": actor, "domain": "science"}, weight=1.0)
        result = engine.public_api.native_memory("signal_rank", domain="science", limit=10)
        item = next(row for row in result["ranked"] if row["record_id"] == "route-a")
        assert item["signals"] == 3
        assert item["distinct_actor_count"] == 2
        assert item["actor_counts_are_consensus"] is False
        assert item["actors_are_independent_evidence"] is False
        assert result["truth_effect"] is False
    finally:
        engine.close()


def test_srl_context_reload_pack_reconstructs_readonly_exploration_context(tmp_path):
    engine = RuntimeEngine(tmp_path / "srl-reload-pack.sqlite3")
    try:
        exploration = {"id": "exploration-resume", "record_type": "exploration",
            "label": "Continue hydrology explanation", "objective": "Explain condensation mechanism",
            "domain": "earth_science", "status": "partial", "path_ids": [], "hypothesis_ids": [],
            "outcome_ids": [], "obstacle_ids": []}
        engine.store.put_node(exploration, "exploration")
        result = engine.public_api.memory_activation_action("session_reload_pack",
            exploration_id=exploration["id"], reload_zone="COLD", deep_recall=True,
            axes=["objective", "dependencies"])
        pack = result["pack"]
        assert result["status"] == "CONTEXT_RELOAD_PACK_BUILT"
        assert pack["exploration_id"] == exploration["id"]
        assert pack["deep_recall_used"] is True
        assert pack["readonly"] is True and pack["memory_write"] is False
        assert result["records_persisted"] is False
        assert engine.store.get_node(exploration["id"])["objective"] == "Explain condensation mechanism"
        with pytest.raises(ValueError, match="must be caller supplied"):
            engine.public_api.memory_activation_action("session_reload_pack", exploration_id=exploration["id"])
    finally:
        engine.close()


def test_g3_preserves_explicitly_selected_historical_relations(tmp_path):
    engine = RuntimeEngine(tmp_path / "explicit-g3-selection.sqlite3")
    try:
        left = {"id": "water-left", "label": "water", "record_type": "concept"}
        right = {"id": "water-right", "label": "liquid form", "record_type": "concept"}
        engine.store.put_node(left, "concept")
        engine.store.put_node(right, "concept")
        ids = []
        for suffix, predicate, family in (("a", "stored_as", "property"), ("b", "flows_between", "flow")):
            rid = f"historical-relation-{suffix}"
            engine.store.put_node({"id": rid, "record_type": "semantic_knowledge_candidate",
                "subject_id": left["id"], "object_id": right["id"], "source_proposition_id": f"proposition-{suffix}",
                "predicate": predicate, "relation_type": f"{family}_relation_candidate", "surface_subject": "water",
                "surface_predicate": predicate, "surface_object": "liquid form", "conditions": [],
                "relation_interpretation": {"selected_family": family}, "provenance_ids": ["historical-source"]},
                "semantic_knowledge_candidate")
            ids.append(rid)

        result = engine.public_api.vertical_cognition("g2_to_g3", knowledge_ids=ids,
            objective="unrelated lexical query", label="Explicit historical selection")
        assert result["status"] == "candidate_structure_constructed"
        assert result["structure"]["knowledge_ids"] == ids
        assert {edge["relation_interpretation"]["selected_family"] for edge in result["structure"]["edges"]} == {"property", "flow"}
    finally:
        engine.close()


def test_historical_hydrology_predicates_reach_typed_candidate_families(tmp_path):
    engine = RuntimeEngine(tmp_path / "historical-hydrology-relations.sqlite3")
    try:
        examples = (("Fresh water", "store_in", "liquid form", "property"),
                    ("water", "change_form", "liquid solid and gas", "transformation"),
                    ("Runoff", "carry", "chemicals and sediment", "flow"),
                    ("Climate change", "impact", "water quality", "interaction"))
        for index, (subject, predicate, object_value, expected) in enumerate(examples):
            result = engine.registry.invoke("semantic.relation.classify_v027",
                RuntimeContext(engine.store, f"hydrology-relation-{index}"),
                {"proposition": {"id": f"hydrology-proposition-{index}", "subject": subject,
                    "predicate": predicate, "object_value": object_value, "domain": "hydrology",
                    "epistemic_status": "asserted_in_source"}})
            assert result["selected_family"] == expected
            assert result["status"] == "relation_type_candidate"
    finally:
        engine.close()

