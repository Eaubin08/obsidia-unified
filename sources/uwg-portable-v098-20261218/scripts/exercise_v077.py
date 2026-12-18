"""Execute UWG V0.77 campaign directly on data/canonical/worldgraph.sqlite3."""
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
    artifacts_dir = Path("artifacts/v0.77")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    db_path = str(resolve_canonical_db_path())

    # Resume enrichment cursor from V0.76 consolidation queue
    start_offset = 0
    v076_queue = Path("artifacts/v0.76/UWG_V0.76_CONSOLIDATION_QUEUE.json")
    if v076_queue.exists():
        try:
            qdata = json.loads(v076_queue.read_text(encoding="utf-8"))
            if qdata.get("enrichment_next_offset") is not None:
                start_offset = int(qdata["enrichment_next_offset"])
        except Exception:
            start_offset = 0

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v077-canonical-campaign")

        # 1. Semantic Specialization of V0.76 INTELLECTUAL_DOMAIN_BRIDGE edges (LOT 1)
        spec = eng.registry.invoke(
            "relation.semantic_specialize.exec_v077",
            ctx,
            {"db_path": db_path, "limit": 1568, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.77_SEMANTIC_RELATIONAL_SPECIALIZATION_REPORT.json", spec)

        # 2. Specialized Network Composition & Network-of-Networks (LOT 2)
        net = eng.registry.invoke(
            "relation.specialized_compose.exec_v077",
            ctx,
            {"db_path": db_path, "limit": 2000, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.77_NETWORK_COMPOSITION_REPORT.json", net)

        # 3. Cross-Version Interoperability Pipelines (LOT 3)
        interop_v076 = eng.registry.invoke("interoperability.capability_index.exec_v076", ctx, {"sample_limit": 200})
        pipelines = eng.registry.invoke("interoperability.cross_version_exec.v077", ctx, {"db_path": db_path})
        _write_json(
            artifacts_dir / "UWG_V0.77_CAPABILITY_INTEROPERABILITY_REPORT.json",
            {"compatibility_index": interop_v076, "executed_cross_version_pipelines": pipelines},
        )

        # 4. Direct Enrichment from persisted cursor (LOT 4)
        enrich = eng.registry.invoke(
            "enrichment.direct_patrimony.exec_v077",
            ctx,
            {"db_path": db_path, "target_count": 1500, "offset": start_offset, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.77_INTELLECTUAL_ENRICHMENT_REPORT.json", enrich)

        # 5-6. 15-Component Concepts & G1/G2/G3 Mechanisms (LOT 5-6)
        concept = eng.registry.invoke("concept.deep_g123_compose.exec_v077", ctx, {"db_path": db_path, "limit": 25})
        _write_json(artifacts_dir / "UWG_V0.77_CONCEPTUAL_DEEPENING_REPORT.json", concept)

        # 7-10. 15D Audit, 15 Representations & Authentic Methods/Paths (LOT 7-10)
        conv = eng.registry.invoke("convergence.four_forms_15d_reps.exec_v077", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.77_MULTIDIMENSIONAL_CONVERGENCE_REPORT.json", conv)
        _write_json(
            artifacts_dir / "UWG_V0.77_METHOD_AND_PATH_REPORT.json",
            {
                "status": "OK",
                "authentic_methods_catalog": conv["authentic_methods_catalog"],
                "founder_methods_redefined": conv["founder_methods_redefined"],
                "historical_methods_retrieved": conv["historical_methods_retrieved"],
                "historical_paths_retrieved": conv["historical_paths_retrieved"],
            },
        )

        # 11. Multidisciplinary Scientific Composition (LOT 11)
        sci = eng.registry.invoke("science.multidisciplinary_compose.exec_v077", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.77_SCIENTIFIC_COMPOSITION_REPORT.json", sci)
        _write_json(
            artifacts_dir / "UWG_V0.77_DERIVED_KNOWLEDGE_REPORT.json",
            {"scientific_composition_derived": sci, "specialized_network_derived": net},
        )

        # 12-14. Biology, Universal History, Tree34 & Obsidia Convergence (LOT 12-14)
        bio_obs = eng.registry.invoke("patrimony.bio_history_obsidia.exec_v077", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.77_STRUCTURAL_TRANSFER_REPORT.json", bio_obs)

        # 15. Recursive Multi-Generation Propagation (LOT 15)
        prop = eng.registry.invoke("propagation.recursive_ouroboros.exec_v077", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.77_DIFFERENTIAL_PROPAGATION_REPORT.json", prop)

        # 16. Unprepared Evaluation (Dev + V0.76 Frozen Held-Out) (LOT 16)
        ev = eng.registry.invoke("evaluation.unprepared_v077.exec_v077", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.77_UNIVERSAL_EXPLOITATION_REPORT.json", ev)

        _write_json(
            artifacts_dir / "UWG_V0.77_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
            {
                "status": "OK",
                "executed_pipelines_count": pipelines["executed_pipelines_count"],
                "executed_pipelines": pipelines["executed_pipelines"],
                "persisted_scientific_nodes_reused": sci["persisted_scientific_nodes_reused"],
            },
        )

        # 17-18. Consumer Interfaces, Revision Update & Governance (LOT 17-18)
        iface = eng.registry.invoke("consumer.canonical_runtime_v077.verify_v077", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.77_CONSUMER_INTERFACES_REPORT.json", iface)

        rev = eng.registry.invoke("persistence.canonical_revision_v077.update_v077", ctx, {"db_path": db_path})
        gov = eng.registry.invoke("governance.v077_invariants.check_v077", ctx, {"db_path": db_path})

        _write_json(
            artifacts_dir / "UWG_V0.77_STORAGE_REPORT.json",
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
            artifacts_dir / "UWG_V0.77_CONSOLIDATION_QUEUE.json",
            {
                "version": "0.77",
                "updated_at": utc_now(),
                "enrichment_start_offset": start_offset,
                "enrichment_next_offset": enrich["next_offset"],
                "enriched_directly_v077": enrich["enriched_directly_count"],
                "specialized_relations_created_v077": spec["specialized_relations_created"],
                "composed_relations_executed_v077": net["composed_relations_executed"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.77_EXECUTION_RECEIPTS.json",
            {
                "version": "0.77",
                "timestamp": utc_now(),
                "receipts": {
                    "semantic_specialization": spec["status"],
                    "network_composition": net["status"],
                    "cross_version_pipelines": pipelines["status"],
                    "direct_enrichment": enrich["status"],
                    "conceptual_g123": concept["status"],
                    "convergence_15d_reps": conv["status"],
                    "scientific_composition": sci["status"],
                    "bio_history_obsidia": bio_obs["status"],
                    "recursive_propagation": prop["status"],
                    "unprepared_eval": ev["status"],
                    "consumer_interfaces": iface["status"],
                    "canonical_revision": rev["status"],
                    "governance": gov["status"],
                },
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.77_FINAL_METRICS.json",
            {
                "version": "0.77",
                "timestamp": utc_now(),
                "total_contracts": len(eng.registry.descriptors()),
                "new_v077_contracts": 13,
                "fixed_contract_quota": "NONE",
                "canonical_nodes": rev["canonical_nodes"],
                "canonical_relations": rev["canonical_relations"],
                "specialized_relations_created_v077": spec["specialized_relations_created"],
                "composed_relations_executed_v077": net["composed_relations_executed"],
                "enriched_directly_v077": enrich["enriched_directly_count"],
                "executed_cross_version_pipelines_v077": pipelines["executed_pipelines_count"],
                "baseline_coupled_frequency_v076_hz": sci["baseline_coupled_frequency_v076_hz"],
                "inverse_residual_pa": sci["inverse_residual_pa"],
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
            f"V0.77 campaign completed: contracts={len(eng.registry.descriptors())}, "
            f"nodes={rev['canonical_nodes']}, relations={rev['canonical_relations']}, "
            f"specialized={spec['specialized_relations_created']}, composed={net['composed_relations_executed']}, "
            f"enriched={enrich['enriched_directly_count']}"
        )
    finally:
        eng.close()


if __name__ == "__main__":
    main()
