from __future__ import annotations

from worldgraph.contracts import RelationRecord, stable_identifier
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup_engine(tmp_path):
    engine = RuntimeEngine(tmp_path / "uwg_v043_test.sqlite3", allowed_hosts={"webbook.nist.gov"})
    ctx = RuntimeContext(engine.store, "v043-test")
    return engine, ctx


def test_v043_registry_count_and_families(tmp_path):
    engine, _ = _setup_engine(tmp_path)
    descriptors = engine.registry.descriptors()
    v043 = [d for d in descriptors if d.get("version") == "0.43"]
    assert len(descriptors) >= 1076
    assert len(v043) == 40


def test_v043_f01_f05_f06_f16_f17_f18_core_operations(tmp_path):
    engine, ctx = _setup_engine(tmp_path)

    # F01: source discovery & connector adapt
    engine.store.put_node({
        "id": "src-water-1", "uri": "https://webbook.nist.gov/water", "allowed": True,
        "domain": "water_cycle", "provider": "NIST", "status": "retrieved",
    }, "source")
    disc = engine.registry.invoke("world.source.discover_authorized_v043", ctx, {"domain": "water_cycle", "query": "water"})
    assert disc["matched_count"] >= 1

    adapted = engine.registry.invoke("world.connector.adapt_v043", ctx, {
        "domain": "water_cycle", "source_id": "src-water-1",
        "rows": [{"quantity": "latent_heat", "value": 2260, "unit": "kJ/kg", "target_unit": "J/kg"}],
        "persist": True,
    })
    assert adapted["adapted_count"] == 1
    assert adapted["raw_body_retained"] is False
    assert abs(adapted["unit_normalizations"][0]["value"] - 2260000.0) < 1e-6

    # F02: unanticipated domain schema
    schema = engine.registry.invoke("domain.schema.register_unanticipated_v043", ctx, {
        "domain": "music_theory_and_acoustics", "label": "Music Theory and Acoustics",
        "properties": ["fundamental_frequency", "harmonic_ratio", "tempo_bpm"],
        "constraints": ["f_0 > 0"], "units": {"fundamental_frequency": "Hz"},
        "dimensions": ["objectif", "echelle", "lois_et_structures", "temporalite"],
    })
    assert schema["registered"] is True
    assert len(schema["dimensions_bound"]) == 4

    # F03: document comprehension without full text retention
    doc = engine.registry.invoke("document.structure.comprehend_v043", ctx, {
        "title": "Thermodynamics Chapter 4", "domain": "thermochemistry", "source_id": "src-water-1",
        "sections": [{"definitions": ["Cp is heat capacity at constant pressure"], "claims": ["Cp varies with T"], "conditions": ["500 K <= T <= 1700 K"], "exceptions": ["Phase transitions excluded"], "equations": ["Cp = A + B*t"]}],
    })
    assert doc["raw_text_retained"] is False
    assert len(doc["conditions"]) == 1

    # F04: multimodal alignment
    engine.store.put_node({"id": "mm-img-1", "concept_id": "c-evap", "unit": "kJ/kg"}, "image_record")
    engine.store.put_node({"id": "mm-traj-1", "concept_id": "c-evap", "unit": "J/g"}, "method_trajectory")
    aligned = engine.registry.invoke("multimodal.representation.align_v043", ctx, {"record_ids": ["mm-img-1", "mm-traj-1"], "target_unit_system": "SI"})
    assert "c-evap" in aligned["shared_identities"]

    # F05: substantive concept synthesis
    engine.store.put_node({"id": "c-evap", "definition": "Liquid-to-vapor phase transition", "properties": ["endothermic"], "conditions": ["T < T_critical"], "exceptions": ["Supercritical fluid"]}, "concept")
    syn = engine.registry.invoke("concept.substantive.synthesize_v043", ctx, {"concept_id": "c-evap", "persist": True})
    assert syn["definition"] == "Liquid-to-vapor phase transition"
    assert "Supercritical fluid" in syn["exceptions"]

    # F06: correspondence comparison & no similarity-only promotion
    engine.store.put_node({"id": "cand-1", "left_id": "c-evap", "right_id": "mm-img-1", "score": 0.72}, "knowledge_connection_candidate_v042")
    comp = engine.registry.invoke("connection.candidate.compare_structures_v043", ctx, {"candidate_id": "cand-1"})
    assert comp["fact_promoted"] is False

    rejected = engine.registry.invoke("relation.sourced.promote_supported_v043", ctx, {"candidate_id": "cand-1", "evidence_ids": [], "source_id": "src-water-1"})
    assert rejected["promoted"] is False
    assert "similarity_cannot_promote" in rejected["rejection_reason"]

    promoted = engine.registry.invoke("relation.sourced.promote_supported_v043", ctx, {"candidate_id": "cand-1", "evidence_ids": ["ev-1"], "source_id": "src-water-1", "persist": True})
    assert promoted["promoted"] is True
    assert promoted["epistemic_status"] == "source_attributed"


def test_v043_f07_to_f18_science_history_gap_pipeline(tmp_path):
    engine, ctx = _setup_engine(tmp_path)

    # F07 & F05 G1/G2/G3
    engine.store.put_node({"id": "ph-1", "label": "Water Evaporation"}, "phenomenon")
    engine.store.put_node({"id": "mod-1", "label": "Clausius-Clapeyron"}, "scientific_model")
    engine.store.put_node({"id": "var-1", "label": "Temperature"}, "scientific_variable")
    engine.store.put_edge(RelationRecord(id=stable_identifier("e", "ph-1", "mod-1"), subject_id="ph-1", object_id="mod-1", participants=["ph-1", "mod-1"], predicate="MODELED_BY", epistemic_status="source_attributed"))
    engine.store.put_edge(RelationRecord(id=stable_identifier("e", "ph-1", "var-1"), subject_id="ph-1", object_id="var-1", participants=["ph-1", "var-1"], predicate="HAS_VARIABLE", epistemic_status="source_attributed"))
    tiers = engine.registry.invoke("phenomenon.model.distinguish_v043", ctx, {"phenomenon_id": "ph-1"})
    assert len(tiers["calculable"]) >= 1
    g123 = engine.registry.invoke("representation.g1_g2_g3.reconstruct_v043", ctx, {"phenomenon_id": "ph-1"})
    assert g123["model_tiers"]["calculable"] is True

    # F08, F09, F10
    cw = engine.registry.invoke("representation.crosswalk.transform_v043", ctx, {"record_id": "ph-1", "target_representations": ["graph", "scientific_model", "fractal"]})
    assert cw["invented_coordinates"] is False
    assert "scientific_model" in cw["available_representations"]

    frac = engine.registry.invoke("fractal.pattern.infer_v043", ctx, {"anchor_id": "ph-1"})
    assert frac["binary_forced"] is False

    cloud = engine.registry.invoke("cloud.multidim.project_v043", ctx, {"record_ids": ["ph-1", "mod-1"], "dimensions": ["objectif", "echelle"]})
    assert cloud["invented_coordinates"] is False

    # F11 & F12: history timeline & geography
    engine.store.put_node({"id": "terr-1", "label": "Mesopotamia", "coordinates": {"lat": 33.0, "lon": 44.0}}, "geographic_region")
    engine.store.put_node({"id": "ev-hist-1", "label": "Irrigation expansion"}, "world_event")
    tl = engine.registry.invoke("history.timeline.construct_v043", ctx, {
        "period": "Bronze Age", "events": [{"id": "ev-hist-1", "start_year": -3000, "uncertainty": "+/- 100y"}],
        "territory_ids": ["terr-1"], "persist": True,
    })
    assert tl["causality_inferred_from_order"] is False
    geo = engine.registry.invoke("geography.territory.link_v043", ctx, {"territory_id": "terr-1", "event_ids": ["ev-hist-1"], "persist": True})
    assert geo["coordinates_present"] is True

    # F13 & F14: method heritage & gap closure chain
    m_sel = engine.registry.invoke("method.heritage.select_and_compose_v043", ctx, {"problem_type": "thermochemical_gap"})
    assert m_sel["binary_forced"] is False
    assert len(m_sel["selected_methods"]) >= 1

    gap = engine.registry.invoke("knowledge.gap.resolve_chain_v043", ctx, {"need_id": "need-1", "query": "evaporation", "anchor_ids": ["ph-1"], "persist": True})
    assert gap["patrimony_hits"] >= 1
    assert gap["capitalized_id"] is not None

    # F15: scientific chain, symbolic/dimensional analysis, simulation
    sci = engine.registry.invoke("science.chain.execute_v043", ctx, {
        "phenomenon": "ideal_gas", "law_name": "Ideal Gas Law", "equation": "n * R * T / V",
        "variables": {"n": 1.0, "T": 300.0, "V": 0.025}, "parameters": {"R": 8.314},
        "unit": "Pa", "reference_value": 99.768, "reference_unit": "kPa", "persist": True,
    })
    assert abs(sci["result"] - 99768.0) < 1e-3
    assert abs(sci["residual"]) < 1e-3

    sym = engine.registry.invoke("science.symbolic_dimensional.analyze_v043", ctx, {
        "equation": "x**2 - 4", "solve_for": "x", "substitutions": {"x": 3},
        "units_map": {"Cp": "J/mol/K"}, "samples": [10.0, 20.0, 30.0],
    })
    assert set(sym["solved"]) == {"-2", "2"}
    assert sym["dimensional_consistent"] is True
    assert sym["statistics"]["mean"] == 20.0

    sim = engine.registry.invoke("science.simulation.step_v043", ctx, {
        "model_name": "water_reservoir", "initial_state": {"storage": 100.0},
        "parameters": {"inflow": 12.0, "outflow": 8.0}, "steps": 3, "dt": 1.0, "persist": True,
    })
    assert sim["final_state"]["storage"] == 112.0

    # F16, F17, F18
    conf = engine.registry.invoke("confrontation.candidates.review_v043", ctx, {"left_id": sci["calculation_id"], "right_id": sci["calculation_id"]})
    assert conf["residual"] == 0.0

    cond = engine.registry.invoke("capitalization.condense_and_reconstruct_v043", ctx, {"anchor_ids": ["ph-1"], "persist": True})
    assert cond["is_snapshot_restore"] is False
    assert cond["reconstructed_nodes"] >= 1

    pipe = engine.registry.invoke("composition.pipeline.execute_v043", ctx, {
        "pipeline_id": "pipe-v043-1",
        "steps": [
            {"capability": "method.heritage.select_and_compose_v043", "payload": {"problem_type": "test"}, "output_key": "methods"},
            {"capability": "interface.consumer.contract_v043", "payload": {"consumer": "brody", "record_ids": ["ph-1"]}, "output_key": "export"},
        ],
    })
    assert pipe["semantic_complete"] is True
    assert pipe["intermediate_results"]["export"]["kx108_unchanged"] is True


def test_v043_extended_14_operations(tmp_path):
    engine, ctx = _setup_engine(tmp_path)
    engine.store.put_node({"id": "c-music", "label": "Harmonic Series"}, "concept")
    engine.store.put_node({"id": "ph-sound", "label": "Acoustic Resonance"}, "phenomenon")
    engine.store.put_edge(RelationRecord(id=stable_identifier("e", "ph-sound", "c-music"), subject_id="ph-sound", object_id="c-music", participants=["ph-sound", "c-music"], predicate="HAS_CONCEPT", epistemic_status="source_attributed"))

    unant = engine.registry.invoke("domain.unanticipated.acquire_and_bind_v043", ctx, {
        "domain": "music_theory_and_acoustics", "source_id": "src-acoustics",
        "concepts": [{"label": "Octave", "definition": "2:1 frequency ratio"}],
        "laws": [{"name": "Harmonic Series", "equation": "n * f0"}], "persist": True,
    })
    assert unant["separate_engine_created"] is False
    assert len(unant["bound_concept_ids"]) == 1

    tbl = engine.registry.invoke("science.table.general_parse_v043", ctx, {
        "domain": "music_theory_and_acoustics", "table_name": "harmonic_ratios",
        "rows": [{"n": 2, "ratio": 2.0, "unit": "Hz", "min": 20, "max": 20000, "interval_unit": "Hz"}],
    })
    assert tbl["parsed_rows"] == 1
    assert tbl["raw_body_retained"] is False

    law_res = engine.registry.invoke("science.law.multi_domain_apply_v043", ctx, {
        "domain": "music_theory_and_acoustics", "law_id": "harmonic_frequency",
        "variables": {"n": 3, "f0": 440.0}, "persist": True,
    })
    assert law_res["result"] == 1320.0

    just = engine.registry.invoke("phenomenon.g123_transitions.justify_v043", ctx, {"phenomenon_id": "ph-sound"})
    assert just["g1_to_g2_justified"] is True

    compact = engine.registry.invoke("capitalization.reference_compact_v043", ctx, {
        "records": [{"id": "ph-sound", "kind": "phenomenon", "heavy_blob": "x" * 500}],
    })
    assert compact["compact_bytes"] < compact["original_bytes"]
    assert compact["reconstructible"] is True

    audit = engine.registry.invoke("method.anti_ouroboros.audit_v043", ctx, {"anchor_ids": ["ph-sound"]})
    assert audit["clean"] is True
