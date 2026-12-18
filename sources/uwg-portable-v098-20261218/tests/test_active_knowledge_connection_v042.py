from __future__ import annotations

from worldgraph.acquisition import AcquiredContent
from worldgraph.runtime import RuntimeContext, RuntimeEngine
from worldgraph.active_knowledge_connection_v042 import SPECS


def _edge(store, subject, predicate, obj, provenance=()):
    store.put_edge({"id": f"{subject}:{predicate}:{obj}", "subject_id": subject,
                    "predicate": predicate, "object_id": obj,
                    "epistemic_status": "reported", "provenance_ids": list(provenance),
                    "evidence_ids": list(provenance), "semantic": {"domain": "test"}})


def test_v042_registers_functional_operators_in_shared_runtime():
    engine = RuntimeEngine(":memory:")
    try:
        names = {x["name"] for x in engine.registry.descriptors()}
        assert len(SPECS) == 16
        assert len(names) >= 1076
        assert {name for _, name, _ in SPECS} <= names
    finally:
        engine.close()


def test_correspondence_qualification_retains_candidates_without_promoting_them():
    engine = RuntimeEngine(":memory:")
    ctx = RuntimeContext(engine.store, "v042-correspondence")
    try:
        engine.store.put_node({"id": "left", "label": "water cycle", "domain": "hydrology"}, "concept")
        engine.store.put_node({"id": "right", "label": "water cycle", "domain": "biology"}, "phenomenon")
        result = engine.registry.invoke("connection.candidate.qualify_v042", ctx,
                                        {"candidate": {"left_id": "left", "right_id": "right"}})
        assert "lexical_correspondence_candidate" in result["correspondence_classes"]
        assert result["semantic_equivalence_established"] is False
        assert result["relation_asserted"] is False
        assert "domain" in result["incompatibilities"]
    finally:
        engine.close()


def test_source_relation_preserves_status_modality_conditions_and_provenance():
    engine = RuntimeEngine(":memory:")
    ctx = RuntimeContext(engine.store, "v042-source-relation")
    try:
        engine.store.put_node({"id": "s", "label": "Source", "source_role": "primary"}, "source")
        engine.store.put_node({"id": "a", "label": "A"}, "concept")
        engine.store.put_node({"id": "b", "label": "B"}, "concept")
        result = engine.registry.invoke("relation.source.record_v042", ctx, {
            "subject_id": "a", "predicate": "DEFINED_BY", "object_id": "b",
            "source_id": "s", "source_locator": "section 2, table 1",
            "source_claim": "The source explicitly reports this relation.",
            "conditions": ["within stated scope"], "modality": "reported",
            "polarity": "positive"})
        edge = engine.store.get_relation(result["relation_id"])
        assert result["persisted"] is True
        assert edge["epistemic_status"] == "source_attributed"
        assert edge["provenance_ids"] == ["s"]
        assert edge["conditions"] == ["within stated scope"]
        assert edge["modality"] == "reported"
        assert edge["scientific_demonstration_claimed"] is False
    finally:
        engine.close()


def test_source_extraction_calculation_and_interval_validation(monkeypatch):
    import worldgraph.active_knowledge_connection_v042 as v042

    text = """## Gas Phase Heat Capacity (Shomate Equation)
Temperature (K) 500. to 1700. 1700. to 6000.
A 30.09200 41.96426
B 6.832514 8.622053
C 6.793435 -1.499780
D -2.534480 0.098119
E 0.082139 -11.15764
F -250.8810 -272.1797
G 223.3967 219.7809
H -241.8264 -241.8264
"""
    monkeypatch.setattr(v042, "acquire", lambda *a, **k: AcquiredContent(
        "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1", text,
        "text/html", "a" * 64, 200, {"title": "Water"},
        "source-water-v042", {"mode": "read_only"}, [], "observed_read"))
    engine = RuntimeEngine(":memory:")
    engine.source_registry.register("webbook.nist.gov", license="NIST SRD 69; selected fields",
                                    terms_url="https://webbook.nist.gov/chemistry/guide/",
                                    attribution="NIST Chemistry WebBook, SRD 69; Chase (1998)",
                                    provider="NIST Chemistry WebBook", source_role="primary")
    ctx = RuntimeContext(engine.store, "v042-shomate")
    try:
        result = engine.registry.invoke("science.shomate.source.extract_v042", ctx, {
            "species": "water", "cas": "7732-18-5",
            "source_url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1"})
        assert result["status"] == "BUSINESS_RESULT_COMPLETE"
        assert result["coefficient_count"] == 16
        assert result["raw_source_persisted"] is False
        low, high = result["model_ids"]
        assert engine.registry.invoke("science.shomate.dataset.validate_v042", ctx, {"model_id": low})["valid"]
        calculation = engine.registry.invoke("science.shomate.evaluate_v042", ctx, {
            "model_id": low, "temperature_k": 1000, "persist": True})
        assert calculation["business_status"] == "BUSINESS_RESULT_COMPLETE"
        assert 40 < calculation["values"]["Cp"]["value"] < 42
        assert calculation["scientific_validation_established"] is False
        continuity = engine.registry.invoke("science.shomate.interval.compare_v042", ctx,
                                            {"species": "water", "boundary_temperature_k": 1700})
        assert continuity["continuity_status"] == "COMPUTED_BOUNDARY_DIFFERENCE"
        assert continuity["empirical_validation_claimed"] is False
        out_of_range = engine.registry.invoke("science.shomate.evaluate_v042", ctx,
                                              {"model_id": low, "temperature_k": 2000})
        assert out_of_range["business_status"] == "PREREQUISITES_MISSING"
        cached = engine.registry.invoke("science.shomate.source.extract_v042", ctx, {
            "species": "water", "cas": "7732-18-5",
            "source_url": "https://webbook.nist.gov/cgi/cbook.cgi?ID=C7732185&Mask=1"})
        assert cached["status"] == "CACHE_REUSED"
        assert cached["acquisition_mode"] == "reused_local_selected_fields_cache"
        assert high
    finally:
        engine.close()


def test_path_composition_remains_candidate_and_records_evidence():
    engine = RuntimeEngine(":memory:")
    ctx = RuntimeContext(engine.store, "v042-path-compose")
    try:
        for rid in ("a", "b", "c"):
            engine.store.put_node({"id": rid, "label": rid, "domain": "shared"}, "concept")
        _edge(engine.store, "a", "RELATED_TO", "b")
        _edge(engine.store, "b", "PART_OF", "c")
        result = engine.registry.invoke("relation.candidates.from_paths.v042", ctx,
                                        {"anchor_ids": ["a", "c"], "depth": 2,
                                         "edge_budget": 30, "limit": 10, "persist": True})
        assert result["candidates"]
        assert result["persisted_count"] > 0
        assert result["established_relations"] == 0
        assert all(item["epistemic_status"] == "candidate" for item in result["candidates"])
    finally:
        engine.close()


