"""Execute UWG V0.80 campaign directly on data/canonical/worldgraph.sqlite3."""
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
    artifacts_dir = Path("artifacts/v0.80")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    db_path = str(resolve_canonical_db_path())

    conn = sqlite3.connect(db_path)
    try:
        nodes_before = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        rels_before = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    start_offset = 0
    v079_queue = Path("artifacts/v0.79/UWG_V0.79_CONSOLIDATION_QUEUE.json")
    if v079_queue.exists():
        try:
            qdata = json.loads(v079_queue.read_text(encoding="utf-8"))
            if qdata.get("enrichment_next_offset") is not None:
                start_offset = int(qdata["enrichment_next_offset"])
        except Exception:
            start_offset = 0

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v080-canonical-campaign")

        # 1. Integral Historical Convergence (LOT 1)
        ih = eng.registry.invoke("convergence.integral_historical.exec_v080", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.80_INTEGRAL_CONVERGENCE_REPORT.json", ih)

        # 2. Diverse Cross-Version Capability Exploitation (LOT 2)
        cap = eng.registry.invoke("interoperability.diverse_capabilities.exec_v080", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.80_HISTORICAL_CAPABILITY_REUSE_REPORT.json", cap)

        # 3. Derived Knowledge Reuse & Expansion (LOT 3)
        der = eng.registry.invoke("derived.reuse_and_expand.exec_v080", ctx, {"db_path": db_path, "persist": True})
        _write_json(artifacts_dir / "UWG_V0.80_DERIVED_KNOWLEDGE_REPORT.json", der)

        # 4. Higher-Order Network Expansion (LOT 4)
        net = eng.registry.invoke("network.higher_order_expand.exec_v080", ctx, {"db_path": db_path, "limit": 500, "persist": True})
        _write_json(artifacts_dir / "UWG_V0.80_RELATIONAL_EXPANSION_REPORT.json", net)
        _write_json(artifacts_dir / "UWG_V0.80_RECURSIVE_GENERATIONS_REPORT.json", net)

        # 5. Adaptive Dynamic Enrichment (LOT 5 - no fixed quota)
        enr = eng.registry.invoke(
            "enrichment.adaptive_dynamic.exec_v080",
            ctx,
            {"db_path": db_path, "scan_window": 4500, "offset": start_offset, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.80_INTELLECTUAL_ENRICHMENT_REPORT.json", enr)

        # 6-10. Concepts, G1/G2/G3, 15D, 15-Reps & Historical Methods/Paths (LOT 6-10)
        crm = eng.registry.invoke("convergence.concepts_g123_15d_reps_methods.exec_v080", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.80_CONCEPTUAL_DEEPENING_REPORT.json", crm)
        _write_json(
            artifacts_dir / "UWG_V0.80_MULTIDIMENSIONAL_COMPOSITION_REPORT.json",
            {"dimensions_15_active": crm["dimensions_15_active"], "invented_coordinates_or_weights": crm["invented_coordinates_or_weights"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.80_REPRESENTATION_CONVERGENCE_REPORT.json",
            {"representations_15_active": crm["representations_15_active"], "invented_coordinates_or_weights": crm["invented_coordinates_or_weights"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.80_METHOD_AND_PATH_REPORT.json",
            {
                "founder_methods_redefined": crm["founder_methods_redefined"],
                "historical_methods_observed": crm["historical_methods_observed"],
                "historical_paths_observed": crm["historical_paths_observed"],
            },
        )

        # 11. Diversified Science (LOT 11)
        sci = eng.registry.invoke("science.diversified_multiphysics.exec_v080", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.80_MULTIDISCIPLINARY_SCIENCE_REPORT.json", sci)

        # 12-14. Biology, Universal History & Structural Transfers (LOT 12-14)
        bht = eng.registry.invoke("patrimony.bio_history_transfer.exec_v080", ctx, {"db_path": db_path})
        _write_json(
            artifacts_dir / "UWG_V0.80_BIOLOGICAL_MECHANISMS_REPORT.json",
            {"biological_nodes_observed": bht["biological_nodes_observed"], "status": bht["status"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.80_UNIVERSAL_HISTORY_REPORT.json",
            {
                "universal_history_symbolic_nodes_observed": bht["universal_history_symbolic_nodes_observed"],
                "tree34_trees": bht["tree34_trees"],
                "tree34_categories": bht["tree34_categories"],
                "seven_temporalities_preserved": bht["seven_temporalities_preserved"],
            },
        )
        _write_json(artifacts_dir / "UWG_V0.80_STRUCTURAL_TRANSFER_REPORT.json", bht)

        # 15. Differential Propagation (LOT 15)
        prop = eng.registry.invoke("propagation.recursive_differential_v080.exec_v080", ctx, {"db_path": db_path, "budget": 250})
        _write_json(artifacts_dir / "UWG_V0.80_DIFFERENTIAL_PROPAGATION_REPORT.json", prop)

        # 16. Capitalize Prior Evaluations (LOT 16)
        ev = eng.registry.invoke("exploitation.capitalize_eval_v080.exec_v080", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.80_UNIVERSAL_EXPLOITATION_REPORT.json", ev)

        # 17-18. Consumer Interfaces, Revision & Governance (LOT 17-18)
        iface = eng.registry.invoke("consumer.canonical_runtime_v080.verify_v080", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.80_CONSUMER_INTERFACES_REPORT.json", iface)

        rev = eng.registry.invoke("persistence.canonical_revision_v080.update_v080", ctx, {"db_path": db_path})
        gov = eng.registry.invoke("governance.v080_invariants.check_v080", ctx, {"db_path": db_path})

        nodes_delta = rev["canonical_nodes"] - nodes_before
        rels_delta = rev["canonical_relations"] - rels_before

        _write_json(
            artifacts_dir / "UWG_V0.80_STORAGE_REPORT.json",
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
            artifacts_dir / "UWG_V0.80_CONSOLIDATION_QUEUE.json",
            {
                "version": "0.80",
                "updated_at": utc_now(),
                "enrichment_start_offset": start_offset,
                "enrichment_next_offset": enr["next_offset"],
                "enriched_directly_v080": enr["enriched_directly_count"],
                "new_derived_nodes_created_v080": der["new_derived_nodes_created"],
                "network_of_networks_edges_v080": net["network_of_networks_edges_created"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.80_EXECUTION_RECEIPTS.json",
            {
                "version": "0.80",
                "timestamp": utc_now(),
                "receipts": {
                    "integral_historical": ih["status"],
                    "diverse_capabilities": cap["status"],
                    "derived_reuse_expand": der["status"],
                    "higher_order_expand": net["status"],
                    "adaptive_enrichment": enr["status"],
                    "concepts_15d_reps_methods": crm["status"],
                    "diversified_science": sci["status"],
                    "bio_history_transfer": bht["status"],
                    "differential_propagation": prop["status"],
                    "capitalize_eval": ev["status"],
                    "consumer_interfaces": iface["status"],
                    "canonical_revision": rev["status"],
                    "governance": gov["status"],
                },
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.80_FINAL_METRICS.json",
            {
                "version": "0.80",
                "timestamp": utc_now(),
                "total_contracts": len(eng.registry.descriptors()),
                "new_v080_contracts": 13,
                "fixed_contract_quota": "NONE",
                "fixed_enrichment_quota": "NONE",
                "canonical_nodes": rev["canonical_nodes"],
                "canonical_relations": rev["canonical_relations"],
                "sqlite_nodes_delta": nodes_delta,
                "sqlite_relations_delta": rels_delta,
                "new_derived_nodes_created_v080": der["new_derived_nodes_created"],
                "network_of_networks_edges_v080": net["network_of_networks_edges_created"],
                "enriched_directly_v080": enr["enriched_directly_count"],
                "executed_cross_version_chains_v080": cap["executed_cross_version_chains"],
                "repeated_152_vs_154_hz": sci["repeated_152_vs_154_hz"],
                "thermochemistry_delta_g_j_mol": sci["thermochemistry"]["delta_g_j_mol"],
                "hydraulics_reynolds_number": sci["hydraulics"]["reynolds_number"],
                "empirical_validation_claimed": sci["empirical_validation_claimed"],
                "prior_evaluation_reports_capitalized": ev["prior_evaluation_reports_capitalized"],
                "kx108_authority_preserved": gov["kx108_authority_preserved"],
                "freeze": gov["freeze"],
                "release": gov["release"],
                "disk_free_gb": gov["disk_free_gb"],
                "per_version_sqlite_copies": 0,
            },
        )
        print(
            f"V0.80 campaign completed: contracts={len(eng.registry.descriptors())}, "
            f"nodes={rev['canonical_nodes']} (+{nodes_delta}), "
            f"relations={rev['canonical_relations']} (+{rels_delta}), "
            f"enriched={enr['enriched_directly_count']}, net_edges={net['network_of_networks_edges_created']}"
        )
    finally:
        eng.close()


if __name__ == "__main__":
    main()
