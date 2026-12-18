"""Execute UWG V0.85 campaign directly on data/canonical/worldgraph.sqlite3."""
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
    artifacts_dir = Path("artifacts/v0.85")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    db_path = str(resolve_canonical_db_path())

    conn = sqlite3.connect(db_path)
    try:
        nodes_before = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        rels_before = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    start_offset = 0
    v084_queue = Path("artifacts/v0.84/UWG_V0.84_CONSOLIDATION_QUEUE.json")
    if v084_queue.exists():
        try:
            qdata = json.loads(v084_queue.read_text(encoding="utf-8"))
            if qdata.get("enrichment_next_offset") is not None:
                start_offset = int(qdata["enrichment_next_offset"])
        except Exception:
            start_offset = 0

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v085-canonical-campaign")

        # 1. Mutual Representation Transformations (LOT 1)
        rep = eng.registry.invoke("representation.mutual_transform.exec_v085", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.85_MULTIREPRESENTATIONAL_CONSTRUCTION_REPORT.json", rep)
        _write_json(artifacts_dir / "UWG_V0.85_REPRESENTATION_TRANSFORMATIONS_REPORT.json", rep)

        # 2-3. Exploit 14 Quotient Domains & Point Clouds (LOT 2-3)
        qd = eng.registry.invoke("quotient.exploit_14_domains_cloud.exec_v085", ctx, {"db_path": db_path, "persist": True})
        _write_json(artifacts_dir / "UWG_V0.85_MULTISCALE_QUOTIENT_REPORT.json", qd)
        _write_json(artifacts_dir / "UWG_V0.85_POINT_CLOUD_EXPLOITATION_REPORT.json", {"invented_coordinates_or_weights": qd["invented_coordinates_or_weights"], "geometric_proximity_is_scientific_relation": qd["geometric_proximity_is_scientific_relation"]})

        # 4-5. Fractal/Recurrent & Cross-Version Interop (LOT 4-5)
        fi = eng.registry.invoke("fractal.recurrent_and_interop.exec_v085", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.85_FRACTAL_STRUCTURES_REPORT.json", fi)
        _write_json(artifacts_dir / "UWG_V0.85_HISTORICAL_CAPABILITY_REUSE_REPORT.json", {"cross_version_pipelines_executed": fi["cross_version_pipelines_executed"], "brody_rebuilt": fi["brody_rebuilt"]})

        # 6-7. Audit 20,500 Enrichments + Adaptive Enrichment + V0.85 Derived Nodes (LOT 6-7)
        au = eng.registry.invoke(
            "enrichment.audit_20500_and_derive.exec_v085",
            ctx,
            {"db_path": db_path, "scan_window": 4000, "offset": start_offset, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.85_INTELLECTUAL_ENRICHMENT_REPORT.json", au)
        _write_json(artifacts_dir / "UWG_V0.85_DERIVED_KNOWLEDGE_REPORT.json", {"new_v085_derived_nodes_created": au["new_v085_derived_nodes_created"]})

        # 8-11. 15D, Concepts & Methods (LOT 8-11)
        cm = eng.registry.invoke("convergence.15d_g123_methods_v085.exec_v085", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.85_CONCEPTUAL_DEEPENING_REPORT.json", cm)
        _write_json(artifacts_dir / "UWG_V0.85_MULTIDIMENSIONAL_COMPOSITION_REPORT.json", {"dimensions_15_active": cm["dimensions_15_active"]})
        _write_json(artifacts_dir / "UWG_V0.85_METHOD_AND_PATH_REPORT.json", {"historical_methods_observed": cm["historical_methods_observed"], "historical_paths_observed": cm["historical_paths_observed"]})

        # 12. Scale-Regime Sensitivity Science (LOT 12)
        sci = eng.registry.invoke("science.scale_regime_sensitivity.exec_v085", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.85_MULTIDISCIPLINARY_SCIENCE_REPORT.json", sci)

        # 13-15. Biology, Universal History & Multirep Network Composition (LOT 13-15)
        bhm = eng.registry.invoke("patrimony.bio_history_multirep_net.exec_v085", ctx, {"db_path": db_path, "persist": True})
        _write_json(artifacts_dir / "UWG_V0.85_BIOLOGICAL_MECHANISMS_REPORT.json", {"biological_nodes_observed": bhm["biological_nodes_observed"]})
        _write_json(artifacts_dir / "UWG_V0.85_UNIVERSAL_HISTORY_REPORT.json", {"universal_history_symbolic_nodes_observed": bhm["universal_history_symbolic_nodes_observed"], "tree34_trees": bhm["tree34_trees"], "seven_temporalities_preserved": bhm["seven_temporalities_preserved"]})
        _write_json(artifacts_dir / "UWG_V0.85_NETWORK_OF_NETWORKS_REPORT.json", {"multirep_network_edges_created": bhm["multirep_network_edges_created"]})
        _write_json(artifacts_dir / "UWG_V0.85_RECURSIVE_GENERATIONS_REPORT.json", {"multirep_network_edges_created": bhm["multirep_network_edges_created"]})

        # 16-18. Transfers, Differential Propagation & Eval Capitalization (LOT 16-18)
        tpe = eng.registry.invoke("transfer.obsidia_prop_eval_v085.exec_v085", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.85_STRUCTURAL_TRANSFER_REPORT.json", tpe)
        _write_json(artifacts_dir / "UWG_V0.85_DIFFERENTIAL_PROPAGATION_REPORT.json", tpe)
        _write_json(artifacts_dir / "UWG_V0.85_UNIVERSAL_EXPLOITATION_REPORT.json", {"prior_evaluation_reports_capitalized": tpe["prior_evaluation_reports_capitalized"]})

        iface = eng.registry.invoke("consumer.canonical_runtime_v085.verify_v085", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.85_CONSUMER_INTERFACES_REPORT.json", iface)

        # 20. Resilient Resumption Checkpoint, Revision Update & Governance (LOT 20)
        res = eng.registry.invoke(
            "resumption.checkpoint_state_v085.exec_v085",
            ctx,
            {
                "checkpoint_path": str(artifacts_dir / "UWG_V0.85_RESUMPTION_REPORT.json"),
                "completed_steps": ["representation", "quotient", "fractal", "enrichment", "science", "bio_history", "transfer", "interfaces"],
                "enrichment_cursor": au["next_offset"],
            },
        )

        rev = eng.registry.invoke("persistence.canonical_revision_v085.update_v085", ctx, {"db_path": db_path})
        gov = eng.registry.invoke("governance.v085_invariants.check_v085", ctx, {"db_path": db_path})

        nodes_delta = rev["canonical_nodes"] - nodes_before
        rels_delta = rev["canonical_relations"] - rels_before

        _write_json(
            artifacts_dir / "UWG_V0.85_STORAGE_REPORT.json",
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
            artifacts_dir / "UWG_V0.85_CONSOLIDATION_QUEUE.json",
            {
                "version": "0.85",
                "updated_at": utc_now(),
                "enrichment_start_offset": start_offset,
                "enrichment_next_offset": au["next_offset"],
                "enriched_directly_v085": au["enriched_directly_v085"],
                "new_v085_derived_nodes_created": au["new_v085_derived_nodes_created"],
                "cross_domain_subnetwork_bridges_v085": qd["cross_domain_subnetwork_bridges_created"],
                "multirep_network_edges_v085": bhm["multirep_network_edges_created"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.85_EXECUTION_RECEIPTS.json",
            {
                "version": "0.85",
                "timestamp": utc_now(),
                "receipts": {
                    "mutual_representation": rep["status"],
                    "quotient_14_domains": qd["status"],
                    "fractal_interop": fi["status"],
                    "audit_20500_derive": au["status"],
                    "15d_concepts_methods": cm["status"],
                    "scale_regime_sensitivity": sci["status"],
                    "bio_history_multirep": bhm["status"],
                    "transfer_prop_eval": tpe["status"],
                    "consumer_interfaces": iface["status"],
                    "resumption_checkpoint": res["status"],
                    "canonical_revision": rev["status"],
                    "governance": gov["status"],
                },
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.85_FINAL_METRICS.json",
            {
                "version": "0.85",
                "timestamp": utc_now(),
                "total_contracts": len(eng.registry.descriptors()),
                "new_v085_contracts": 12,
                "fixed_contract_quota": "NONE",
                "fixed_enrichment_quota": "NONE",
                "canonical_nodes": rev["canonical_nodes"],
                "canonical_relations": rev["canonical_relations"],
                "sqlite_nodes_delta": nodes_delta,
                "sqlite_relations_delta": rels_delta,
                "quotient_domains_observed": qd["quotient_domains_observed"],
                "cross_domain_subnetwork_bridges_v085": qd["cross_domain_subnetwork_bridges_created"],
                "multirep_network_edges_v085": bhm["multirep_network_edges_created"],
                "distinct_enriched_v080_to_v084": au["distinct_enriched_v080_to_v084"],
                "enriched_directly_v085": au["enriched_directly_v085"],
                "new_v085_derived_nodes_created": au["new_v085_derived_nodes_created"],
                "kleiber_inverse_recovered_mass_kg": sci["kleiber_inverse_recovered_mass_kg"],
                "empirical_validation_claimed": sci["empirical_validation_claimed"],
                "kx108_authority_preserved": gov["kx108_authority_preserved"],
                "freeze": gov["freeze"],
                "release": gov["release"],
                "disk_free_gb": gov["disk_free_gb"],
                "per_version_sqlite_copies": 0,
            },
        )
        print(
            f"V0.85 campaign completed: contracts={len(eng.registry.descriptors())}, "
            f"nodes={rev['canonical_nodes']} (+{nodes_delta}), "
            f"relations={rev['canonical_relations']} (+{rels_delta}), "
            f"enriched={au['enriched_directly_v085']}, dom_bridges={qd['cross_domain_subnetwork_bridges_created']}"
        )
    finally:
        eng.close()


if __name__ == "__main__":
    main()
