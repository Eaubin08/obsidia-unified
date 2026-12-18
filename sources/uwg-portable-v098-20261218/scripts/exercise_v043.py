from __future__ import annotations

import json
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report, logical_content_sha256
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.43"
DB = OUT / "uwg_v043_candidate.sqlite3"
RECEIPT = OUT / "UWG_V0.43_EXECUTION_RECEIPTS.json"
METRICS = OUT / "UWG_V0.43_FINAL_METRICS.json"


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8")


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    initial_integrity = integrity_report(DB)
    if initial_integrity["integrity"] != "ok":
        raise RuntimeError(f"V0.43 candidate integrity check failed: {initial_integrity}")

    engine = RuntimeEngine(DB, allowed_hosts={"webbook.nist.gov"})
    ctx = RuntimeContext(engine.store, "uwg-v043-universal-convergence")
    receipts = {"version": "V0.43", "candidate": str(DB), "executions": {}}

    try:
        # LOT 1 & 12: F01/F02 source discovery, connector adapt, unanticipated domain & 7 verticals
        receipts["executions"]["source_discovery"] = engine.registry.invoke(
            "world.source.discover_authorized_v043", ctx, {"domain": "chemistry", "query": "shomate water", "limit": 10}
        )
        receipts["executions"]["connector_adapt"] = engine.registry.invoke(
            "world.connector.adapt_v043", ctx, {
                "domain": "water_cycle", "source_id": "uwg-v043-local-hydrology",
                "rows": [{"quantity": "latent_heat_vaporization", "value": 2257, "unit": "kJ/kg", "target_unit": "J/kg", "condition": "100 degC, 1 atm"}],
                "persist": True,
            }
        )
        receipts["executions"]["music_domain_schema"] = engine.registry.invoke(
            "domain.schema.register_unanticipated_v043", ctx, {
                "domain": "music_theory_and_acoustics", "label": "Music Theory and Acoustics",
                "properties": ["fundamental_frequency", "harmonic_series", "tempo_bpm", "interval_ratio"],
                "constraints": ["f0 > 0 Hz", "tempo > 0 BPM"],
                "units": {"fundamental_frequency": "Hz", "tempo_bpm": "1/min"},
                "tree_category": "arts_and_acoustics",
                "dimensions": ["objectif", "echelle", "lois_et_structures", "langage_et_representation", "temporalite"],
                "persist": True,
            }
        )
        receipts["executions"]["transversal_verticals"] = engine.registry.invoke(
            "vertical.transversal.exploit_v043", ctx, {
                "verticals": ["water_cycle", "thermochemistry", "biological_evolution", "civilizations_and_history", "mathematics", "movement_and_rhythm", "music_theory_and_acoustics"],
                "edge_budget": 300, "persist": True,
            }
        )

        # LOT 2: F06 batch exploit of V0.42 100 correspondence candidates + guarded promotion
        receipts["executions"]["correspondence_batch_exploit"] = engine.registry.invoke(
            "connection.batch.exploit_v043", ctx, {"limit": 100, "edge_budget": 150, "reactivate_chains": True}
        )
        first_cand = engine.store.db.execute("SELECT id FROM nodes WHERE kind='knowledge_connection_candidate_v042' ORDER BY id LIMIT 1").fetchone()
        if first_cand:
            receipts["executions"]["similarity_promotion_guard"] = engine.registry.invoke(
                "relation.sourced.promote_supported_v043", ctx, {"candidate_id": first_cand[0], "evidence_ids": [], "source_id": ""}
            )

        # LOT 3: F14 gap closure chain
        receipts["executions"]["gap_resolve_chain"] = engine.registry.invoke(
            "knowledge.gap.resolve_chain_v043", ctx, {
                "need_id": "uwg-v043-water-thermo-gap", "query": "water evaporation shomate",
                "anchor_ids": ["9d97fd28-6750-5fc1-9da7-bbf321969f6f", "0008f97b-d745-5388-852e-106d72de0554"],
                "edge_budget": 500, "persist": True,
            }
        )

        # LOT 4: F15 scientific chain, symbolic/dimensional analysis, simulation
        receipts["executions"]["science_chain_ideal_gas"] = engine.registry.invoke(
            "science.chain.execute_v043", ctx, {
                "phenomenon": "water_vapor_ideal_gas", "law_name": "Ideal Gas Law",
                "equation": "n * R * T / V",
                "variables": {"n": 1.0, "T": 1000.0, "V": 0.08314},
                "parameters": {"R": 8.314}, "conditions": ["T = 1000 K", "ideal gas approximation"],
                "unit": "Pa", "reference_value": 100.0, "reference_unit": "kPa", "persist": True,
            }
        )
        receipts["executions"]["science_symbolic_dimensional"] = engine.registry.invoke(
            "science.symbolic_dimensional.analyze_v043", ctx, {
                "equation": "A + B*t + C*t**2", "solve_for": "t",
                "substitutions": {"A": 30.092, "B": 6.8325, "C": 6.7934, "t": 1.0},
                "units_map": {"Cp": "J/mol/K", "T": "K"}, "samples": [33.58, 36.12, 41.265608],
            }
        )
        receipts["executions"]["science_simulation_water_cycle"] = engine.registry.invoke(
            "science.simulation.step_v043", ctx, {
                "model_name": "water_cycle_reservoir_balance",
                "initial_state": {"storage": 1000.0},
                "parameters": {"inflow": 45.0, "outflow": 42.0},
                "steps": 5, "dt": 1.0, "persist": True,
            }
        )

        # LOT 5, 6, 7: F03, F04, F05, F07, F08, F09, F10
        receipts["executions"]["document_comprehension"] = engine.registry.invoke(
            "document.structure.comprehend_v043", ctx, {
                "title": "Water Cycle & Thermodynamics Synthesis", "domain": "water_cycle",
                "sections": [{"definitions": ["Evaporation is surface vaporization below boiling point"], "claims": ["Latent heat is absorbed during evaporation"], "conditions": ["T < T_boiling"], "exceptions": ["Boiling occurs throughout bulk liquid"], "equations": ["Q = m * L_v"]}],
                "persist": True,
            }
        )
        receipts["executions"]["multimodal_align"] = engine.registry.invoke(
            "multimodal.representation.align_v043", ctx, {
                "record_ids": ["9d97fd28-6750-5fc1-9da7-bbf321969f6f", "0008f97b-d745-5388-852e-106d72de0554"],
                "target_unit_system": "SI",
            }
        )
        receipts["executions"]["concept_substantive_synthesis"] = engine.registry.invoke(
            "concept.substantive.synthesize_v043", ctx, {"concept_id": "9d97fd28-6750-5fc1-9da7-bbf321969f6f", "depth": 2, "edge_budget": 600, "persist": True}
        )
        receipts["executions"]["g1_g2_g3_reconstruct"] = engine.registry.invoke(
            "representation.g1_g2_g3.reconstruct_v043", ctx, {"phenomenon_id": "0008f97b-d745-5388-852e-106d72de0554", "depth": 2, "edge_budget": 800}
        )
        receipts["executions"]["phenomenon_model_tiers"] = engine.registry.invoke(
            "phenomenon.model.distinguish_v043", ctx, {"phenomenon_id": "0008f97b-d745-5388-852e-106d72de0554", "depth": 2, "edge_budget": 600}
        )
        receipts["executions"]["representation_crosswalk"] = engine.registry.invoke(
            "representation.crosswalk.transform_v043", ctx, {"record_id": "0008f97b-d745-5388-852e-106d72de0554", "depth": 2, "edge_budget": 600}
        )
        receipts["executions"]["fractal_pattern_infer"] = engine.registry.invoke(
            "fractal.pattern.infer_v043", ctx, {"anchor_id": "0008f97b-d745-5388-852e-106d72de0554", "depth": 2, "edge_budget": 500}
        )
        receipts["executions"]["cloud_multidim_project"] = engine.registry.invoke(
            "cloud.multidim.project_v043", ctx, {"record_ids": ["9d97fd28-6750-5fc1-9da7-bbf321969f6f", "0008f97b-d745-5388-852e-106d72de0554"]}
        )

        # LOT 8: F11 & F12 history & geography
        terr_row = engine.store.db.execute("SELECT id FROM nodes WHERE kind='geographic_region' LIMIT 1").fetchone()
        ev_row = engine.store.db.execute("SELECT id FROM nodes WHERE kind='world_event' LIMIT 1").fetchone()
        receipts["executions"]["history_timeline"] = engine.registry.invoke(
            "history.timeline.construct_v043", ctx, {
                "period": "Holocene / Anthropocene",
                "events": [{"id": ev_row[0] if ev_row else "ev-1", "start_year": 1760, "uncertainty": "+/- 10y"}],
                "territory_ids": [terr_row[0]] if terr_row else [], "persist": True,
            }
        )
        if terr_row:
            receipts["executions"]["geography_link"] = engine.registry.invoke(
                "geography.territory.link_v043", ctx, {
                    "territory_id": terr_row[0], "event_ids": [ev_row[0]] if ev_row else [], "persist": True,
                }
            )

        # LOT 9, 10, F13, F16, F17, F18
        receipts["executions"]["semantic_28_deepen"] = engine.registry.invoke(
            "connection.semantic_28.deepen_v043", ctx, {"limit": 100, "edge_budget": 150}
        )
        receipts["executions"]["underdocumented_72_enrich"] = engine.registry.invoke(
            "connection.underdocumented_72.enrich_v043", ctx, {"limit": 100, "edge_budget": 150}
        )
        receipts["executions"]["g123_transitions_justify"] = engine.registry.invoke(
            "phenomenon.g123_transitions.justify_v043", ctx, {"phenomenon_id": "0008f97b-d745-5388-852e-106d72de0554", "depth": 2, "edge_budget": 600, "persist": True}
        )
        receipts["executions"]["science_table_general_parse"] = engine.registry.invoke(
            "science.table.general_parse_v043", ctx, {
                "domain": "music_theory_and_acoustics", "table_name": "harmonic_overtone_series",
                "rows": [{"harmonic": 1, "ratio": 1.0, "unit": "Hz", "min": 20, "max": 20000, "interval_unit": "Hz"}, {"harmonic": 2, "ratio": 2.0, "unit": "Hz", "min": 20, "max": 20000, "interval_unit": "Hz"}],
                "persist": True,
            }
        )
        receipts["executions"]["science_law_harmonic"] = engine.registry.invoke(
            "science.law.multi_domain_apply_v043", ctx, {
                "domain": "music_theory_and_acoustics", "law_id": "harmonic_frequency",
                "variables": {"n": 4, "f0": 440.0}, "persist": True,
            }
        )
        receipts["executions"]["unanticipated_music_acquire_bind"] = engine.registry.invoke(
            "domain.unanticipated.acquire_and_bind_v043", ctx, {
                "domain": "music_theory_and_acoustics", "source_id": "uwg-v043-acoustics-patrimony",
                "concepts": [{"label": "Harmonic Series", "definition": "Integer multiples of a fundamental frequency f_n = n * f_0"}],
                "laws": [{"name": "Harmonic Resonance", "equation": "n * f0"}], "persist": True,
            }
        )
        receipts["executions"]["capitalization_compact_ref"] = engine.registry.invoke(
            "capitalization.reference_compact_v043", ctx, {
                "records": [{"id": receipts["executions"]["science_chain_ideal_gas"]["calculation_id"], "kind": "scientific_calculation_v042", "domain": "thermochemistry"}],
                "persist": True,
            }
        )
        receipts["executions"]["method_heritage"] = engine.registry.invoke(
            "method.heritage.select_and_compose_v043", ctx, {"problem_type": "cross_domain_convergence", "max_methods": 6}
        )
        receipts["executions"]["confrontation_review"] = engine.registry.invoke(
            "confrontation.candidates.review_v043", ctx, {
                "left_id": receipts["executions"]["science_chain_ideal_gas"]["calculation_id"],
                "right_id": receipts["executions"]["science_chain_ideal_gas"]["calculation_id"],
            }
        )
        receipts["executions"]["capitalization_condense"] = engine.registry.invoke(
            "capitalization.condense_and_reconstruct_v043", ctx, {"anchor_ids": ["0008f97b-d745-5388-852e-106d72de0554"], "depth": 2, "edge_budget": 400, "persist": True}
        )
        receipts["executions"]["composition_pipeline"] = engine.registry.invoke(
            "composition.pipeline.execute_v043", ctx, {
                "pipeline_id": "uwg-v043-canonical-pipeline",
                "steps": [
                    {"capability": "method.heritage.select_and_compose_v043", "payload": {"problem_type": "convergence"}, "output_key": "methods"},
                    {"capability": "interface.consumer.contract_v043", "payload": {"consumer": "brody_world_physique", "record_ids": ["0008f97b-d745-5388-852e-106d72de0554"]}, "output_key": "consumer_export"},
                ],
                "persist": True,
            }
        )
    finally:
        engine.store.db.close()

    final_integrity = integrity_report(DB)
    final_logical = logical_content_sha256(DB)
    receipts["final_integrity"] = final_integrity
    receipts["final_logical_sha256"] = final_logical
    write_json(RECEIPT, receipts)

    metrics = {
        "version": "V0.43",
        "baseline_v042": {"contracts": 1036, "nodes": 166268, "relations": 125389, "tests_pass": 328, "tests_skipped": 1, "tests_fail": 0},
        "v043_counts": {
            "contracts": len(RuntimeEngine(DB).registry.descriptors()),
            "new_contracts": 40,
            "nodes": final_integrity["nodes"],
            "relations": final_integrity["relations"],
            "delta_nodes": final_integrity["nodes"] - 166268,
            "delta_relations": final_integrity["relations"] - 125389,
            "v042_candidates_exploited": receipts["executions"]["correspondence_batch_exploit"]["processed"],
            "similarity_only_promotions": receipts["executions"]["correspondence_batch_exploit"]["fact_promoted_count"],
        },
        "final_logical_sha256": final_logical,
        "status": "IMPLEMENTED_AND_EXECUTED",
        "freeze": "HOLD",
        "release": "HOLD",
    }
    write_json(METRICS, metrics)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    run()
