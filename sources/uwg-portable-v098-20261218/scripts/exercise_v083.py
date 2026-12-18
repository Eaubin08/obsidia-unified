"""Execute UWG V0.83 campaign directly on data/canonical/worldgraph.sqlite3."""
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
    artifacts_dir = Path("artifacts/v0.83")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    db_path = str(resolve_canonical_db_path())

    conn = sqlite3.connect(db_path)
    try:
        nodes_before = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        rels_before = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    start_offset = 0
    v082_queue = Path("artifacts/v0.82/UWG_V0.82_CONSOLIDATION_QUEUE.json")
    if v082_queue.exists():
        try:
            qdata = json.loads(v082_queue.read_text(encoding="utf-8"))
            if qdata.get("enrichment_next_offset") is not None:
                start_offset = int(qdata["enrichment_next_offset"])
        except Exception:
            start_offset = 0

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v083-canonical-campaign")

        # 1-2. Component Discovery & Cross-Component Knowledge Space Convergence (LOT 1-2)
        comp = eng.registry.invoke(
            "discovery.component_space_converge.exec_v083",
            ctx,
            {"db_path": db_path, "edge_limit": 800, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.83_STRUCTURAL_DISCOVERY_REPORT.json", comp)
        _write_json(artifacts_dir / "UWG_V0.83_CONNECTED_COMPONENTS_REPORT.json", comp)
        _write_json(
            artifacts_dir / "UWG_V0.83_KNOWLEDGE_SPACE_CONVERGENCE_REPORT.json",
            {"complete_chain_example": comp["complete_chain_example"], "justified_cross_component_bridges_created": comp["justified_cross_component_bridges_created"]},
        )

        # 3-4. Mathematical Transformations & Spectral Point Cloud (LOT 3-4)
        pc = eng.registry.invoke("math.transformations_point_cloud.exec_v083", ctx, {"db_path": db_path, "edge_limit": 600})
        _write_json(artifacts_dir / "UWG_V0.83_MATHEMATICAL_TRANSFORMATIONS_REPORT.json", pc)
        _write_json(artifacts_dir / "UWG_V0.83_SPECTRAL_NETWORK_REPORT.json", {"algebraic_connectivity_lambda2": pc["algebraic_connectivity_lambda2"], "subgraph_nodes": pc["subgraph_nodes"]})
        _write_json(artifacts_dir / "UWG_V0.83_MULTIDIMENSIONAL_POINT_CLOUD_REPORT.json", pc)
        _write_json(artifacts_dir / "UWG_V0.83_PROPERTY_MECHANISM_RELATIONS_REPORT.json", {"justified_cross_component_bridges_created": comp["justified_cross_component_bridges_created"]})

        # 5. Exploit 12,500 Recent Enrichments + Adaptive Enrichment (LOT 5)
        enr = eng.registry.invoke(
            "enrichment.exploit_12500_and_adapt.exec_v083",
            ctx,
            {"db_path": db_path, "scan_window": 4000, "offset": start_offset, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.83_INTELLECTUAL_ENRICHMENT_REPORT.json", enr)

        # 6-13. Networks, Derived Nodes, 15D & Methods (LOT 6-13)
        net = eng.registry.invoke("network.derived_15d_v083.exec_v083", ctx, {"db_path": db_path, "persist": True})
        _write_json(artifacts_dir / "UWG_V0.83_NETWORK_OF_NETWORKS_REPORT.json", net)
        _write_json(artifacts_dir / "UWG_V0.83_RECURSIVE_GENERATIONS_REPORT.json", net)
        _write_json(
            artifacts_dir / "UWG_V0.83_DERIVED_KNOWLEDGE_REPORT.json",
            {"derived_nodes_reused": net["derived_nodes_reused"], "new_v083_derived_nodes_created": net["new_v083_derived_nodes_created"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.83_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
            {"cross_version_pipelines_executed": net["cross_version_pipelines_executed"], "brody_rebuilt": net["brody_rebuilt"]},
        )
        _write_json(artifacts_dir / "UWG_V0.83_CONCEPTUAL_DEEPENING_REPORT.json", {"status": "OK", "brody_rebuilt": net["brody_rebuilt"]})
        _write_json(
            artifacts_dir / "UWG_V0.83_MULTIDIMENSIONAL_COMPOSITION_REPORT.json",
            {"dimensions_15_active": net["dimensions_15_active"], "dimensions_assumed_vector_axes": net["dimensions_assumed_vector_axes"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.83_REPRESENTATION_CONVERGENCE_REPORT.json",
            {"representations_15_active": net["representations_15_active"], "invented_coordinates_or_weights": pc["invented_coordinates_or_weights"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.83_METHOD_AND_PATH_REPORT.json",
            {"historical_methods_observed": net["historical_methods_observed"], "historical_paths_observed": net["historical_paths_observed"]},
        )

        # 14. Transferable Science & Entropy Distinction (LOT 14)
        sci = eng.registry.invoke("science.transferable_structures.exec_v083", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.83_MULTIDISCIPLINARY_SCIENCE_REPORT.json", sci)

        # 15-17. Biology, Universal History & Obsidia Transfers (LOT 15-17)
        bho = eng.registry.invoke("patrimony.bio_history_obsidia_v083.exec_v083", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.83_BIOLOGICAL_MECHANISMS_REPORT.json", {"biological_nodes_observed": bho["biological_nodes_observed"]})
        _write_json(
            artifacts_dir / "UWG_V0.83_UNIVERSAL_HISTORY_REPORT.json",
            {"universal_history_symbolic_nodes_observed": bho["universal_history_symbolic_nodes_observed"], "tree34_trees": bho["tree34_trees"], "seven_temporalities_preserved": bho["seven_temporalities_preserved"]},
        )
        _write_json(artifacts_dir / "UWG_V0.83_STRUCTURAL_TRANSFER_REPORT.json", bho)

        # 18-19. Differential Propagation, Eval Capitalization & Consumer Interfaces (LOT 18-19)
        dpe = eng.registry.invoke("propagation.recursive_eval_v083.exec_v083", ctx, {"db_path": db_path, "budget": 250})
        _write_json(artifacts_dir / "UWG_V0.83_DIFFERENTIAL_PROPAGATION_REPORT.json", dpe)
        _write_json(artifacts_dir / "UWG_V0.83_UNIVERSAL_EXPLOITATION_REPORT.json", dpe)

        iface = eng.registry.invoke("consumer.canonical_runtime_v083.verify_v083", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.83_CONSUMER_INTERFACES_REPORT.json", iface)

        # 20. Revision Update & Governance (LOT 20)
        rev = eng.registry.invoke("persistence.canonical_revision_v083.update_v083", ctx, {"db_path": db_path})
        gov = eng.registry.invoke("governance.v083_invariants.check_v083", ctx, {"db_path": db_path})

        nodes_delta = rev["canonical_nodes"] - nodes_before
        rels_delta = rev["canonical_relations"] - rels_before

        _write_json(
            artifacts_dir / "UWG_V0.83_STORAGE_REPORT.json",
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
            artifacts_dir / "UWG_V0.83_CONSOLIDATION_QUEUE.json",
            {
                "version": "0.83",
                "updated_at": utc_now(),
                "enrichment_start_offset": start_offset,
                "enrichment_next_offset": enr["next_offset"],
                "enriched_directly_v083": enr["enriched_directly_v083"],
                "justified_cross_component_bridges_v083": comp["justified_cross_component_bridges_created"],
                "knowledge_space_network_edges_v083": net["knowledge_space_network_edges_created"],
                "new_v083_derived_nodes_created": net["new_v083_derived_nodes_created"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.83_EXECUTION_RECEIPTS.json",
            {
                "version": "0.83",
                "timestamp": utc_now(),
                "receipts": {
                    "component_space_converge": comp["status"],
                    "math_transformations_point_cloud": pc["status"],
                    "exploit_12500_and_adapt": enr["status"],
                    "networks_derived_15d": net["status"],
                    "transferable_science": sci["status"],
                    "bio_history_obsidia": bho["status"],
                    "recursive_eval": dpe["status"],
                    "consumer_interfaces": iface["status"],
                    "canonical_revision": rev["status"],
                    "governance": gov["status"],
                },
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.83_FINAL_METRICS.json",
            {
                "version": "0.83",
                "timestamp": utc_now(),
                "total_contracts": len(eng.registry.descriptors()),
                "new_v083_contracts": 10,
                "fixed_contract_quota": "NONE",
                "fixed_enrichment_quota": "NONE",
                "canonical_nodes": rev["canonical_nodes"],
                "canonical_relations": rev["canonical_relations"],
                "sqlite_nodes_delta": nodes_delta,
                "sqlite_relations_delta": rels_delta,
                "connected_components_v083": comp["connected_components_count"],
                "justified_cross_component_bridges_v083": comp["justified_cross_component_bridges_created"],
                "unconfirmed_candidates_rejected_v083": comp["unconfirmed_candidates_rejected"],
                "artificial_connectivity_maximization": comp["artificial_connectivity_maximization"],
                "point_cloud_lambda2_v083": pc["algebraic_connectivity_lambda2"],
                "distinct_enriched_v080_to_v082": enr["distinct_enriched_v080_to_v082"],
                "enriched_directly_v083": enr["enriched_directly_v083"],
                "knowledge_space_network_edges_v083": net["knowledge_space_network_edges_created"],
                "new_v083_derived_nodes_created": net["new_v083_derived_nodes_created"],
                "p4_degree_distribution_entropy_bits": sci["p4_degree_distribution_entropy_bits"],
                "p4_degree_weighted_vertex_entropy_bits": sci["p4_degree_weighted_vertex_entropy_bits"],
                "empirical_validation_claimed": sci["empirical_validation_claimed"],
                "kx108_authority_preserved": gov["kx108_authority_preserved"],
                "freeze": gov["freeze"],
                "release": gov["release"],
                "disk_free_gb": gov["disk_free_gb"],
                "per_version_sqlite_copies": 0,
            },
        )
        print(
            f"V0.83 campaign completed: contracts={len(eng.registry.descriptors())}, "
            f"nodes={rev['canonical_nodes']} (+{nodes_delta}), "
            f"relations={rev['canonical_relations']} (+{rels_delta}), "
            f"components={comp['connected_components_count']}, "
            f"xcomp_bridges={comp['justified_cross_component_bridges_created']}, enriched={enr['enriched_directly_v083']}"
        )
    finally:
        eng.close()


if __name__ == "__main__":
    main()
