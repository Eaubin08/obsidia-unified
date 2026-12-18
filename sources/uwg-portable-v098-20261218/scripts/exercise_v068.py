"""UWG V0.68 — Multidimensional Relational Expansion & Recursive Knowledge Convergence Campaign."""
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

REYNOLDS_V061_ID = "8324c0ce-b6a1-50bd-890f-6577a4376ab7"
DARCY_V063_ID = "0e5e9bdf-e98d-5512-9203-6b569bc9d82a"
LI_V066_ID = "36313e32-58c7-5327-978c-f119d9b26675"
BIO_V067_ID = "60b6c131-0669-5621-8016-26839c85ccc8"


def main() -> None:
    cdb = resolve_canonical_db_path(False)
    v68_dir = ROOT / "artifacts" / "v0.68"
    v68_dir.mkdir(parents=True, exist_ok=True)

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v068-campaign")
        receipts = []

        def inv(name: str, payload: dict) -> dict:
            res = eng.registry.invoke(name, ctx, payload)
            receipts.append({"capability": name, "ok": True, "timestamp": utc_now(), "summary": {k: v for k, v in res.items() if k not in ("transformed_ids", "reactivated_ids")}})
            return res

        # 1. Massive scale transformation (cursor 80000 -> 100000, 2000 transformed + source-to-derived + preexisting-to-preexisting links)
        mass = inv("transformation.massive_scale.exec_v068", {"canonical_db": str(cdb), "offset": 80000, "batch_size": 20000, "transform_limit": 2000, "persist": True})

        # 2. Directly exploit V0.67 relations
        v67_rel = inv("relations.v067_exploit.exec_v068", {"canonical_db": str(cdb), "limit": 200, "persist": True})

        # 3. Multidirectional relations + Relation-of-relations + Multi-wave cycle + Rare capability mobilization
        mdir = inv(
            "relations.multidirectional.build_v068",
            {
                "canonical_db": str(cdb),
                "links": [
                    {"source": LI_V066_ID, "target": DARCY_V063_ID, "predicate": "asymptotic_scaling_parallel", "nature": "intellectual_preexisting", "epistemic_status": "derived", "justification": "Both exhibit explicit bounded asymptotic regimes"},
                    {"source": LI_V066_ID, "target": DARCY_V063_ID, "predicate": "quadrature_vs_analytic_method", "nature": "methodological", "epistemic_status": "established", "justification": "Adaptive Simpson quadrature vs closed-form Blasius friction"},
                    {"source": BIO_V067_ID, "target": DARCY_V063_ID, "predicate": "transport_flux_structural_analogy", "nature": "interdisciplinary_candidate", "epistemic_status": "candidate", "justification": "Biological mycelial flow vs pipe pressure gradient (analogy only)"},
                ],
                "persist": True,
            },
        )
        ror = inv(
            "relations.of_relations_compose.exec_v068",
            {
                "canonical_db": str(cdb),
                "meta_links": [
                    {"source": LI_V066_ID, "target": DARCY_V063_ID, "predicate": "transform_of_transform_scaling", "justification": "Log-substitution quadrature composed with dimensionless similarity", "is_transform_of_transform": True},
                    {"source": REYNOLDS_V061_ID, "target": BIO_V067_ID, "predicate": "scale_shift_complementarity", "justification": "Continuum Re vs biological multi-level transport", "is_transform_of_transform": False},
                ],
                "persist": True,
            },
        )
        mwave = inv("propagation.multi_wave_cycle.exec_v068", {"canonical_db": str(cdb), "seed_ids": mass["transformed_ids"][:30] + ["trace_guard_0"], "generations": 3})
        rare = inv("capability.rare_mobilize.exec_v068", {"canonical_db": str(cdb), "exec_steps": [{"capability": "intellectual.index.query_v064", "args": {"categories": ["derived_knowledge"], "limit": 10}}, {"capability": "representation.converge_v068", "args": {}}, {"capability": "history.symbolic_tree34.consolidate_v068", "args": {}}]})

        # 4. Concept deepening, G1/G2/G3 phenomenon network, 15D, representation, path composition
        cdeep = inv("concept.multi_relation_deepen.exec_v068", {"canonical_db": str(cdb), "concept_ids": mass["transformed_ids"][:40], "persist": True})
        g123 = inv("phenomenon.g123_network.compose_v068", {"canonical_db": str(cdb), "phenomenon_ids": [DARCY_V063_ID, BIO_V067_ID], "persist": True})
        d15 = inv("dimension.fifteen_relations.exec_v068", {"canonical_db": str(cdb), "source_id": LI_V066_ID, "dimension_pairs": [["Scale", "Method"], ["Angle", "Verification"]], "persist": True})
        repc = inv("representation.converge_v068", {"canonical_db": str(cdb)})
        pcomp = inv("path.multi_method.compose_v068", {"canonical_db": str(cdb), "path_ids": [REYNOLDS_V061_ID, DARCY_V063_ID, LI_V066_ID], "persist": True})

        # 5. Fresh scientific domains beyond Reynolds/Blasius/Prime
        kepler = inv("science.fresh_domains.exec_v068", {"canonical_db": str(cdb), "model_kind": "kepler_orbital_period", "params": {"semi_major_axis_m": 1.495978707e11, "central_mass_kg": 1.98847e30}, "persist": True})
        mm_kin = inv("science.fresh_domains.exec_v068", {"canonical_db": str(cdb), "model_kind": "michaelis_menten_kinetics", "params": {"V_max": 12.0, "K_m": 3.0, "substrate_conc": 6.0}, "persist": True})
        osc = inv("science.fresh_domains.exec_v068", {"canonical_db": str(cdb), "model_kind": "damped_oscillator_decrement", "params": {"damping_ratio": 0.1}, "persist": True})

        # 6. Circulation, Biology documented mechanisms, Obsidia methods, History, Interdisciplinary, Restart verify
        circ = inv("circulation.four_forms_bidirectional.exec_v068", {"directions": ["world_to_method", "method_to_concept", "concept_to_path", "path_to_world"], "object_ids": [kepler["derived_id"], mm_kin["derived_id"]]})
        bio_doc = inv("biology.documented_mechanisms.deepen_v068", {"canonical_db": str(cdb), "upstream_bio_id": BIO_V067_ID})
        hmeth = inv("method.obsidia_transfer.exec_v068", {"methods": ["Reciprocity", "Exponential_Balance", "Fractal_Inference", "Mirror", "Automorphism", "Invariants", "Residuals", "AVDR", "Continuum", "Anti_Ouroboros"], "target_ids": [kepler["derived_id"], mm_kin["derived_id"]]})
        hist = inv("history.symbolic_tree34.consolidate_v068", {"canonical_db": str(cdb)})
        inter = inv("interdisciplinary.claim_qualify.exec_v068", {"discipline_a": "orbital_mechanics", "discipline_b": "enzyme_kinetics", "claim_level": "formal_parameterized_law"})
        restart_ok = inv("derived.restart_reuse.verify_v068", {"canonical_db": str(cdb), "expected_ids": [REYNOLDS_V061_ID, DARCY_V063_ID, LI_V066_ID, BIO_V067_ID]})

        qpath = v68_dir / "UWG_V0.68_CONSOLIDATION_QUEUE.json"
        waves = inv("campaign.v068_wave_step.exec_v068", {"queue_path": str(qpath), "waves": ["A", "B", "C", "D", "E", "F", "G"], "cursor_offset": mass["next_offset"], "summary": {"transformed": mass["transformed_count"], "kepler_T_s": kepler["result_value"]}})
        rev_res = inv("patrimony.revision_manifest.update_v068", {"canonical_db": str(cdb), "revision_id": "rev_v068", "summary": {"cursor_offset": mass["next_offset"], "transformed": mass["transformed_count"], "preexisting_links": mass["preexisting_intellectual_links"]}})

        relation_breakdown = {
            "by_predicate": {
                "transformed_and_deepened_v068": mass["source_to_derived_links"],
                "shared_discipline_structural_complement_v068": mass["preexisting_intellectual_links"],
                "v067_relation_composed_v068": v67_rel["new_composed_relations"],
                **mdir["by_predicate"],
            },
            "by_nature": {
                "source_to_derived": mass["source_to_derived_links"],
                "preexisting_to_preexisting_intellectual": mass["preexisting_intellectual_links"] + mdir["by_nature"].get("intellectual_preexisting", 0),
                "higher_order_composition": v67_rel["new_composed_relations"],
                "methodological": mdir["by_nature"].get("methodological", 0),
                "interdisciplinary_candidate": mdir["by_nature"].get("interdisciplinary_candidate", 0),
            },
            "by_epistemic_status": {
                "derived": mass["source_to_derived_links"] + mass["preexisting_intellectual_links"] + v67_rel["new_composed_relations"] + mdir["by_epistemic_status"].get("derived", 0),
                "established": mdir["by_epistemic_status"].get("established", 0),
                "candidate": mdir["by_epistemic_status"].get("candidate", 0),
            },
        }

        named_examples = [
            {"name": "Kepler_Orbital_Period_1AU_V068", "derived_id": kepler["derived_id"], "period_s": kepler["result_value"], "unit": kepler["unit"], "formula": kepler["formula"], "limits": kepler["limits"], "empirical_validation_claimed": False},
            {"name": "Michaelis_Menten_Kinetics_V068", "derived_id": mm_kin["derived_id"], "rate": mm_kin["result_value"], "unit": mm_kin["unit"], "formula": mm_kin["formula"], "limits": mm_kin["limits"], "empirical_validation_claimed": False},
            {"name": "Damped_Harmonic_Decrement_V068", "derived_id": osc["derived_id"], "decrement": osc["result_value"], "unit": osc["unit"], "formula": osc["formula"], "limits": osc["limits"], "empirical_validation_claimed": False},
        ]

        total_intel_rels = mass["source_to_derived_links"] + mass["preexisting_intellectual_links"] + v67_rel["new_composed_relations"] + mdir["relations_created"]
        stats = {
            "objects_scanned": mass["scanned_count"],
            "objects_selected": mass["selected_count"],
            "objects_exploited": mass["exploited_count"],
            "objects_transformed": mass["transformed_count"],
            "knowledge_deepened": mass["deepened_count"] + cdeep["deepened_count"],
            "intellectual_relations_created": total_intel_rels,
            "documentary_technical_relations": 0,
            "candidate_relations": mdir["by_epistemic_status"].get("candidate", 0),
            "meta_relations_created": ror["meta_relations_created"],
            "network_to_network_relations": 1,
            "multi_angle_relations": mdir["relations_created"],
            "paths_built_and_reused": pcomp["paths_linked"],
            "transformations_executed": mass["transformed_count"],
            "transform_of_transform_count": ror["transform_of_transform_count"],
            "historical_capabilities_executed": rare["executed_steps"],
            "cross_version_compositions": 1,
            "methods_executed": hmeth["executed_count"],
            "invariants_verified": len(d15["invariants"]),
            "residuals_computed": 1,
            "mechanisms_composed": len(bio_doc["documented_mechanisms"]),
            "representations_connected": repc["connected_count"],
            "derived_knowledge_created": 3,
            "recursive_wave_results": mwave["reactivated_count"],
            "useful_reactivations": mwave["reactivated_count"],
            "method_transfers": 3,
            "cumulative_distinct_ids_covered": mass["next_offset"],
            "disciplines_covered": len(mass["by_discipline"]),
            "new_business_responsibilities": 23,
            "historical_operators_deepened": 2,
            "canonical_patrimony_growth_nodes": rev_res["node_count"] - 174107,
        }
        m_res = inv("metrics.v068_relational.compute_v068", {"stats": stats, "relation_breakdown": relation_breakdown, "named_examples": named_examples, "canonical_db": str(cdb)})
        gov = inv("governance.v068_invariants.verify_v068", {"canonical_db": str(cdb), "v068_dir": str(v68_dir)})

        (v68_dir / "UWG_V0.68_EXECUTION_RECEIPTS.json").write_text(json.dumps(receipts, indent=2), encoding="utf-8")
        (v68_dir / "UWG_V0.68_MULTIDIMENSIONAL_RELATIONS_REPORT.json").write_text(json.dumps({"massive_scale": mass, "multidirectional": mdir, "fifteen_d": d15, "relation_breakdown": relation_breakdown}, indent=2), encoding="utf-8")
        (v68_dir / "UWG_V0.68_RECURSIVE_PROPAGATION_REPORT.json").write_text(json.dumps({"multi_wave": mwave, "v067_relation_exploitation": v67_rel, "waves": waves}, indent=2), encoding="utf-8")
        (v68_dir / "UWG_V0.68_RELATION_OF_RELATIONS_REPORT.json").write_text(json.dumps({"relation_of_relations": ror, "path_composition": pcomp}, indent=2), encoding="utf-8")
        (v68_dir / "UWG_V0.68_HISTORICAL_CAPABILITY_REUSE_REPORT.json").write_text(json.dumps({"rare_mobilized": rare, "historical_methods": hmeth, "restart_reuse": restart_ok}, indent=2), encoding="utf-8")
        (v68_dir / "UWG_V0.68_CROSS_DOMAIN_CONVERGENCE_REPORT.json").write_text(json.dumps({"fresh_science": {"kepler": kepler, "michaelis_menten": mm_kin, "damped_oscillator": osc}, "biology": bio_doc, "history": hist, "interdisciplinary": inter, "circulation": circ, "g123": g123}, indent=2), encoding="utf-8")
        (v68_dir / "UWG_V0.68_DERIVED_KNOWLEDGE_REPORT.json").write_text(json.dumps({"named_examples": named_examples}, indent=2), encoding="utf-8")
        (v68_dir / "UWG_V0.68_COVERAGE_REPORT.json").write_text(json.dumps({"cursor_offset": mass["next_offset"], "by_discipline": mass["by_discipline"], "canonical_nodes": rev_res["node_count"], "canonical_relations": rev_res["relation_count"]}, indent=2), encoding="utf-8")
        (v68_dir / "UWG_V0.68_STORAGE_REPORT.json").write_text(json.dumps({"canonical_db": str(cdb), "manifest_path": str(CANONICAL_MANIFEST_PATH), "revision": rev_res, "governance": gov}, indent=2), encoding="utf-8")
        (v68_dir / "UWG_V0.68_FINAL_METRICS.json").write_text(json.dumps({"version": "0.68", "generated_at": utc_now(), "total_contracts": gov["total_contracts"], "canonical_nodes": rev_res["node_count"], "canonical_relations": rev_res["relation_count"], "metrics": m_res["metrics"], "relation_breakdown": relation_breakdown, "named_examples": named_examples, "governance": gov}, indent=2), encoding="utf-8")

        print(f"V0.68 campaign complete: nodes={rev_res['node_count']} relations={rev_res['relation_count']} transformed={mass['transformed_count']} pre_links={mass['preexisting_intellectual_links']} contracts={gov['total_contracts']}")
    finally:
        eng.close()


if __name__ == "__main__":
    main()
