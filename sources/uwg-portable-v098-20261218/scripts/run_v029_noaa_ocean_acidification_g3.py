"""Build a source-attributed, explicitly typed NOAA ocean chemistry G3 candidate."""
from __future__ import annotations

import json
from pathlib import Path

from worldgraph import RuntimeEngine
from worldgraph.contracts import RelationRecord, stable_identifier
from worldgraph.runtime import RuntimeContext

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "artifacts/v0.29/uwg_v029_candidate.sqlite3"
SOURCE_ID = "97314054-6423-515f-9da0-aaa39dc819ae"
SOURCE_URL = "https://oceanacidification.noaa.gov/what-is-ocean-acidification/"


def run() -> dict:
    engine = RuntimeEngine(str(DB))
    try:
        source = engine.store.get_node(SOURCE_ID)
        if not source or engine.store.node_kind(SOURCE_ID) != "source":
            raise RuntimeError("The acquired NOAA source record is missing")
        rows = engine.store.db.execute("SELECT payload FROM nodes WHERE kind='semantic_proposition'").fetchall()
        props = [json.loads(row[0]) for row in rows if json.loads(row[0]).get("source_id") == SOURCE_ID]
        prop_by_id = {p["id"]: p for p in props}
        evidence = {
            "uptake": "9d78600a-e8d1-5975-bdd0-b8ae0a15abff",
            "pH_hydrogen": "ebab1986-7188-5df8-88bb-679749f1c5bc",
            "hydrogen_carbonate": "0b257f02-c38d-5e1f-8cb4-76077e7dcb84",
            "carbon_forms": "731a10f6-3874-52a4-8d48-79201a74485e",
        }
        if any(pid not in prop_by_id for pid in evidence.values()):
            raise RuntimeError("Expected source-local proposition anchors are missing")

        states_spec = [
            ("surface_water_dissolved_co2", "CO2 dissolved in surface seawater", [evidence["uptake"]],
             "NOAA states that atmospheric CO2 increases correspond to dissolved CO2 in surface ocean waters."),
            ("seawater_carbonic_acid", "Carbonic acid formed in seawater", [evidence["uptake"]],
             "NOAA describes dissolved CO2 reacting with seawater to form carbonic acid."),
            ("seawater_bicarbonate_hydrogen", "Bicarbonate and hydrogen ions present in seawater", [evidence["pH_hydrogen"]],
             "NOAA describes carbonic acid dissociating into bicarbonate and hydrogen ions."),
            ("seawater_less_carbonate", "Relatively lower carbonate-ion abundance in seawater", [evidence["hydrogen_carbonate"], evidence["carbon_forms"]],
             "NOAA states that hydrogen ions react with carbonate ions to form bicarbonate, making carbonate ions relatively less abundant."),
            ("seawater_lower_ph", "Lower seawater pH with increased acidity", [evidence["pH_hydrogen"]],
             "NOAA relates increasing hydrogen ions to greater acidity measured with pH; no numerical pH value is asserted here."),
        ]
        states = []
        for key, label, pids, scope in states_spec:
            sid = stable_identifier("uwg.v029.explicit-source-world-state", SOURCE_ID, key)
            state = {"id": sid, "record_type": "world_state_candidate", "semantic_type": "world_state",
                "label": label, "domain": "ecology_and_ocean_chemistry", "provenance_ids": [SOURCE_ID],
                "source_proposition_ids": pids, "source_url": SOURCE_URL,
                "source_locator": "Seawater chemistry", "source_scope_note": scope,
                "epistemic_status": "source_attributed_candidate", "uncertainty": 0.35,
                "context": {"state_is_descriptive_candidate": True, "physical_validity_independently_evaluated": False,
                    "simulation_claimed": False, "source_text_persisted": False}}
            engine.store.put_node(state, "world_state")
            states.append(state)

        transition_specs = [
            (0, 1, "dissolved CO2 reacts with seawater to form carbonic acid", [evidence["uptake"]],
             "CO2 dissolution and reaction with seawater, as described in NOAA's Seawater chemistry section."),
            (1, 2, "carbonic acid dissociates into bicarbonate and hydrogen ions", [evidence["pH_hydrogen"]],
             "Carbonic-acid dissociation is source-attributed; the proposition anchor identifies the section and the hydrogen-ion claim."),
            (2, 3, "hydrogen ions react with carbonate ions to form bicarbonate", [evidence["hydrogen_carbonate"], evidence["carbon_forms"]],
             "NOAA explicitly describes this reaction and the resulting relative decrease in carbonate-ion abundance."),
            (2, 4, "increased hydrogen ions correspond to lower pH and greater acidity", [evidence["pH_hydrogen"]],
             "NOAA describes pH as the measurement of acidity and the direction of change; no numerical calculation is performed."),
        ]
        knowledge = []
        for index, (source_idx, target_idx, predicate, pids, basis) in enumerate(transition_specs):
            source_state, target_state = states[source_idx], states[target_idx]
            prop = prop_by_id[pids[0]]
            kid = stable_identifier("uwg.v029.noaa-g2-transformation-candidate", SOURCE_ID, index, source_state["id"], target_state["id"])
            record = {"id": kid, "label": f"{source_state['label']} → {target_state['label']}",
                "record_type": "semantic_knowledge_candidate", "graph_level": "G2",
                "subject_id": source_state["id"], "object_id": target_state["id"],
                "surface_subject": source_state["label"], "surface_predicate": predicate,
                "surface_object": target_state["label"], "predicate": predicate,
                "relation_type": "transformation_relation_candidate",
                "relation_interpretation": {"selected_family": "transformation", "status": "source_attributed_structural_normalization",
                    "evidence": basis, "confidence_margin": 0.0},
                "conditions": ["Ocean seawater chemistry as described by the cited NOAA source"],
                "polarity": "positive", "modality": "asserted", "domain": "ecology_and_ocean_chemistry",
                "source_id": SOURCE_ID, "source_proposition_id": prop["id"], "source_proposition_ids": pids,
                "source_locator": "Seawater chemistry", "provenance_ids": [SOURCE_ID],
                "epistemic_status": "source_attributed_transformation_candidate",
                "context": {"source_url": SOURCE_URL, "normalization_only": True,
                    "simulation_claimed": False, "independent_scientific_validation": False,
                    "source_text_persisted": False}}
            engine.store.put_node(record, "semantic_knowledge_candidate")
            knowledge.append(record)

        ctx = RuntimeContext(engine.store, "v029-noaa-ocean-acidification-g3")
        g3 = engine.registry.invoke("semantic.g2_to_g3", ctx,
            {"knowledge_ids": [item["id"] for item in knowledge],
             "label": "NOAA source-attributed ocean acidification chemistry",
             "objective": "dissolved CO2, seawater chemistry, carbonate ions, hydrogen ions and pH",
             "max_relations": 20})
        structure = g3.get("structure") or {}
        transition_ids = [x["id"] for x in structure.get("state_transformations", [])]
        if len(transition_ids) != len(transition_specs):
            raise RuntimeError(f"G3 did not preserve all explicit state transitions: {g3.get('omitted')}")
        props_for_representation = [p["id"] for p in props]
        representation = engine.registry.invoke("knowledge.world_representation_build", ctx,
            {"proposition_ids": props_for_representation, "source_id": SOURCE_ID,
             "domain": "ecology_and_ocean_chemistry", "representation_kind": "source_attributed_chemical_process",
             "label": "NOAA seawater carbon chemistry: explicitly typed state and transformation representation",
             "state_ids": [x["id"] for x in states], "transformation_ids": transition_ids})
        result = {"status": "BUILT_CANDIDATE", "source_id": SOURCE_ID, "source_url": SOURCE_URL,
            "source_proposition_anchor_ids": list(evidence.values()), "state_ids": [x["id"] for x in states],
            "state_count": len(states), "transformation_ids": transition_ids,
            "transformation_count": len(transition_ids), "g3_structure_id": structure.get("id"),
            "g3_status": g3.get("status"), "g3_knowledge_edge_count": len(structure.get("edges", [])),
            "g3_omitted_count": len(g3.get("omitted", [])),
            "typed_representation_id": representation["representation"]["id"],
            "typed_components": {k: len(v) for k, v in representation["representation"]["payload"]["components"].items()},
            "source_text_persisted": False, "scientific_truth_promoted": False,
            "simulation_executed": False, "quantities_invented": False,
            "limitations": ["States and transformations are candidate normalizations of NOAA source statements.",
                "No chemical equilibrium, reaction kinetics, quantitative units or physical simulation are asserted.",
                "Parser proposition anchors are fragments; the source URL and section locator remain the authoritative attribution."]}
        out = ROOT / "artifacts/v0.29/noaa_ocean_acidification_g3_build_2026-12-03.json"
        out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        engine.store.save_event("knowledge.v029.source_attributed_g3_states_and_transformations", result)
        return result
    finally:
        engine.close()


if __name__ == "__main__":
    print(json.dumps(run(), ensure_ascii=False))
