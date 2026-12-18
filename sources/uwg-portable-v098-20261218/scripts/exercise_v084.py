"""Execute UWG V0.84 campaign directly on data/canonical/worldgraph.sqlite3."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.canonical_storage import resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    artifacts_dir = Path("artifacts/v0.84")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    db_path = str(resolve_canonical_db_path())

    conn = sqlite3.connect(db_path)
    try:
        nodes_before = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        rels_before = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    start_offset = 0
    v083_queue = Path("artifacts/v0.83/UWG_V0.83_CONSOLIDATION_QUEUE.json")
    if v083_queue.exists():
        try:
            qdata = json.loads(v083_queue.read_text(encoding="utf-8"))
            if qdata.get("enrichment_next_offset") is not None:
                start_offset = int(qdata["enrichment_next_offset"])
        except Exception:
            start_offset = 0

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v084-canonical-campaign")

        # 1. Multiscale Global<->Local Transformations (LOT 1)
        ms = eng.registry.invoke("multiscale.global_local_transform.exec_v084", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.84_MULTISCALE_CONVERGENCE_REPORT.json", ms)
        _write_json(artifacts_dir / "UWG_V0.84_GLOBAL_LOCAL_TRANSFORMATIONS_REPORT.json", {"transformations": ms["transformations"]})
        _write_json(artifacts_dir / "UWG_V0.84_FRACTAL_STRUCTURES_REPORT.json", {"hierarchy_assumed_fractal": ms["hierarchy_assumed_fractal"], "scales_supported": ms["scales_supported"]})

        # 2. Exploit V0.83 Components & 18 Bridges (LOT 2)
        ex = eng.registry.invoke("discovery.exploit_v083_components.exec_v084", ctx, {"db_path": db_path, "edge_limit": 600})
        _write_json(artifacts_dir / "UWG_V0.84_CONNECTED_COMPONENT_EXPLOITATION_REPORT.json", ex)
        _write_json(artifacts_dir / "UWG_V0.84_PROPERTY_MECHANISM_RELATIONS_REPORT.json", {"new_typed_projection": ex["new_typed_projection"]})

        # 3-4. Quotient Contraction & Spectral Point Cloud (LOT 3-4)
        qc = eng.registry.invoke("math.quotient_contraction_cloud.exec_v084", ctx, {"db_path": db_path, "edge_limit": 600})
        _write_json(artifacts_dir / "UWG_V0.84_MATHEMATICAL_TRANSFORMATIONS_REPORT.json", qc)
        _write_json(artifacts_dir / "UWG_V0.84_SPECTRAL_NETWORK_REPORT.json", qc["quotient_summary"])
        _write_json(artifacts_dir / "UWG_V0.84_MULTIDIMENSIONAL_POINT_CLOUD_REPORT.json", qc)

        # 5-7. Audit 16,500 Enrichments + Adaptive Enrichment (LOT 5-7)
        au = eng.registry.invoke(
            "enrichment.audit_16500_and_adapt.exec_v084",
            ctx,
            {"db_path": db_path, "scan_window": 4000, "offset": start_offset, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.84_INTELLECTUAL_ENRICHMENT_REPORT.json", au)

        # 8-11. 15D & Historical Methods (LOT 8-11)
        c15 = eng.registry.invoke("convergence.15d_methods_v084.exec_v084", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.84_CONCEPTUAL_DEEPENING_REPORT.json", c15)
        _write_json(artifacts_dir / "UWG_V0.84_MULTIDIMENSIONAL_COMPOSITION_REPORT.json", {"dimensions_15_active": c15["dimensions_15_active"], "dimensions_assumed_numeric_axes": c15["dimensions_assumed_numeric_axes"]})
        _write_json(artifacts_dir / "UWG_V0.84_REPRESENTATION_CONVERGENCE_REPORT.json", {"representations_15_active": c15["representations_15_active"]})
        _write_json(artifacts_dir / "UWG_V0.84_METHOD_AND_PATH_REPORT.json", {"historical_methods_observed": c15["historical_methods_observed"], "historical_paths_observed": c15["historical_paths_observed"]})
        _write_json(artifacts_dir / "UWG_V0.84_HISTORICAL_CAPABILITY_REUSE_REPORT.json", {"brody_rebuilt": c15["brody_rebuilt"]})

        # 12. Scientific Scaling Laws (LOT 12)
        sci = eng.registry.invoke("science.scaling_laws_and_models.exec_v084", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.84_MULTIDISCIPLINARY_SCIENCE_REPORT.json", sci)

        # 13-15. Multi-Scale Biology, Universal History & Obsidia Transfers (LOT 13-15)
        bho = eng.registry.invoke("patrimony.bio_history_obsidia_v084.exec_v084", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.84_BIOLOGICAL_MECHANISMS_REPORT.json", {"biological_nodes_observed": bho["biological_nodes_observed"], "biological_levels": bho["biological_levels"]})
        _write_json(artifacts_dir / "UWG_V0.84_UNIVERSAL_HISTORY_REPORT.json", {"universal_history_symbolic_nodes_observed": bho["universal_history_symbolic_nodes_observed"], "tree34_trees": bho["tree34_trees"], "seven_temporalities_preserved": bho["seven_temporalities_preserved"]})
        _write_json(artifacts_dir / "UWG_V0.84_STRUCTURAL_TRANSFER_REPORT.json", bho)

        # 16-18. Derived Multiscale Nodes, Recursive Propagation & Eval Capitalization (LOT 16-18)
        der = eng.registry.invoke("propagation.derived_multiscale_v084.exec_v084", ctx, {"db_path": db_path, "persist": True})
        _write_json(artifacts_dir / "UWG_V0.84_DERIVED_KNOWLEDGE_REPORT.json", der)
        _write_json(artifacts_dir / "UWG_V0.84_RECURSIVE_GENERATIONS_REPORT.json", der)
        _write_json(artifacts_dir / "UWG_V0.84_NETWORK_OF_NETWORKS_REPORT.json", {"multiscale_derived_edges_created": der["multiscale_derived_edges_created"]})
        _write_json(artifacts_dir / "UWG_V0.84_DIFFERENTIAL_PROPAGATION_REPORT.json", der)
        _write_json(artifacts_dir / "UWG_V0.84_UNIVERSAL_EXPLOITATION_REPORT.json", {"prior_evaluation_reports_capitalized": der["prior_evaluation_reports_capitalized"]})

        iface = eng.registry.invoke("consumer.canonical_runtime_v084.verify_v084", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.84_CONSUMER_INTERFACES_REPORT.json", iface)

        # 19-20. Revision Update & Governance (LOT 19-20)
        rev = eng.registry.invoke("persistence.canonical_revision_v084.update_v084", ctx, {"db_path": db_path})
        gov = eng.registry.invoke("governance.v084_invariants.check_v084", ctx, {"db_path": db_path})

        nodes_delta = rev["canonical_nodes"] - nodes_before
        rels_delta = rev["canonical_relations"] - rels_before

        _write_json(
            artifacts_dir / "UWG_V0.84_STORAGE_REPORT.json",
            {
                "status": "OK",
                "canonical_db_path": db_path,
                "per_version_sqlite_copies_in_artifacts": 0,
                "nodes_before": nodes_before,
                "nodes_after": rev["canonical_nodes"],
                "nodes_delta": nodes_delta,
                "relations_before": rels_before,
                "relations_after": rev["canonical_relations"],
                "relations_delta": rels_delta,
                "revision_file": rev["revision_file"],
                "manifest_file": rev["manifest_file"],
                "disk_free_gb": gov["disk_free_gb"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.84_CONSOLIDATION_QUEUE.json",
            {
                "version": "0.84",
                "updated_at": utc_now(),
                "enrichment_start_offset": start_offset,
                "enrichment_next_offset": au["next_offset"],
                "enriched_directly_v084": au["enriched_directly_v084"],
                "new_v084_derived_nodes_created": der["new_v084_derived_nodes_created"],
                "multiscale_derived_edges_created": der["multiscale_derived_edges_created"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.84_EXECUTION_RECEIPTS.json",
            {
                "version": "0.84",
                "timestamp": utc_now(),
                "receipts": {
                    "multiscale_global_local": ms["status"],
                    "exploit_v083_components": ex["status"],
                    "quotient_contraction_cloud": qc["status"],
                    "audit_16500_and_adapt": au["status"],
                    "convergence_15d_methods": c15["status"],
                    "scaling_laws_science": sci["status"],
                    "bio_history_obsidia": bho["status"],
                    "derived_multiscale_prop": der["status"],
                    "consumer_interfaces": iface["status"],
                    "canonical_revision": rev["status"],
                    "governance": gov["status"],
                },
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.84_FINAL_METRICS.json",
            {
                "version": "0.84",
                "timestamp": utc_now(),
                "total_contracts": len(eng.registry.descriptors()),
                "new_v084_contracts": 11,
                "fixed_contract_quota": "NONE",
                "fixed_enrichment_quota": "NONE",
                "canonical_nodes": rev["canonical_nodes"],
                "canonical_relations": rev["canonical_relations"],
                "sqlite_nodes_delta": nodes_delta,
                "sqlite_relations_delta": rels_delta,
                "v083_bridges_reused": ex["v083_cross_component_bridges_reused"],
                "quotient_domains_v084": qc["quotient_summary"]["quotient_nodes"],
                "quotient_lambda2_v084": qc["quotient_summary"]["lambda2"],
                "distinct_enriched_v080_to_v083": au["distinct_enriched_v080_to_v083"],
                "enriched_directly_v084": au["enriched_directly_v084"],
                "new_v084_derived_nodes_created": der["new_v084_derived_nodes_created"],
                "kleiber_1000kg_watts": sci["kleiber_allometry"]["b_1000kg_watts"],
                "cosmology_jeans_length_ly": sci["cosmology_jeans_instability"]["jeans_length_ly"],
                "repeated_p4_c4_nernst_reynolds_helmholtz": sci["repeated_p4_c4_nernst_reynolds_helmholtz"],
                "empirical_validation_claimed": sci["empirical_validation_claimed"],
                "kx108_authority_preserved": gov["kx108_authority_preserved"],
                "freeze": gov["freeze"],
                "release": gov["release"],
                "disk_free_gb": gov["disk_free_gb"],
                "per_version_sqlite_copies": 0,
            },
        )
        print(
            f"V0.84 campaign completed: contracts={len(eng.registry.descriptors())}, "
            f"nodes={rev['canonical_nodes']} (+{nodes_delta}), "
            f"relations={rev['canonical_relations']} (+{rels_delta}), "
            f"quotient_domains={qc['quotient_summary']['quotient_nodes']}, enriched={au['enriched_directly_v084']}"
        )
    finally:
        eng.close()


if __name__ == "__main__":
    main()
