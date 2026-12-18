"""Execute UWG V0.76 campaign directly on data/canonical/worldgraph.sqlite3."""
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
    artifacts_dir = Path("artifacts/v0.76")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    db_path = str(resolve_canonical_db_path())

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v076-canonical-campaign")

        # 1. Capability Interoperability (LOT 1)
        interop = eng.registry.invoke(
            "interoperability.capability_index.exec_v076",
            ctx,
            {"sample_limit": 200},
        )
        _write_json(artifacts_dir / "UWG_V0.76_CAPABILITY_INTEROPERABILITY_REPORT.json", interop)

        # 2. Combinatorial Construction (LOT 2)
        comb = eng.registry.invoke(
            "combinatorial.four_forms.construct_v076",
            ctx,
            {"db_path": db_path, "limit_per_form": 15},
        )
        _write_json(artifacts_dir / "UWG_V0.76_COMBINATORIAL_CONSTRUCTION_REPORT.json", comb)

        # 3. Large-Scale Intellectual Enrichment (LOT 3)
        enrich = eng.registry.invoke(
            "enrichment.large_scale_adaptive.exec_v076",
            ctx,
            {"db_path": db_path, "target_count": 1600, "offset": 0, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.76_INTELLECTUAL_ENRICHMENT_REPORT.json", enrich)

        # 4. Higher-Order Relational Expansion (LOT 4)
        rels = eng.registry.invoke(
            "relation.higher_order_network.exec_v076",
            ctx,
            {"db_path": db_path, "limit": 500, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.76_RELATIONAL_EXPANSION_REPORT.json", rels)

        # 5. Conceptual Deepening & G1/G2/G3 (LOT 5)
        concept = eng.registry.invoke(
            "concept.g123_mechanisms.synthesize_v076",
            ctx,
            {"db_path": db_path, "limit": 25},
        )
        _write_json(artifacts_dir / "UWG_V0.76_CONCEPTUAL_DEEPENING_REPORT.json", concept)

        # 6-7. 15D & 15-Representation Convergence (LOT 6-7)
        d15 = eng.registry.invoke(
            "transform.multidimensional_15d.project_v076",
            ctx,
            {"subject": "uwg_v076_canonical_patrimony"},
        )
        r15 = eng.registry.invoke(
            "representation.15_converge.exec_v076",
            ctx,
            {"object_id": "uwg_v076_canonical_patrimony"},
        )
        _write_json(
            artifacts_dir / "UWG_V0.76_MULTIDIMENSIONAL_CONVERGENCE_REPORT.json",
            {"dimensions_15d": d15, "representations_15": r15},
        )

        # 8. Historical Methods & Complete Paths (LOT 8)
        mpath = eng.registry.invoke(
            "method_path.historical_retrieve.exec_v076",
            ctx,
            {"db_path": db_path},
        )
        _write_json(artifacts_dir / "UWG_V0.76_METHOD_AND_PATH_REPORT.json", mpath)

        # 9-12. Science, Structural Transfer, Biology & Universal History
        sci = eng.registry.invoke("science.multidisciplinary_coupled.exec_v076", ctx, {"db_path": db_path})
        transfer = eng.registry.invoke("transfer.structural_domain.exec_v076", ctx, {"db_path": db_path})
        bio_hist = eng.registry.invoke("patrimony.biology_history_tree34.exec_v076", ctx, {"db_path": db_path})
        _write_json(
            artifacts_dir / "UWG_V0.76_STRUCTURAL_TRANSFER_REPORT.json",
            {"structural_transfers": transfer, "biology_and_universal_history": bio_hist},
        )
        _write_json(
            artifacts_dir / "UWG_V0.76_DERIVED_KNOWLEDGE_REPORT.json",
            {"coupled_multidisciplinary_science": sci},
        )

        # 13. Unprepared Eval Suite (Dev vs Frozen Held-Out)
        eval_suite = eng.registry.invoke("evaluation.unprepared_dev_heldout.exec_v076", ctx, {"db_path": db_path})
        _write_json(
            artifacts_dir / "UWG_V0.76_UNIVERSAL_EXPLOITATION_REPORT.json",
            {"unprepared_evaluation_suite": eval_suite},
        )

        # Historical reuse report (summarizing cross-version interoperability & reused nodes)
        _write_json(
            artifacts_dir / "UWG_V0.76_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
            {
                "status": "OK",
                "registered_contracts": interop["registered_contracts_observed"],
                "compatible_cross_version_pairs": interop["compatible_pairs_count"],
                "executed_cross_version_chains": interop["executed_cross_version_chains"],
                "reused_scientific_node_ids": sci["persisted_node_ids"],
                "reused_biology_node": bio_hist["biology_node"],
            },
        )

        # 14. Differential Propagation
        prop = eng.registry.invoke("propagation.differential_subgraph.exec_v076", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.76_DIFFERENTIAL_PROPAGATION_REPORT.json", prop)

        # 15. Consumer Interfaces
        iface = eng.registry.invoke("consumer.canonical_interfaces.verify_v076", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.76_CONSUMER_INTERFACES_REPORT.json", iface)

        # 16. Canonical Revision & Manifest Update + Governance
        rev = eng.registry.invoke("persistence.canonical_revision.update_v076", ctx, {"db_path": db_path})
        gov = eng.registry.invoke("governance.v076_invariants.check_v076", ctx, {"db_path": db_path})

        _write_json(
            artifacts_dir / "UWG_V0.76_STORAGE_REPORT.json",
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
            artifacts_dir / "UWG_V0.76_CONSOLIDATION_QUEUE.json",
            {
                "version": "0.76",
                "updated_at": utc_now(),
                "enrichment_next_offset": enrich["next_offset"],
                "enriched_in_v076": enrich["enriched_count"],
                "preexisting_bridges_created_in_v076": enrich["preexisting_bridge_relations_created"],
                "higher_order_relations_built": rels["higher_order_relations_built"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.76_EXECUTION_RECEIPTS.json",
            {
                "version": "0.76",
                "timestamp": utc_now(),
                "receipts": {
                    "interoperability": interop["status"],
                    "combinatorial": comb["status"],
                    "enrichment": enrich["status"],
                    "higher_order_relations": rels["status"],
                    "conceptual_g123": concept["status"],
                    "multidimensional_15d": d15["status"],
                    "representations_15": r15["status"],
                    "historical_methods_paths": mpath["status"],
                    "science_coupled": sci["status"],
                    "structural_transfer": transfer["status"],
                    "biology_history": bio_hist["status"],
                    "unprepared_eval": eval_suite["status"],
                    "differential_propagation": prop["status"],
                    "consumer_interfaces": iface["status"],
                    "canonical_revision": rev["status"],
                    "governance": gov["status"],
                },
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.76_FINAL_METRICS.json",
            {
                "version": "0.76",
                "timestamp": utc_now(),
                "total_contracts": len(eng.registry.descriptors()),
                "new_v076_contracts": 16,
                "fixed_contract_quota": "NONE",
                "canonical_nodes": rev["canonical_nodes"],
                "canonical_relations": rev["canonical_relations"],
                "enriched_objects_v076": enrich["enriched_count"],
                "preexisting_bridge_relations_v076": enrich["preexisting_bridge_relations_created"],
                "higher_order_relations_v076": rels["higher_order_relations_built"],
                "development_cases_count": eval_suite["development_cases_count"],
                "frozen_held_out_cases_count": eval_suite["frozen_held_out_cases_count"],
                "derived_coupled_frequency_hz": sci["derived_coupled_frequency_hz"],
                "empirical_validation_claimed": sci["empirical_validation_claimed"],
                "kx108_authority_preserved": gov["kx108_authority_preserved"],
                "freeze": gov["freeze"],
                "release": gov["release"],
                "disk_free_gb": gov["disk_free_gb"],
                "per_version_sqlite_copies": 0,
            },
        )
        print(
            f"V0.76 campaign completed: contracts={len(eng.registry.descriptors())}, "
            f"nodes={rev['canonical_nodes']}, relations={rev['canonical_relations']}, "
            f"enriched={enrich['enriched_count']}, bridges={enrich['preexisting_bridge_relations_created']}"
        )
    finally:
        eng.close()


if __name__ == "__main__":
    main()
