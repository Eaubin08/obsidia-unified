"""Execute UWG V0.78 campaign directly on data/canonical/worldgraph.sqlite3."""
from __future__ import annotations

import json
from pathlib import Path

from worldgraph.canonical_storage import resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    artifacts_dir = Path("artifacts/v0.78")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    db_path = str(resolve_canonical_db_path())

    start_offset = 0
    v077_queue = Path("artifacts/v0.77/UWG_V0.77_CONSOLIDATION_QUEUE.json")
    if v077_queue.exists():
        try:
            qdata = json.loads(v077_queue.read_text(encoding="utf-8"))
            if qdata.get("enrichment_next_offset") is not None:
                start_offset = int(qdata["enrichment_next_offset"])
        except Exception:
            start_offset = 0

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v078-canonical-campaign")

        # 1-2. Combinatorial Scale & Specialized Relation Reuse (LOT 1-2)
        comb = eng.registry.invoke(
            "combinatorial.specialized_scale.exec_v078",
            ctx,
            {"db_path": db_path, "target_compositions": 360, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.78_COMBINATORIAL_EXPANSION_REPORT.json", comb)
        _write_json(
            artifacts_dir / "UWG_V0.78_SPECIALIZED_RELATION_REUSE_REPORT.json",
            {
                "status": comb["status"],
                "specialized_edges_analyzed": comb["specialized_edges_analyzed"],
                "multi_premise_compositions_executed": comb["multi_premise_compositions_executed"],
                "multi_angle_co_relations_created": comb["multi_angle_co_relations_created"],
                "detailed_examples": comb["detailed_examples"],
            },
        )

        # 3-4. Network of Networks (LOT 3-4)
        net = eng.registry.invoke("network.of_networks_compose.exec_v078", ctx, {"db_path": db_path, "persist": True})
        _write_json(artifacts_dir / "UWG_V0.78_NETWORK_OF_NETWORKS_REPORT.json", net)

        # 5. Multi-Family Cross-Version Interoperability (LOT 5)
        interop = eng.registry.invoke("interoperability.multi_family_exec.v078", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.78_CAPABILITY_INTEROPERABILITY_REPORT.json", interop)

        # 6. Direct Enrichment + New Derived Intellectual Nodes (LOT 6)
        enr = eng.registry.invoke(
            "enrichment.direct_and_new_nodes.exec_v078",
            ctx,
            {"db_path": db_path, "target_count": 1500, "offset": start_offset, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.78_INTELLECTUAL_ENRICHMENT_REPORT.json", enr)

        # 7-8. Conceptual Deepening & G1/G2/G3 (LOT 7-8)
        concept = eng.registry.invoke("concept.g123_network_synth.exec_v078", ctx, {"db_path": db_path, "limit": 25})
        _write_json(artifacts_dir / "UWG_V0.78_CONCEPTUAL_DEEPENING_REPORT.json", concept)

        # 9-12. Multidimensional, Representation & Method/Path Compositions (LOT 9-12)
        mrm = eng.registry.invoke("multidimensional.rep_method_compose.exec_v078", ctx, {"db_path": db_path})
        _write_json(
            artifacts_dir / "UWG_V0.78_MULTIDIMENSIONAL_COMPOSITION_REPORT.json",
            {"dimensions_15_active": mrm["dimensions_15_active"], "composed_15d_shift": mrm["composed_15d_shift"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.78_REPRESENTATION_COMPOSITION_REPORT.json",
            {"representations_15_active": mrm["representations_15_active"], "invented_coordinates_or_weights": mrm["invented_coordinates_or_weights"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.78_METHOD_AND_PATH_REPORT.json",
            {
                "composed_methods": mrm["composed_methods"],
                "founder_methods_redefined": mrm["founder_methods_redefined"],
                "historical_methods_retrieved": mrm["historical_methods_retrieved"],
                "historical_paths_retrieved": mrm["historical_paths_retrieved"],
            },
        )

        # 13. Multiphysics Scientific Composition (LOT 13)
        sci = eng.registry.invoke("science.multiphysics_compose.exec_v078", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.78_SCIENTIFIC_COMPOSITION_REPORT.json", sci)
        _write_json(
            artifacts_dir / "UWG_V0.78_DERIVED_KNOWLEDGE_REPORT.json",
            {"new_derived_nodes_created": enr["new_derived_nodes_created"], "scientific_composition": sci, "network_of_networks": net},
        )

        # 14-16. Biology, Universal History & Obsidia Convergence (LOT 14-16)
        bio_obs = eng.registry.invoke("patrimony.bio_history_obsidia_v078.exec_v078", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.78_STRUCTURAL_TRANSFER_REPORT.json", bio_obs)

        # 17. Budgeted Multi-Generation Propagation (LOT 17)
        prop = eng.registry.invoke("propagation.multi_gen_budgeted.exec_v078", ctx, {"db_path": db_path, "budget": 300})
        _write_json(artifacts_dir / "UWG_V0.78_DIFFERENTIAL_PROPAGATION_REPORT.json", prop)

        # 18. Unprepared Evaluation (LOT 18)
        ev = eng.registry.invoke("evaluation.unprepared_v078.exec_v078", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.78_UNIVERSAL_EXPLOITATION_REPORT.json", ev)

        # 19-20. Consumer Interfaces, Revision & Governance (LOT 19-20)
        iface = eng.registry.invoke("consumer.canonical_runtime_v078.verify_v078", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.78_CONSUMER_INTERFACES_REPORT.json", iface)

        rev = eng.registry.invoke("persistence.canonical_revision_v078.update_v078", ctx, {"db_path": db_path})
        gov = eng.registry.invoke("governance.v078_invariants.check_v078", ctx, {"db_path": db_path})

        _write_json(
            artifacts_dir / "UWG_V0.78_STORAGE_REPORT.json",
            {
                "status": "OK",
                "canonical_db_path": db_path,
                "per_version_sqlite_copies_in_artifacts": 0,
                "canonical_nodes": rev["canonical_nodes"],
                "canonical_relations": rev["canonical_relations"],
                "revision_file": rev["revision_file"],
                "manifest_file": rev["manifest_file"],
                "disk_free_gb": gov["disk_free_gb"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.78_CONSOLIDATION_QUEUE.json",
            {
                "version": "0.78",
                "updated_at": utc_now(),
                "enrichment_start_offset": start_offset,
                "enrichment_next_offset": enr["next_offset"],
                "enriched_directly_v078": enr["enriched_directly_count"],
                "new_derived_nodes_created_v078": enr["new_derived_nodes_created"],
                "multi_premise_compositions_v078": comb["multi_premise_compositions_executed"],
                "second_order_compositions_v078": net["second_order_compositions_created"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.78_EXECUTION_RECEIPTS.json",
            {
                "version": "0.78",
                "timestamp": utc_now(),
                "receipts": {
                    "combinatorial_scale": comb["status"],
                    "network_of_networks": net["status"],
                    "multi_family_interop": interop["status"],
                    "direct_and_new_nodes": enr["status"],
                    "conceptual_g123": concept["status"],
                    "multidimensional_rep_method": mrm["status"],
                    "multiphysics_compose": sci["status"],
                    "bio_history_obsidia": bio_obs["status"],
                    "budgeted_propagation": prop["status"],
                    "unprepared_eval": ev["status"],
                    "consumer_interfaces": iface["status"],
                    "canonical_revision": rev["status"],
                    "governance": gov["status"],
                },
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.78_FINAL_METRICS.json",
            {
                "version": "0.78",
                "timestamp": utc_now(),
                "total_contracts": len(eng.registry.descriptors()),
                "new_v078_contracts": 13,
                "fixed_contract_quota": "NONE",
                "canonical_nodes": rev["canonical_nodes"],
                "canonical_relations": rev["canonical_relations"],
                "multi_premise_compositions_v078": comb["multi_premise_compositions_executed"],
                "multi_angle_co_relations_v078": comb["multi_angle_co_relations_created"],
                "second_order_compositions_v078": net["second_order_compositions_created"],
                "enriched_directly_v078": enr["enriched_directly_count"],
                "new_derived_nodes_created_v078": enr["new_derived_nodes_created"],
                "pipelines_executed_v078": interop["pipelines_executed"],
                "coupled_dispersion_frequency_hz": sci["coupled_dispersion_frequency_hz"],
                "helmholtz_cavity_frequency_hz": sci["helmholtz_cavity_frequency_hz"],
                "model_confrontation_diff_hz": sci["model_confrontation_diff_hz"],
                "empirical_validation_claimed": sci["empirical_validation_claimed"],
                "development_cases_count": ev["development_cases_count"],
                "frozen_held_out_cases_count": ev["frozen_held_out_cases_count"],
                "kx108_authority_preserved": gov["kx108_authority_preserved"],
                "freeze": gov["freeze"],
                "release": gov["release"],
                "disk_free_gb": gov["disk_free_gb"],
                "per_version_sqlite_copies": 0,
            },
        )
        print(
            f"V0.78 campaign completed: contracts={len(eng.registry.descriptors())}, "
            f"nodes={rev['canonical_nodes']}, relations={rev['canonical_relations']}, "
            f"multi_premise={comb['multi_premise_compositions_executed']}, "
            f"second_order={net['second_order_compositions_created']}, "
            f"enriched={enr['enriched_directly_count']}, new_nodes={enr['new_derived_nodes_created']}"
        )
    finally:
        eng.close()


if __name__ == "__main__":
    main()
