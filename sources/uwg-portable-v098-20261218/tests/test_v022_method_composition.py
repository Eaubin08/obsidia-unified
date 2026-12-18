from worldgraph import RuntimeEngine
from worldgraph.contracts import stable_identifier
from worldgraph.runtime import RuntimeContext


def test_dynamic_math_plan_composes_native_simplify_differentiate_and_verify():
    engine = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(engine.store, "v022-math-plan")
        result = engine.registry.invoke("method.solve_problem", ctx, {
            "objective": "simplify and differentiate this polynomial, then verify the derivative",
            "inputs": {"expression": "x**2 + 2*x + x", "variable": "x"},
        })
        execution = result["executions"][0]
        assert [x["operation"] for x in execution["steps"]] == [
            "math.simplify", "math.differentiate", "math.verify_derivative"
        ]
        assert execution["final_state"]["simplified_expression"] == "x*(x + 3)"
        assert execution["final_state"]["derivative"] == "2*x + 3"
        assert execution["final_state"]["verification"]["verified"] is True
        assert result["outcome"] == "success"
        assert execution["experience"]["record_type"] == "cognitive_method_experience"
    finally:
        engine.close()


def test_method_experience_is_reused_on_a_new_compatible_expression():
    engine = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(engine.store, "v022-experience-first")
        objective = "simplify and differentiate the polynomial, then verify the derivative"
        engine.registry.invoke("method.solve_problem", ctx, {
            "objective": objective,
            "inputs": {"expression": "x**2 + x + x", "variable": "x"},
        })
        selected = engine.registry.invoke("method.select_problem", ctx, {
            "objective": objective,
            "inputs": {"expression": "x**3 + x + x", "variable": "x"},
        })
        assert selected["plan"]["experience"]["influenced_plan"] is True
        assert selected["plan"]["experience"]["reused_experience_id"]
        second = engine.registry.invoke("method.execute_dynamic", ctx, {"plan_id": selected["plan"]["id"]})
        assert second["outcome"] == "success"
        assert second["final_state"]["verification"]["verified"] is True
    finally:
        engine.close()


def test_cognitive_composition_executes_alternative_memory_path_after_abstention():
    engine = RuntimeEngine(":memory:")
    try:
        source_id = "source-cognitive-method"
        prop = {"id": "prop-cognitive-method", "source_id": source_id, "subject": "It",
                "predicate": "affects", "object_value": "the process", "domain": "science",
                "language": "en", "source_locator": "sentence:2:token:1", "conditions": [],
                "context": {"reference_status": "unresolved_pronoun"}, "epistemic_status": "candidate"}
        engine.store.put_node(prop, "semantic_proposition")
        issue_id = stable_identifier("test-v022-cognitive-issue", prop["id"])
        issue = {"id": issue_id, "label": "Resolve reference", "record_type": "cognitive_reconstruction_problem",
                 "problem_type": "reference", "state": "DETECTED", "original_proposition_id": prop["id"],
                 "original_proposition": prop, "defect": "unresolved reference", "provenance_ids": [source_id]}
        engine.store.put_node(issue, "cognitive_reconstruction_problem")
        ctx = RuntimeContext(engine.store, "v022-cognitive-plan")
        result = engine.registry.invoke("method.solve_problem", ctx, {"problem_id": issue_id, "allow_reorientation": True})
        assert result["executions"]
        assert result["executions"][0]["outcome"] == "partial"
        assert result["reorientation"]["status"] == "reoriented_and_executed"
        assert result["executions"][0]["plan"]["memory_strategy"] == "lexical"
        assert result["executions"][1]["plan"]["memory_strategy"] == "progressive_context"
        assert "memory.context_expand" in [x["operation"] for x in result["executions"][1]["plan"]["steps"]]
        assert result["executions"][1]["final_state"]["verification"]["safe_abstention"] is True
        assert engine.store.get_node(prop["id"])["subject"] == "It"
    finally:
        engine.close()


def test_dynamic_integral_is_composed_with_symbolic_verification():
    engine = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(engine.store, "v022-integral")
        result = engine.registry.invoke("method.solve_problem", ctx, {
            "objective": "integrate the polynomial and verify its antiderivative",
            "inputs": {"expression": "3*x**2 + 2*x", "variable": "x"},
        })
        execution = result["executions"][0]
        assert [x["operation"] for x in execution["steps"]] == ["math.integrate", "math.verify_integral"]
        assert execution["final_state"]["verification"]["verified"] is True
        assert result["outcome"] == "success"
    finally:
        engine.close()


def test_dynamic_unit_conversion_and_statistics_use_native_allowlisted_executor():
    engine = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(engine.store, "v022-units-stats")
        converted = engine.registry.invoke("method.solve_problem", ctx, {
            "objective": "convert this physical unit",
            "inputs": {"value": 1000, "from_unit": "meter", "to_unit": "kilometer"},
        })
        assert converted["executions"][0]["final_state"]["converted_quantity"]["converted_value"] == 1
        stats = engine.registry.invoke("method.solve_problem", ctx, {
            "objective": "describe the mean and median of these statistics",
            "inputs": {"values": [1, 2, 3, 4], "provenance_ids": ["public-dataset-1"]},
        })
        result = stats["executions"][0]["final_state"]["statistics"]
        assert result["mean"] == 2.5 and result["median"] == 2.5
        assert stats["selection"]["plan"]["provenance_ids"] == ["public-dataset-1"]
    finally:
        engine.close()


def test_structured_active_memory_changes_reference_candidate_score():
    from worldgraph.contracts import RelationRecord
    engine = RuntimeEngine(":memory:")
    try:
        source_id = "source-v023-memory-effect"
        concept_id = stable_identifier("test-v023-concept", "groundwater")
        engine.store.put_node({"id": concept_id, "label": "groundwater", "canonical_label": "groundwater", "domain": "hydrology"}, "concept")
        antecedent = {"id": "v023-antecedent", "source_id": source_id, "subject": "Groundwater", "subject_concept_id": concept_id,
                      "predicate": "flows", "object_value": "slowly", "domain": "hydrology", "language": "en",
                      "source_locator": "sentence:1:token:1", "conditions": [], "context": {"canonical_label": "groundwater"}, "epistemic_status": "asserted_in_source"}
        target = {"id": "v023-target", "source_id": source_id, "subject": "It", "predicate": "moves", "object_value": "slowly",
                  "domain": "hydrology", "language": "en", "source_locator": "sentence:2:token:1", "conditions": [],
                  "context": {"reference_status": "unresolved_pronoun"}, "epistemic_status": "candidate"}
        engine.store.put_node(antecedent, "semantic_proposition")
        engine.store.put_node(target, "semantic_proposition")
        definition_id = "v023-groundwater-definition"
        engine.store.put_node({"id": definition_id, "label": "groundwater definition", "canonical_id": concept_id,
                               "definition": "water stored beneath land surface", "epistemic_status": "candidate"}, "definition")
        edge = RelationRecord(id=stable_identifier("test-v023-anchor", target["id"], concept_id), subject_id=target["id"],
                              object_id=concept_id, participants=[target["id"], concept_id], predicate="CONTEXT_ANCHOR",
                              semantic={"basis": "synthetic test fixture"}, epistemic_status="candidate", uncertainty=.2,
                              context={"source_local": True})
        engine.store.put_edge(edge)
        engine.store.put_edge(RelationRecord(id=stable_identifier("test-v023-definition-anchor", target["id"], definition_id),
                              subject_id=target["id"], object_id=definition_id, participants=[target["id"], definition_id],
                              predicate="DEFINITION_CONTEXT", epistemic_status="candidate", uncertainty=.2,
                              context={"source_local": True}))
        issue_id = stable_identifier("test-v023-problem", target["id"])
        issue = {"id": issue_id, "label": "Resolve reference", "record_type": "cognitive_reconstruction_problem", "problem_type": "reference",
                 "state": "DETECTED", "original_proposition_id": target["id"], "original_proposition": target,
                 "defect": "unresolved pronoun", "provenance_ids": [source_id]}
        engine.store.put_node(issue, "cognitive_reconstruction_problem")
        ctx = RuntimeContext(engine.store, "v023-memory-effect")
        result = engine.registry.invoke("method.solve_problem", ctx, {"problem_id": issue_id, "allow_reorientation": False})
        execution = result["executions"][0]
        reconstruction = execution["final_state"].get("reconstruction", {})
        assert "problem.decompose" in [x["operation"] for x in execution["plan"]["steps"]]
        assert reconstruction["memory_effects"]["structured_records_consumed"] > 0
        assert any("active_memory_explicitly_anchors_candidate" in c["reasons"] for c in reconstruction["candidates"])
        assert reconstruction["memory_effects"]["candidate_scores_with_reactivated_identity_group"] > 0
        assert any("stable_identity_reactivated_across_representations_not_independent_evidence" in c["reasons"] for c in reconstruction["candidates"])
        assert reconstruction["status"] == "CANDIDATE_RECONSTRUCTION"
        assert execution["final_state"]["verification"]["scientific_truth_verified"] is False
        assert engine.store.get_node(target["id"])["subject"] == "It"
    finally:
        engine.close()


def test_experience_generalization_requires_multiple_verified_compatible_successes():
    engine = RuntimeEngine(":memory:")
    try:
        experiences = []
        for index in range(2):
            record = {"id": f"experience-{index}", "record_type": "cognitive_method_experience", "epistemic_status": "observed_process",
                      "payload": {"family": "mathematics", "problem_type": "mathematical", "outcome": "success",
                                  "verified": True, "operations": ["math.differentiate", "math.verify_derivative"],
                                  "preconditions": ["expression", "variable"], "reusable_as_evidence": False}}
            engine.store.put_node(record, "cognitive_method_experience")
            experiences.append(record["id"])
        ctx = RuntimeContext(engine.store, "v023-generalize")
        result = engine.registry.invoke("method.experience.generalize", ctx, {"experience_ids": experiences})
        assert result["status"] == "generalized_candidate"
        candidate = result["generalization"]
        assert candidate["status"] == "GENERALIZED_CANDIDATE"
        assert candidate["reusable"] is False
        assert candidate["automatic_code_generation"] is False
    finally:
        engine.close()


def test_v023_registry_exposes_intermediate_cognitive_operations():
    engine = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(engine.store, "v023-operation-registry")
        result = engine.registry.invoke("method.registry.v023", ctx, {})
        operations = result["operations"]
        assert {"problem.decompose", "memory.context_expand", "memory.group_occurrences",
                "experience.retrieve", "experience.compare", "semantics.reconstruct_from_memory",
                "language.reconstruct_arguments", "semantics.compose_propositions",
                "language.reformulate_proposition"}.issubset(operations)
    finally:
        engine.close()
