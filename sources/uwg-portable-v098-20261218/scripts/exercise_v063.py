"""UWG V0.63 — Universal Knowledge Activation & Executable Knowledge Chains Campaign."""
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from worldgraph.canonical_storage import CANONICAL_MANIFEST_PATH, resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeContext, RuntimeEngine

REYNOLDS_V061_ID = "8324c0ce-b6a1-50bd-890f-6577a4376ab7"
BLASIUS_V062_ID = "efbc6b3e-de31-56fb-923e-f118d1e55144"


def main() -> None:
    cdb = resolve_canonical_db_path(False)
    v63_dir = ROOT / "artifacts" / "v0.63"
    v63_dir.mkdir(parents=True, exist_ok=True)

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v063-campaign")
        receipts = []

        def inv(name: str, payload: dict) -> dict:
            res = eng.registry.invoke(name, ctx, payload)
            receipts.append({"capability": name, "ok": True, "timestamp": utc_now(), "summary": {k: v for k, v in res.items() if k not in ("intermediate_results", "matches")}})
            return res

        # 1. Universal canonical activation (2 batches = 10,000 nodes scanned) + index
        b1 = inv("universal.canonical_queue.activate_batch_v063", {"canonical_db": str(cdb), "batch_size": 5000, "offset": 0})
        b2 = inv("universal.canonical_queue.activate_batch_v063", {"canonical_db": str(cdb), "batch_size": 5000, "offset": b1["next_offset"]})
        idx_res = inv("universal.patrimony_index.build_v063", {"canonical_db": str(cdb), "limit": 5000})

        scanned_total = b1["scanned_count"] + b2["scanned_count"]
        intellectual_total = b1["classified_counts"]["intellectual"] + b2["classified_counts"]["intellectual"]
        linguistic_total = b1["classified_counts"]["linguistic"] + b2["classified_counts"]["linguistic"]
        tech_trace_total = (
            b1["classified_counts"]["technical"] + b1["classified_counts"]["trace"]
            + b2["classified_counts"]["technical"] + b2["classified_counts"]["trace"]
        )

        # 2. Cross-version capability discovery & execution
        disc_fluid = inv("capability.cross_version.discover_v063", {"target_inputs": ["canonical_db"], "domain_hint": "fluid", "max_results": 25})
        disc_concept = inv("capability.cross_version.discover_v063", {"target_inputs": ["canonical_db"], "domain_hint": "concept", "max_results": 25})
        cv_comp = inv(
            "capability.cross_version.compose_exec_v063",
            {
                "canonical_db": str(cdb),
                "steps": [
                    {"capability": "universal.patrimony_index.build_v063", "args": {"limit": 1000}},
                    {"capability": "science.obsidia_chain.converge_v063", "args": {}},
                    {"capability": "history.tree34_7temp_chain.exec_v063", "args": {}},
                ],
                "persist": True,
            },
        )

        # 3. Prerequisite gate + Executable knowledge chain + Darcy-Weisbach (Reynolds V0.61 -> Blasius V0.62 -> Darcy-Weisbach V0.63)
        gate_block = inv("chain.prerequisite_gate.check_v063", {"required_vars": ["Re", "f", "D", "U", "rho"], "provided_vars": {"Re": 74715.5689}, "required_units": {"D": "m"}, "provided_units": {"D": "mm"}})
        kchain = inv(
            "chain.executable_knowledge.build_v063",
            {
                "canonical_db": str(cdb),
                "chain_name": "Reynolds_V061_Blasius_V062_DarcyWeisbach_V063",
                "steps": [
                    {"name": "reynolds_v061", "required_inputs": ["U", "D", "rho", "mu"], "provided_inputs": ["U", "D", "rho", "mu"], "outputs": ["Re"]},
                    {"name": "blasius_v062", "required_inputs": ["Re"], "outputs": ["f", "regime"]},
                    {"name": "darcy_weisbach_v063", "required_inputs": ["f", "regime"], "provided_inputs": ["U", "D", "rho", "g"], "outputs": ["dp_per_L_pa_m", "hf_per_L_dimless"]},
                ],
                "persist": True,
            },
        )
        dw = inv("science.darcy_weisbach_chain.exec_v063", {"canonical_db": str(cdb), "reynolds_id": REYNOLDS_V061_ID, "blasius_id": BLASIUS_V062_ID, "persist": True})
        inv("derived.reuse_ledger.record_v063", {"canonical_db": str(cdb), "source_derived_id": REYNOLDS_V061_ID, "target_chain_id": dw["derived_id"], "role": "upstream_reynolds_input", "persist": True})
        inv("derived.reuse_ledger.record_v063", {"canonical_db": str(cdb), "source_derived_id": BLASIUS_V062_ID, "target_chain_id": dw["derived_id"], "role": "upstream_blasius_friction_input", "persist": True})

        # 4. Multidisciplinary scientific chains
        carnot = inv("science.multidisciplinary_chain.exec_v063", {"canonical_db": str(cdb), "chain_kind": "carnot_efficiency", "params": {"T_hot_K": 800.0, "T_cold_K": 300.0}, "persist": True})
        sb = inv("science.multidisciplinary_chain.exec_v063", {"canonical_db": str(cdb), "chain_kind": "stefan_boltzmann_flux", "params": {"T_K": 5778.0, "emissivity": 1.0}, "persist": True})
        pnt = inv("science.multidisciplinary_chain.exec_v063", {"canonical_db": str(cdb), "chain_kind": "prime_counting_asymptotic", "params": {"x": 1000000.0}, "persist": True})

        # 5. Conceptual, linguistic filter, mechanism, higher-order, path chains
        sample_conc = (b1["intellectual_ids"] + b2["intellectual_ids"])[:5]
        cchain = inv("concept.crystallized_chain.extend_v063", {"canonical_db": str(cdb), "concept_ids": sample_conc, "relation_predicate": "conceptual_activation_chain", "persist": True})
        lfilter = inv("concept.linguistic_filter.qualify_v063", {"canonical_db": str(cdb), "node_ids": (b1["linguistic_ids"][:5] + sample_conc[:3])})
        mchain = inv("mechanism.executable_chain.compose_v063", {"canonical_db": str(cdb), "mechanisms": [{"id": "reynolds_transport", "outputs": ["Re"], "unit": "dimless"}, {"id": "blasius_wall_friction", "inputs": ["Re"], "outputs": ["f"], "unit": "dimless"}], "persist": True})
        hochain = inv("relations.higher_order_chain.build_v063", {"canonical_db": str(cdb), "chain_a_id": kchain["chain_id"], "chain_b_id": cchain["chain_id"], "meta_predicate": "complementary_scientific_conceptual_chain", "justification": "Fluid transport chain anchored to crystallized conceptual nodes", "persist": True})
        pchain = inv("path.reusable_chain.compose_v063", {"canonical_db": str(cdb), "path_ids": [kchain["chain_id"], mchain["chain_id"]], "persist": True})

        # 6. 15D, representation, 4-form, historical methods, Obsidia, History, propagation, gate, wave
        d15 = inv("dimension.fifteen_chain.exec_v063", {"canonical_db": str(cdb), "source_id": dw["derived_id"], "shifts": ["scale_macro", "representation_analytic", "referential_eulerian"], "persist": True})
        rep = inv("representation.passage_chain.exec_v063", {"canonical_db": str(cdb), "from_rep": "graph", "to_rep": "analytic_law", "object_id": dw["derived_id"]})
        circ = inv("circulation.four_forms_chain.exec_v063", {"directions": ["world_to_concept", "concept_to_method", "method_to_path", "path_to_world"], "object_ids": [dw["derived_id"], carnot["derived_id"]]})
        hmeth = inv("method.historical_chain.exec_v063", {"methods": ["Reciprocity", "Exponential_Balance", "AVDR", "Continuum", "Anti_Ouroboros", "Fractal_Inference"], "target_ids": [dw["derived_id"]]})
        obs = inv("science.obsidia_chain.converge_v063", {"canonical_db": str(cdb)})
        hist = inv("history.tree34_7temp_chain.exec_v063", {"canonical_db": str(cdb)})
        prop = inv("propagation.chain_gain.trigger_v063", {"source_chain_id": dw["derived_id"], "new_gain": "dp_per_L_pa_m", "targets": sample_conc + b1["trace_ids"][:3]})
        acq_gate = inv("acquisition.conditional_gate.check_v063", {"gap_detected": False, "gap_description": "", "internal_sources_exhausted": False})

        queue_path = v63_dir / "UWG_V0.63_CONSOLIDATION_QUEUE.json"
        wave_res = inv("campaign.v063_universal_wave.step_v063", {"queue_path": str(queue_path), "waves": ["A", "B", "C", "D", "E", "F", "G"], "summary": {"scanned": scanned_total, "intellectual_activated": intellectual_total, "darcy_weisbach_id": dw["derived_id"]}})

        # 7. Update revision & manifest
        rev_res = inv("patrimony.revision_manifest.update_v063", {"canonical_db": str(cdb), "revision_id": "rev_v063", "summary": {"scanned": scanned_total, "darcy_weisbach_id": dw["derived_id"], "dp_per_L_pa_m": dw["dp_per_L_pa_m"]}})

        named_chains = [
            {
                "name": "Reynolds_V061 -> Blasius_V062 -> DarcyWeisbach_V063",
                "derived_id": dw["derived_id"],
                "upstream_ids": [REYNOLDS_V061_ID, BLASIUS_V062_ID],
                "formula": dw["law_formula"],
                "dp_per_L_pa_m": dw["dp_per_L_pa_m"],
                "hf_per_L_dimless": dw["hf_per_L_dimless"],
                "units": {"dp_per_L": dw["unit_dp"], "hf_per_L": dw["unit_hf"]},
                "hypotheses": dw["hypotheses"],
                "limits": dw["limits"],
                "empirical_validation_claimed": dw["empirical_validation_claimed"],
                "epistemic_status": dw["epistemic_status"],
            },
            {"name": "Carnot_Efficiency_V063", "derived_id": carnot["derived_id"], "result_value": carnot["result_value"], "unit": carnot["unit"], "formula": carnot["formula"], "limits": carnot["limits"], "empirical_validation_claimed": False},
            {"name": "Stefan_Boltzmann_Flux_V063", "derived_id": sb["derived_id"], "result_value": sb["result_value"], "unit": sb["unit"], "formula": sb["formula"], "limits": sb["limits"], "empirical_validation_claimed": False},
            {"name": "Prime_Counting_Asymptotic_V063", "derived_id": pnt["derived_id"], "result_value": pnt["result_value"], "unit": pnt["unit"], "formula": pnt["formula"], "limits": pnt["limits"], "empirical_validation_claimed": False},
        ]

        rels_created = cchain["relations_created"] + 3  # +2 DW edges +1 higher-order edge
        stats = {
            "universal_objects_scanned": scanned_total,
            "intellectual_objects_activated": intellectual_total,
            "linguistic_objects_filtered": linguistic_total + len(lfilter["linguistic_filtered"]),
            "technical_trace_objects_filtered": tech_trace_total,
            "capabilities_discovered_across_versions": disc_fluid["matched_count"] + disc_concept["matched_count"],
            "cross_version_compositions_executed": 1,
            "executable_knowledge_chains_built": 1,
            "executable_knowledge_chains_executed": 4,
            "downstream_reused_derived_objects": 2,
            "scientific_chains_executed": 4,
            "conceptual_chains_extended": 1,
            "mechanism_chains_composed": 1,
            "higher_order_chain_links": 1,
            "reusable_path_compositions": 1,
            "fifteen_d_transformation_chains": 1,
            "representation_passages_verified": 1,
            "four_form_circulations": circ["composed_count"],
            "historical_method_chains_executed": hmeth["executed_count"],
            "obsidia_convergent_chains": obs["active_chains"],
            "history_tree34_7temp_consolidations": 1,
            "recursive_propagations_triggered": len(prop["reactivated_ids"]),
            "prerequisite_blocks_enforced": 1,
            "relations_created": rels_created,
            "canonical_nodes": rev_res["node_count"],
            "canonical_relations": rev_res["relation_count"],
        }
        m_res = inv("metrics.v063_activation.compute_v063", {"stats": stats, "named_chains": named_chains, "canonical_db": str(cdb), "artifacts_dir": str(v63_dir)})
        inv("governance.temp_artifacts.clean_v063", {"v063_dir": str(v63_dir)})
        gov = inv("governance.v063_invariants.verify_v063", {"canonical_db": str(cdb), "v063_dir": str(v63_dir)})

        # Write all V0.63 JSON reports
        (v63_dir / "UWG_V0.63_EXECUTION_RECEIPTS.json").write_text(json.dumps(receipts, indent=2), encoding="utf-8")
        (v63_dir / "UWG_V0.63_UNIVERSAL_ACTIVATION_REPORT.json").write_text(json.dumps({"batch_1": b1, "batch_2": b2, "index": idx_res, "linguistic_filter": lfilter, "waves": wave_res}, indent=2), encoding="utf-8")
        (v63_dir / "UWG_V0.63_KNOWLEDGE_CHAINS_REPORT.json").write_text(json.dumps({"executable_chain": kchain, "conceptual_chain": cchain, "mechanism_chain": mchain, "higher_order_chain": hochain, "path_chain": pchain, "prerequisite_gate_blocked_sample": gate_block}, indent=2), encoding="utf-8")
        (v63_dir / "UWG_V0.63_SCIENTIFIC_CHAINS_REPORT.json").write_text(json.dumps({"darcy_weisbach": dw, "carnot": carnot, "stefan_boltzmann": sb, "prime_counting": pnt}, indent=2), encoding="utf-8")
        (v63_dir / "UWG_V0.63_HISTORICAL_CAPABILITY_REUSE_REPORT.json").write_text(json.dumps({"discover_fluid": disc_fluid, "discover_concept": disc_concept, "cross_version_composition": cv_comp}, indent=2), encoding="utf-8")
        (v63_dir / "UWG_V0.63_DERIVED_KNOWLEDGE_REPORT.json").write_text(json.dumps({"named_chains": named_chains, "reuse_upstream": [REYNOLDS_V061_ID, BLASIUS_V062_ID]}, indent=2), encoding="utf-8")
        (v63_dir / "UWG_V0.63_COVERAGE_REPORT.json").write_text(json.dumps({"scanned_total": scanned_total, "intellectual_total": intellectual_total, "linguistic_total": linguistic_total, "technical_trace_total": tech_trace_total, "canonical_nodes": rev_res["node_count"], "canonical_relations": rev_res["relation_count"]}, indent=2), encoding="utf-8")
        (v63_dir / "UWG_V0.63_STORAGE_REPORT.json").write_text(json.dumps({"canonical_db": str(cdb), "manifest_path": str(CANONICAL_MANIFEST_PATH), "revision": rev_res, "governance": gov, "acquisition_gate": acq_gate}, indent=2), encoding="utf-8")
        (v63_dir / "UWG_V0.63_FINAL_METRICS.json").write_text(json.dumps({"version": "0.63", "generated_at": utc_now(), "total_contracts": gov["total_contracts"], "metrics": m_res["metrics"], "named_chains": named_chains, "governance": gov}, indent=2), encoding="utf-8")

        print(f"V0.63 campaign complete: nodes={rev_res['node_count']} relations={rev_res['relation_count']} dp_per_L={dw['dp_per_L_pa_m']} Pa/m contracts={gov['total_contracts']}")
    finally:
        eng.close()


if __name__ == "__main__":
    main()
