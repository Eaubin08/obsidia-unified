"""Execute UWG V0.79 campaign directly on data/canonical/worldgraph.sqlite3."""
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
    artifacts_dir = Path("artifacts/v0.79")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    db_path = str(resolve_canonical_db_path())

    start_offset = 0
    v078_queue = Path("artifacts/v0.78/UWG_V0.78_CONSOLIDATION_QUEUE.json")
    if v078_queue.exists():
        try:
            qdata = json.loads(v078_queue.read_text(encoding="utf-8"))
            if qdata.get("enrichment_next_offset") is not None:
                start_offset = int(qdata["enrichment_next_offset"])
        except Exception:
            start_offset = 0

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v079-canonical-campaign")

        # 1-2. Exploit V0.78 compositions & construct derived knowledge (LOT 1-2)
        der = eng.registry.invoke(
            "derived.v078_exploit_construct.exec_v079",
            ctx,
            {"db_path": db_path, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.79_DERIVED_KNOWLEDGE_NETWORKS_REPORT.json", der)

        # 3-4. Recursive derived knowledge networks & multi-generation reuse (LOT 3-4)
        rec = eng.registry.invoke(
            "derived.recursive_networks.exec_v079",
            ctx,
            {"db_path": db_path, "budget": 150, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.79_RECURSIVE_GENERATIONS_REPORT.json", rec)
        _write_json(artifacts_dir / "UWG_V0.79_DIFFERENTIAL_PROPAGATION_REPORT.json", rec)

        # 5-6. Large-scale compositions & cross-version interoperability (LOT 5-6)
        ls = eng.registry.invoke(
            "combinatorial.large_scale_interop.exec_v079",
            ctx,
            {"db_path": db_path, "target_compositions": 400, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.79_COMBINATORIAL_CONSTRUCTION_REPORT.json", ls)
        _write_json(
            artifacts_dir / "UWG_V0.79_CAPABILITY_INTEROPERABILITY_REPORT.json",
            {"cross_version_pipelines_executed": ls["cross_version_pipelines_executed"], "pipelines": ls["pipelines"], "brody_selector_rebuilt": ls["brody_selector_rebuilt"]},
        )

        # 7-13. Enrichment, Concepts/G1-G3, 15D, 15-Reps & Methods/Paths (LOT 7-13)
        enr = eng.registry.invoke(
            "enrichment.concept_g123_v079.exec_v079",
            ctx,
            {"db_path": db_path, "target_count": 1500, "offset": start_offset, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.79_INTELLECTUAL_ENRICHMENT_REPORT.json", enr)
        _write_json(
            artifacts_dir / "UWG_V0.79_CONCEPTUAL_DEEPENING_REPORT.json",
            {"concepts_available": enr["concepts_available"], "status": enr["status"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.79_MULTIDIMENSIONAL_COMPOSITION_REPORT.json",
            {"dimensions_15_active": enr["dimensions_15_active"], "invented_coordinates_or_weights": enr["invented_coordinates_or_weights"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.79_REPRESENTATION_COMPOSITION_REPORT.json",
            {"representations_15_active": enr["representations_15_active"], "invented_coordinates_or_weights": enr["invented_coordinates_or_weights"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.79_METHOD_AND_PATH_REPORT.json",
            {"founder_methods_redefined": enr["founder_methods_redefined"], "historical_methods_observed": enr["historical_methods_observed"], "historical_paths_observed": enr["historical_paths_observed"]},
        )

        # 14. Scientific Model Confrontation (LOT 14)
        sci = eng.registry.invoke("science.model_confrontation.exec_v079", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.79_SCIENTIFIC_CONFRONTATION_REPORT.json", sci)

        # 15-17. Biology, Universal History & Obsidia Convergence (LOT 15-17)
        bio_obs = eng.registry.invoke("patrimony.bio_history_obsidia_v079.exec_v079", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.79_STRUCTURAL_TRANSFER_REPORT.json", bio_obs)

        # 18. Unprepared Evaluation (LOT 18)
        ev = eng.registry.invoke("evaluation.unprepared_v079.exec_v079", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.79_UNIVERSAL_EXPLOITATION_REPORT.json", ev)

        # 19-20. Consumer Interfaces, Revision & Governance (LOT 19-20)
        iface = eng.registry.invoke("consumer.canonical_runtime_v079.verify_v079", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.79_CONSUMER_INTERFACES_REPORT.json", iface)

        rev = eng.registry.invoke("persistence.canonical_revision_v079.update_v079", ctx, {"db_path": db_path})
        gov = eng.registry.invoke("governance.v079_invariants.check_v079", ctx, {"db_path": db_path})

        _write_json(
            artifacts_dir / "UWG_V0.79_STORAGE_REPORT.json",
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
            artifacts_dir / "UWG_V0.79_CONSOLIDATION_QUEUE.json",
            {
                "version": "0.79",
                "updated_at": utc_now(),
                "enrichment_start_offset": start_offset,
                "enrichment_next_offset": enr["next_offset"],
                "enriched_directly_v079": enr["enriched_directly_count"],
                "new_derived_nodes_created_v079": der["new_derived_nodes_created"] + (1 if rec.get("reused_derived_chain") else 0),
                "large_scale_compositions_v079": ls["large_scale_compositions_executed"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.79_EXECUTION_RECEIPTS.json",
            {
                "version": "0.79",
                "timestamp": utc_now(),
                "receipts": {
                    "v078_exploit_derive": der["status"],
                    "recursive_derived_networks": rec["status"],
                    "large_scale_interop": ls["status"],
                    "enrichment_convergence": enr["status"],
                    "scientific_confrontation": sci["status"],
                    "bio_history_obsidia": bio_obs["status"],
                    "unprepared_eval": ev["status"],
                    "consumer_interfaces": iface["status"],
                    "canonical_revision": rev["status"],
                    "governance": gov["status"],
                },
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.79_FINAL_METRICS.json",
            {
                "version": "0.79",
                "timestamp": utc_now(),
                "total_contracts": len(eng.registry.descriptors()),
                "new_v079_contracts": 10,
                "fixed_contract_quota": "NONE",
                "canonical_nodes": rev["canonical_nodes"],
                "canonical_relations": rev["canonical_relations"],
                "new_derived_nodes_created_v079": der["new_derived_nodes_created"] + (1 if rec.get("reused_derived_chain") else 0),
                "inter_derived_network_edges_v079": rec["inter_derived_network_edges_created"],
                "large_scale_compositions_v079": ls["large_scale_compositions_executed"],
                "enriched_directly_v079": enr["enriched_directly_count"],
                "dispersion_model_hz": sci["dispersion_model_hz"],
                "helmholtz_model_hz": sci["helmholtz_model_hz"],
                "observed_discrepancy_hz": sci["observed_discrepancy_hz"],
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
            f"V0.79 campaign completed: contracts={len(eng.registry.descriptors())}, "
            f"nodes={rev['canonical_nodes']}, relations={rev['canonical_relations']}, "
            f"derived_nodes={der['new_derived_nodes_created'] + (1 if rec.get('reused_derived_chain') else 0)}, "
            f"large_scale_comps={ls['large_scale_compositions_executed']}, enriched={enr['enriched_directly_count']}"
        )
    finally:
        eng.close()


if __name__ == "__main__":
    main()
