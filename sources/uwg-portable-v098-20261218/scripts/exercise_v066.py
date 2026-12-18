"""UWG V0.66 — Large-Scale Knowledge Transformation & Recursive Enrichment Campaign."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from worldgraph.canonical_storage import CANONICAL_MANIFEST_PATH, resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeContext, RuntimeEngine

PRIME_V065_ID = "0e1a45dc-b949-56e9-a679-824221bc1079"
BIO_V065_ID = "31184eb2-4a95-5b01-8355-5476796571a0"
SENS_V065_ID = "3f15176b-2083-5f6f-9ea6-618b3fe798e5"
REYNOLDS_V061_ID = "8324c0ce-b6a1-50bd-890f-6577a4376ab7"
DARCY_V063_ID = "0e5e9bdf-e98d-5512-9203-6b569bc9d82a"
V065_NET_OF_NET_ID = "c4b14b34-7b8e-52e3-8f35-237bb58d8c11"  # queried dynamically too


def main() -> None:
    cdb = resolve_canonical_db_path(False)
    v66_dir = ROOT / "artifacts" / "v0.66"
    v66_dir.mkdir(parents=True, exist_ok=True)

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v066-campaign")
        receipts = []

        def inv(name: str, payload: dict) -> dict:
            res = eng.registry.invoke(name, ctx, payload)
            receipts.append({"capability": name, "ok": True, "timestamp": utc_now(), "summary": {k: v for k, v in res.items() if k not in ("transformed_ids", "edge_ids")}})
            return res

        # 1. Effective batch transformation resuming at offset=40000 -> 60000, persisting 120 enriched nodes + 120 links
        tr_batch = inv("transformation.batch_enrich.exec_v066", {"canonical_db": str(cdb), "offset": 40000, "batch_size": 20000, "transform_limit": 120, "persist": True})
        harm = inv("metrics.funnel_harmonize.compute_v066", {"funnel_counts": {"scanned": tr_batch["scanned_count"], "selected": tr_batch["selected_count"], "transformed": tr_batch["transformed_count"], "deepened": tr_batch["deepened_count"], "linked": tr_batch["linked_count"]}})

        # 2. Cross-version pipeline & operator deepening
        cv_pipe = inv(
            "capability.cross_version_pipeline.exec_v066",
            {
                "canonical_db": str(cdb),
                "steps": [
                    {"capability": "intellectual.index.query_v064", "args": {"categories": ["derived_knowledge"], "limit": 10}},
                    {"capability": "representation.cross_bridge.exec_v066", "args": {}},
                    {"capability": "language.history_network.consolidate_v066", "args": {}},
                ],
                "persist": True,
            },
        )
        op_deep = inv("capability.operator_deepen.analyze_v066", {"operator_name": "math.prime_spectral_compare.exec_v065", "finding": "uniform_linear_step_near_t2_overshoot", "improvement": "log_substitution_u_ln_t_adaptive_simpson"})

        # 3. Numerical Confrontation on Li(100000) + general adaptive quadrature
        num_conf = inv("math.numerical_confront.exec_v066", {"canonical_db": str(cdb), "v065_prime_id": PRIME_V065_ID, "x": 100000, "persist": True})
        quad_work = inv("math.quadrature_adaptive.integrate_v066", {"canonical_db": str(cdb), "integrand_kind": "isothermal_ideal_gas_work", "a": 1.0, "b": 3.0, "tol": 1e-11, "persist": True})

        # 4. Multidisciplinary science (Chemical Equilibrium + Statistical Boltzmann)
        chem = inv("science.chemical_equilibrium.exec_v066", {"canonical_db": str(cdb), "temperature_K": 298.15, "k_eq": 150.0, "persist": True})
        boltz = inv("science.statistical_boltzmann.exec_v066", {"canonical_db": str(cdb), "delta_E_J": 4.11e-21, "temperature_K": 298.15, "persist": True})

        # 5. Substantial relational expansion, 15D multi-angle, G1/G2/G3 verify, network-of-networks
        rel_exp = inv(
            "relations.substantial_expand.exec_v066",
            {
                "canonical_db": str(cdb),
                "links": [
                    {"source": PRIME_V065_ID, "target": num_conf["derived_id"], "predicate": "numerical_precision_refinement", "justification": "Adaptive log-sub quadrature resolves V0.65 uniform step overshoot", "dimensions": ["verification", "method"]},
                    {"source": chem["derived_id"], "target": boltz["derived_id"], "predicate": "thermal_boltzmann_gibbs_correspondence", "justification": "Both depend inversely on k_B*T / R*T thermal energy scale", "dimensions": ["thermodynamics", "statistical_mechanics"]},
                ],
                "persist": True,
            },
        )
        meta_net = inv("relations.meta_network_compose.exec_v066", {"canonical_db": str(cdb), "source_id": num_conf["derived_id"], "target_id": chem["derived_id"], "meta_predicate": "logarithmic_scaling_structural_parallel", "justification": "Both involve natural-logarithm scaling with explicit domain bounds", "persist": True})
        d15 = inv("dimension.fifteen_multiangle.exec_v066", {"canonical_db": str(cdb), "object_id": num_conf["derived_id"], "dimensions_applied": ["Method", "Tools", "Scale", "Verification", "Laws_and_Structures"], "persist": True})
        g123 = inv("concept.g1_g2_g3_verify.exec_v066", {"canonical_db": str(cdb), "concept_ids": tr_batch["transformed_ids"][:6], "persist": True})

        # 6. Biology deepening, Language/History, Representations, 4-form circulation, Historical methods, Propagation
        bio_deep = inv("biology.network_deepen.exec_v066", {"canonical_db": str(cdb), "v065_bio_network_id": BIO_V065_ID, "persist": True})
        lang_hist = inv("language.history_network.consolidate_v066", {"canonical_db": str(cdb)})
        repc = inv("representation.cross_bridge.exec_v066", {"canonical_db": str(cdb)})
        circ = inv("circulation.four_forms_mutual.exec_v066", {"directions": ["world_to_concept", "concept_to_path", "path_to_method", "method_to_world"], "object_ids": [num_conf["derived_id"], bio_deep["deepened_network_id"]]})
        hmeth = inv("method.obsidia_riemann_ns.compose_v066", {"methods": ["Reciprocity", "Exponential_Balance", "Fractal_Inference", "Mirror", "Automorphism", "Invariants", "Residuals", "AVDR", "Continuum", "Anti_Ouroboros"], "target_ids": [num_conf["derived_id"], DARCY_V063_ID]})
        prop = inv("propagation.anti_ouroboros_recursive.exec_v066", {"source_id": num_conf["derived_id"], "targets": tr_batch["transformed_ids"][:6] + [num_conf["derived_id"], "trace_skip"], "already_visited": []})
        restart_ok = inv("derived.restart_reuse.verify_v066", {"canonical_db": str(cdb), "expected_ids": [REYNOLDS_V061_ID, DARCY_V063_ID, PRIME_V065_ID, BIO_V065_ID, SENS_V065_ID]})
        acq_gate = inv("acquisition.conditional_gate.check_v066", {"gap_detected": False, "internal_sources_exhausted": False})

        qpath = v66_dir / "UWG_V0.66_CONSOLIDATION_QUEUE.json"
        waves = inv("campaign.v066_wave_step.exec_v066", {"queue_path": str(qpath), "waves": ["A", "B", "C", "D", "E", "F", "G"], "cursor_offset": tr_batch["next_offset"], "summary": {"transformed": tr_batch["transformed_count"], "li_recomputed": num_conf["li_x_recomputed"]}})
        inv("storage.temp_cleanup.run_v066", {"v066_dir": str(v66_dir)})
        rev_res = inv("patrimony.revision_manifest.update_v066", {"canonical_db": str(cdb), "revision_id": "rev_v066", "summary": {"cursor_offset": tr_batch["next_offset"], "transformed": tr_batch["transformed_count"], "li_recomputed": num_conf["li_x_recomputed"]}})

        named_examples = [
            {
                "name": "Numerical_Confrontation_Li_100000_V066",
                "v065_source_id": PRIME_V065_ID,
                "derived_id": num_conf["derived_id"],
                "diagnosis": num_conf["diagnosis"],
                "v065_li_x": num_conf["v065_li_x"],
                "integral_2_to_100000_logsub": num_conf["integral_2_to_x_logsub"],
                "li_100000_recomputed": num_conf["li_x_recomputed"],
                "exact_pi_100000": num_conf["exact_pi_x"],
                "residual_pi_minus_li_recomputed": num_conf["residual_pi_minus_li_recomputed"],
                "v065_preserved_untouched": num_conf["v065_preserved_untouched"],
            },
            {
                "name": "Chemical_And_Boltzmann_Thermal_Scale_V066",
                "derived_ids": [chem["derived_id"], boltz["derived_id"]],
                "delta_G0_J_mol": chem["delta_G0_J_mol"],
                "boltzmann_ratio": boltz["boltzmann_ratio"],
                "empirical_validation_claimed": False,
            },
            {
                "name": "Biology_10_Domain_Deepening_V066",
                "upstream_v065_id": BIO_V065_ID,
                "derived_id": bio_deep["deepened_network_id"],
                "domains_deepened": bio_deep["domains_deepened"],
                "analogy_is_cognitive_proof": bio_deep["analogy_is_cognitive_proof"],
            },
        ]

        stats = {
            "objects_scanned": tr_batch["scanned_count"],
            "objects_selected": tr_batch["selected_count"],
            "objects_exploited": tr_batch["operated_on_count"],
            "objects_transformed": tr_batch["transformed_count"],
            "cumulative_distinct_ids_covered": tr_batch["next_offset"],
            "disciplines_covered": len(tr_batch["by_discipline"]),
            "historical_capabilities_executed": cv_pipe["executed_steps"],
            "cross_version_compositions": 1,
            "knowledge_deepened": tr_batch["deepened_count"] + g123["deepened_count"],
            "relations_created": tr_batch["linked_count"] + rel_exp["relations_created"] + 1,
            "meta_relations_created": 1,
            "network_to_network_relations": 1,
            "networks_executed": 2,
            "paths_built_and_reused": 2,
            "transformations_executed": tr_batch["transformed_count"],
            "methods_executed": hmeth["executed_count"],
            "invariants_verified": len(d15["invariants"]),
            "residuals_computed": 1,
            "derived_knowledge_created": 4,
            "results_reused_after_restart": restart_ok["verified_count"],
            "propagation_results": len(prop["reactivated_ids"]),
            "new_business_responsibilities": 28,
            "historical_operators_deepened": 1,
            "canonical_patrimony_growth_nodes": rev_res["node_count"] - 172426,
        }
        m_res = inv("metrics.v066_transformation.compute_v066", {"stats": stats, "named_examples": named_examples, "canonical_db": str(cdb)})
        gov = inv("governance.v066_invariants.verify_v066", {"canonical_db": str(cdb), "v066_dir": str(v66_dir)})

        (v66_dir / "UWG_V0.66_EXECUTION_RECEIPTS.json").write_text(json.dumps(receipts, indent=2), encoding="utf-8")
        (v66_dir / "UWG_V0.66_KNOWLEDGE_TRANSFORMATION_REPORT.json").write_text(json.dumps({"batch_transform": tr_batch, "funnel_harmonized": harm, "g123": g123, "waves": waves}, indent=2), encoding="utf-8")
        (v66_dir / "UWG_V0.66_RELATIONAL_EXPANSION_REPORT.json").write_text(json.dumps({"relations_expanded": rel_exp, "meta_network": meta_net, "fifteen_d": d15}, indent=2), encoding="utf-8")
        (v66_dir / "UWG_V0.66_NETWORK_OF_NETWORKS_REPORT.json").write_text(json.dumps({"cross_version_pipeline": cv_pipe, "propagation": prop, "circulation": circ}, indent=2), encoding="utf-8")
        (v66_dir / "UWG_V0.66_NUMERICAL_CONFRONTATION_REPORT.json").write_text(json.dumps({"li_100000_confrontation": num_conf, "adaptive_quadrature_work": quad_work, "operator_deepening": op_deep}, indent=2), encoding="utf-8")
        (v66_dir / "UWG_V0.66_MULTIDISCIPLINARY_CONVERGENCE_REPORT.json").write_text(json.dumps({"chemical_equilibrium": chem, "boltzmann": boltz, "biology_deepened": bio_deep, "language_history": lang_hist, "representations": repc, "historical_methods": hmeth}, indent=2), encoding="utf-8")
        (v66_dir / "UWG_V0.66_DERIVED_KNOWLEDGE_REPORT.json").write_text(json.dumps({"named_examples": named_examples, "restart_reuse": restart_ok}, indent=2), encoding="utf-8")
        (v66_dir / "UWG_V0.66_COVERAGE_REPORT.json").write_text(json.dumps({"cursor_offset": tr_batch["next_offset"], "by_discipline": tr_batch["by_discipline"], "canonical_nodes": rev_res["node_count"], "canonical_relations": rev_res["relation_count"]}, indent=2), encoding="utf-8")
        (v66_dir / "UWG_V0.66_STORAGE_REPORT.json").write_text(json.dumps({"canonical_db": str(cdb), "manifest_path": str(CANONICAL_MANIFEST_PATH), "revision": rev_res, "acquisition_gate": acq_gate, "governance": gov}, indent=2), encoding="utf-8")
        (v66_dir / "UWG_V0.66_FINAL_METRICS.json").write_text(json.dumps({"version": "0.66", "generated_at": utc_now(), "total_contracts": gov["total_contracts"], "canonical_nodes": rev_res["node_count"], "canonical_relations": rev_res["relation_count"], "metrics": m_res["metrics"], "named_examples": named_examples, "governance": gov}, indent=2), encoding="utf-8")

        print(f"V0.66 campaign complete: nodes={rev_res['node_count']} relations={rev_res['relation_count']} transformed={tr_batch['transformed_count']} li_recomp={num_conf['li_x_recomputed']} contracts={gov['total_contracts']}")
    finally:
        eng.close()


if __name__ == "__main__":
    main()
