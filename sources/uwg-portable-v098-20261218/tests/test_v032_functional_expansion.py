from __future__ import annotations

import pytest

from worldgraph.contracts import RelationRecord, SourceRecord, stable_identifier
from worldgraph.runtime import RuntimeContext, RuntimeEngine


@pytest.fixture
def runtime(tmp_path):
    engine = RuntimeEngine(tmp_path / "v032-functional.sqlite3")
    context = RuntimeContext(engine.store, "v032-test")
    source = SourceRecord(id="source:v032-test", uri="fixture:v032", title="Synthetic test fixture",
                          allowed=True, status="retrieved", domain="test", content_hash="v032-fixture")
    engine.store.put_node(source, "source")
    try:
        yield engine, context
    finally:
        engine.close()


def test_v032_capabilities_are_registered_in_the_canonical_runtime(runtime):
    engine, _ = runtime
    expected = {
        "representation.convert_v032", "representation.reconstruct_v032", "representation.compare_v032",
        "domain.schema.register_v032", "domain.schema.extend_v032", "domain.schema.compare_v032",
        "relations.compose_candidate_v032", "spatial.bounds.compare_v032", "multimodal.science_chain_v032",
        "sources.cache.reuse_v032", "scientific.model.readiness_v032",
        "scientific.result.compare_observation_v032", "revision.impact.discover_v032",
        "patrimony.exact_duplicates.assess_v032",
    }
    assert expected <= set(engine.registry._items)
    assert all(callable(engine.registry._items[name][1]) for name in expected)


def test_representation_projections_reconstruct_exact_source_snapshot_and_keep_unknown_fields(runtime):
    engine, ctx = runtime
    source = engine.store.get_node("source:v032-test")
    record = {"id": "fixture:unknown", "record_type": "unclassified_fixture", "label": "Fixture",
              "provenance_ids": [source["id"]], "opaque_extension": {"state": "unknown-but-retained"}}
    engine.store.put_node(record, "fixture_record")
    graph = engine.registry.invoke("representation.convert_v032", ctx,
                                   {"record_ids": [record["id"]], "representation_type": "structured_graph"})
    table = engine.registry.invoke("representation.convert_v032", ctx,
                                   {"record_ids": [record["id"]], "representation_type": "tabular"})
    assert table["rendered"]["unknown_fields_retained"] is True
    assert '"opaque_extension"' in table["rendered"]["csv"]
    reconstructed = engine.registry.invoke("representation.reconstruct_v032", ctx,
                                           {"representation_id": graph["id"]})
    assert reconstructed["status"] == "TESTED_PASS"
    assert reconstructed["exact"] is True
    compared = engine.registry.invoke("representation.compare_v032", ctx,
                                      {"left_representation_id": graph["id"], "right_representation_id": table["id"]})
    assert compared["structural_identity"] is True
    assert compared["semantic_equivalence"] == "UNKNOWN"


def test_open_domain_schema_can_be_extended_without_overwriting_its_parent(runtime):
    engine, ctx = runtime
    original = engine.registry.invoke("domain.schema.register_v032", ctx, {
        "domain": "capoeira movement study", "version": "1",
        "properties": [{"name": "sequence_duration", "value_type": "quantity", "unit": "second"}],
        "relations": [{"name": "precedes", "target_type": "movement_sequence"}],
        "provenance_ids": ["source:v032-test"]})
    extended = engine.registry.invoke("domain.schema.extend_v032", ctx, {
        "schema_id": original["id"], "version": "2", "reason": "add spatial frame",
        "properties": [{"name": "spatial_frame", "value_type": "reference"}], "relations": []})["schema"]
    comparison = engine.registry.invoke("domain.schema.compare_v032", ctx,
        {"left_schema_id": original["id"], "right_schema_id": extended["id"]})
    assert engine.store.get_node(original["id"]) == original
    assert extended["parent_schema_id"] == original["id"]
    assert comparison["properties"]["right_only"] == ["spatial_frame"]
    assert comparison["automatic_schema_merge"] is False


def test_relation_composition_requires_explicit_connected_path_and_rule(runtime):
    engine, ctx = runtime
    for record_id in ("a", "b", "c"):
        engine.store.put_node({"id": record_id, "label": record_id}, "fixture_entity")
    first = RelationRecord(id="rel:ab", subject_id="a", object_id="b", predicate="PART_OF",
                           provenance_ids=["source:v032-test"])
    second = RelationRecord(id="rel:bc", subject_id="b", object_id="c", predicate="PART_OF",
                            provenance_ids=["source:v032-test"])
    engine.store.put_edge(first); engine.store.put_edge(second)
    result = engine.registry.invoke("relations.compose_candidate_v032", ctx, {
        "relation_ids": ["rel:ab", "rel:bc"], "predicate_sequence": ["PART_OF", "PART_OF"],
        "composition_rule_id": "fixture:part-of-transitivity", "output_predicate": "PART_OF",
        "conditions": ["The domain rule declares PART_OF transitive for this fixture."]})
    assert result["status"] == "candidate"
    assert result["relation"]["subject_id"] == "a"
    assert result["relation"]["object_id"] == "c"
    assert result["relation"]["context"]["composition_is_not_universal_transitivity"] is True
    with pytest.raises(ValueError, match="named composition_rule_id"):
        engine.registry.invoke("relations.compose_candidate_v032", ctx, {
            "relation_ids": ["rel:ab", "rel:bc"], "predicate_sequence": ["PART_OF", "PART_OF"],
            "output_predicate": "PART_OF", "conditions": ["fixture"]})


def test_spatial_comparison_requires_same_explicit_frame_and_preserves_unknowns(runtime):
    engine, ctx = runtime
    engine.store.put_node({"id": "region:a", "label": "A"}, "geographic_region")
    engine.store.put_node({"id": "region:b", "label": "B"}, "geographic_region")
    overlap = engine.registry.invoke("spatial.bounds.compare_v032", ctx, {
        "left_id": "region:a", "right_id": "region:b", "left_frame": "fixture-grid:v1", "right_frame": "fixture-grid:v1",
        "axes": ["x", "y"], "left_bounds": {"x": [0, 2], "y": [0, 2]},
        "right_bounds": {"x": [1, 3], "y": [1, 3]}})
    unknown = engine.registry.invoke("spatial.bounds.compare_v032", ctx, {
        "left_id": "region:a", "right_id": "region:b", "left_frame": "unknown", "right_frame": "different",
        "axes": ["x"], "left_bounds": {"x": [0, 1]}, "right_bounds": {"x": [1, 2]}})
    assert overlap["spatial_relation"] == "intersects"
    assert overlap["geographic_meaning"] == "UNKNOWN"
    assert unknown["spatial_relation"] == "UNKNOWN"


def test_multimodal_chain_keeps_missing_visual_science_links_unknown(runtime):
    engine, ctx = runtime
    for record_id, kind in (("obj", "entity"), ("concept", "concept"), ("phen", "phenomenon"),
                            ("place", "geographic_region"), ("model", "explanatory_model")):
        engine.store.put_node({"id": record_id, "record_type": kind, "label": record_id,
                               "epistemic_status": "candidate"}, kind)
    chain = engine.registry.invoke("multimodal.science_chain_v032", ctx, {
        "scenario_id": "synthetic-test", "visual_record_id": "visual-not-present",
        "object_id": "obj", "concept_id": "concept", "phenomenon_id": "phen",
        "spatial_context_id": "place", "scientific_model_id": "model"})
    assert chain["stages"]["visual_record_id"]["status"] == "UNKNOWN"
    assert chain["unknown_stages"] == ["visual_record_id"]
    assert chain["scientific_validity"] == "UNKNOWN"
    assert chain["object_identity_established"] is False
    assert chain["chain_status"] == "partial_with_unknowns"


def test_permitted_cached_source_is_reused_without_fetching(runtime):
    engine, ctx = runtime
    result = engine.registry.invoke("sources.cache.reuse_v032", ctx,
                                    {"source_id": "source:v032-test", "ttl_days": 2})
    assert result["network_request_performed"] is False
    assert result["source_body_loaded"] is False
    assert result["status"] == "FRESH"
    source = engine.store.get_node("source:v032-test")
    source["access_conditions"] = {"retention_allowed": False}
    engine.store.put_node(source, "source")
    denied = engine.registry.invoke("sources.cache.reuse_v032", ctx,
                                    {"source_id": "source:v032-test", "ttl_days": 2})
    assert denied["status"] == "BLOCKED"


def test_scientific_model_readiness_checks_symbols_units_and_conditions_without_running(runtime):
    engine, ctx = runtime
    model = {"id": "model:v032", "record_type": "scientific_model_candidate", "source_id": "source:v032-test",
             "equation_ids": ["equation:v032"], "variable_ids": ["variable:v032"],
             "parameter_ids": [], "condition_ids": [], "model_assumptions": ["fixture condition"],
             "validation_status": "NOT_VALIDATED", "provenance_ids": ["source:v032-test"]}
    equation = {"id": "equation:v032", "expression": "x", "variables": ["x"],
                "syntax_tree": {"parse_status": "parsed_not_scientifically_validated"}}
    variable = {"id": "variable:v032", "symbol": "x", "unit": "meter"}
    engine.store.put_node(model, "explanatory_model")
    engine.store.put_node(equation, "mathematical_expression")
    engine.store.put_node(variable, "scientific_variable")
    result = engine.registry.invoke("scientific.model.readiness_v032", ctx, {"model_id": model["id"]})
    assert result["status"] == "READY_FOR_BOUNDED_CALCULATION"
    assert result["calculation_performed"] is False
    assert result["scientific_validation"] == "NOT_VALIDATED"


def test_model_result_comparison_keeps_calculation_and_observation_distinct(runtime):
    engine, ctx = runtime
    calculation = {"id": "calc:v032", "value": 100.0, "unit": "centimeter",
                   "context": {"is_observation": False}, "provenance_ids": ["source:v032-test"]}
    observation = {"id": "obs:v032", "source_id": "source:v032-test", "observation_type": "measured length",
                   "attributes": {"value": 1.1, "unit": "meter"}, "epistemic_status": "candidate",
                   "context": {"fixture_for_test": True, "synthetic": False}, "provenance_ids": ["source:v032-test"]}
    engine.store.put_node(calculation, "scientific_calculation")
    engine.store.put_node(observation, "observation")
    result = engine.registry.invoke("scientific.result.compare_observation_v032", ctx,
        {"calculation_id": calculation["id"], "observation_id": observation["id"]})
    assert result["status"] == "CANDIDATE_MEASUREMENT_COMPARISON"
    assert result["source_observation"] is False
    assert result["normalized_comparison"]["calculation_value_in_observation_unit"] == pytest.approx(1.0)
    assert result["normalized_comparison"]["residual"] == pytest.approx(-0.1)
    assert result["temporal_alignment"] == "UNKNOWN"
    assert result["model_validation_established"] is False


def test_revision_impact_is_bounded_and_does_not_propagate_revision(runtime):
    engine, ctx = runtime
    engine.store.put_node({"id": "claim:v032", "record_type": "fixture_claim"}, "assertion")
    engine.store.put_node({"id": "summary:v032", "record_type": "knowledge_summary"}, "knowledge_summary")
    edge = RelationRecord(id="depends:v032", subject_id="summary:v032", object_id="claim:v032",
                         predicate="SUMMARIZES", epistemic_status="candidate")
    engine.store.put_edge(edge)
    result = engine.registry.invoke("revision.impact.discover_v032", ctx,
                                     {"record_id": "claim:v032", "max_depth": 2})
    assert "summary:v032" in result["potentially_affected_ids"]
    assert result["records_modified"] is False
    assert result["revisions_propagated"] is False


def test_exact_duplicate_audit_never_merges_or_deletes_records(runtime):
    engine, ctx = runtime
    engine.store.put_node({"id": "same:a", "record_type": "fixture", "label": "same", "provenance_ids": []}, "fixture")
    engine.store.put_node({"id": "same:b", "record_type": "fixture", "label": "same", "provenance_ids": []}, "fixture")
    result = engine.registry.invoke("patrimony.exact_duplicates.assess_v032", ctx,
                                    {"record_ids": ["same:a", "same:b"]})
    assert result["status"] == "CANDIDATE_EXACT_DUPLICATES_FOUND"
    assert result["duplicate_groups"][0]["record_ids"] == ["same:a", "same:b"]
    assert result["records_deleted_or_merged"] is False
