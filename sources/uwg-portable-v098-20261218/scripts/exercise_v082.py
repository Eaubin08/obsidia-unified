"""Execute UWG V0.82 campaign directly on data/canonical/worldgraph.sqlite3."""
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
    artifacts_dir = Path("artifacts/v0.82")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    db_path = str(resolve_canonical_db_path())

    conn = sqlite3.connect(db_path)
    try:
        nodes_before = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        rels_before = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    start_offset = 0
    v081_queue = Path("artifacts/v0.81/UWG_V0.81_CONSOLIDATION_QUEUE.json")
    if v081_queue.exists():
        try:
            qdata = json.loads(v081_queue.read_text(encoding="utf-8"))
            if qdata.get("enrichment_next_offset") is not None:
                start_offset = int(qdata["enrichment_next_offset"])
        except Exception:
            start_offset = 0

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v082-canonical-campaign")

        # 1-2. Controlled Sparse Graph Projections & Spectral Exploitation (LOT 1-2)
        sp = eng.registry.invoke(
            "math.graph_projection_spectral.exec_v082",
            ctx,
            {"db_path": db_path, "edge_limit": 800},
        )
        _write_json(artifacts_dir / "UWG_V0.82_MATHEMATICAL_STRUCTURES_REPORT.json", sp)
        _write_json(artifacts_dir / "UWG_V0.82_SPECTRAL_NETWORK_REPORT.json", sp["spectral_metrics"])
        _write_json(artifacts_dir / "UWG_V0.82_GRAPH_PROJECTION_REPORT.json", sp["projection_spec"])

        # 3. Internal Structural Relations (LOT 3)
        ir = eng.registry.invoke("structural.internal_relations_v082.exec_v082", ctx, {"db_path": db_path, "persist": True})
        _write_json(artifacts_dir / "UWG_V0.82_STRUCTURAL_EXPANSION_REPORT.json", ir)
        _write_json(artifacts_dir / "UWG_V0.82_PROPERTY_MECHANISM_RELATIONS_REPORT.json", ir)

        # 4. Audit V0.80/V0.81 Enrichments + Adaptive Enrichment (LOT 4)
        au = eng.registry.invoke(
            "enrichment.audit_v080_v081_and_adapt.exec_v082",
            ctx,
            {"db_path": db_path, "scan_window": 4000, "offset": start_offset, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.82_INTELLECTUAL_ENRICHMENT_REPORT.json", au)

        # 5-7. Recursive Networks, Cross-Version Pipelines & V0.82 Derived Nodes (LOT 5-7)
        net = eng.registry.invoke("network.recursive_derived_v082.exec_v082", ctx, {"db_path": db_path, "persist": True})
        _write_json(artifacts_dir / "UWG_V0.82_NETWORK_OF_NETWORKS_REPORT.json", net)
        _write_json(artifacts_dir / "UWG_V0.82_RECURSIVE_GENERATIONS_REPORT.json", net)
        _write_json(
            artifacts_dir / "UWG_V0.82_DERIVED_KNOWLEDGE_REPORT.json",
            {"derived_nodes_reused": net["derived_nodes_reused"], "new_v082_derived_nodes_created": net["new_v082_derived_nodes_created"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.82_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
            {"cross_version_pipelines_executed": net["cross_version_pipelines_executed"], "brody_rebuilt": net["brody_rebuilt"]},
        )

        # 8-13. Concepts, 15D, 15-Reps & Historical Methods (LOT 8-13)
        ccm = eng.registry.invoke("convergence.concepts_15d_reps_methods_v082.exec_v082", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.82_CONCEPTUAL_DEEPENING_REPORT.json", ccm)
        _write_json(
            artifacts_dir / "UWG_V0.82_MULTIDIMENSIONAL_COMPOSITION_REPORT.json",
            {"dimensions_15_active": ccm["dimensions_15_active"], "invented_coordinates_or_weights": ccm["invented_coordinates_or_weights"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.82_REPRESENTATION_CONVERGENCE_REPORT.json",
            {"representations_15_active": ccm["representations_15_active"], "invented_coordinates_or_weights": ccm["invented_coordinates_or_weights"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.82_METHOD_AND_PATH_REPORT.json",
            {
                "founder_methods_redefined": ccm["founder_methods_redefined"],
                "historical_methods_observed": ccm["historical_methods_observed"],
                "historical_paths_observed": ccm["historical_paths_observed"],
            },
        )

        # 14. Mathematical Science & Sensitivity (LOT 14)
        sci = eng.registry.invoke("science.electro_spectral_systems.exec_v082", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.82_MULTIDISCIPLINARY_SCIENCE_REPORT.json", sci)

        # 15-17. Biology, Universal History & Obsidia Transfers (LOT 15-17)
        bho = eng.registry.invoke("patrimony.bio_history_obsidia_v082.exec_v082", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.82_BIOLOGICAL_MECHANISMS_REPORT.json", {"biological_nodes_observed": bho["biological_nodes_observed"]})
        _write_json(
            artifacts_dir / "UWG_V0.82_UNIVERSAL_HISTORY_REPORT.json",
            {"universal_history_symbolic_nodes_observed": bho["universal_history_symbolic_nodes_observed"], "tree34_trees": bho["tree34_trees"], "seven_temporalities_preserved": bho["seven_temporalities_preserved"]},
        )
        _write_json(artifacts_dir / "UWG_V0.82_STRUCTURAL_TRANSFER_REPORT.json", bho)

        # 18-19. Differential Propagation, Eval Capitalization & Consumer Interfaces (LOT 18-19)
        dpe = eng.registry.invoke("propagation.diff_eval_v082.exec_v082", ctx, {"db_path": db_path, "budget": 250})
        _write_json(artifacts_dir / "UWG_V0.82_DIFFERENTIAL_PROPAGATION_REPORT.json", dpe)
        _write_json(artifacts_dir / "UWG_V0.82_UNIVERSAL_EXPLOITATION_REPORT.json", dpe)

        iface = eng.registry.invoke("consumer.canonical_runtime_v082.verify_v082", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.82_CONSUMER_INTERFACES_REPORT.json", iface)

        # 20. Revision Update & Governance (LOT 20)
        rev = eng.registry.invoke("persistence.canonical_revision_v082.update_v082", ctx, {"db_path": db_path})
        gov = eng.registry.invoke("governance.v082_invariants.check_v082", ctx, {"db_path": db_path})

        nodes_delta = rev["canonical_nodes"] - nodes_before
        rels_delta = rev["canonical_relations"] - rels_before

        _write_json(
            artifacts_dir / "UWG_V0.82_STORAGE_REPORT.json",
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
            artifacts_dir / "UWG_V0.82_CONSOLIDATION_QUEUE.json",
            {
                "version": "0.82",
                "updated_at": utc_now(),
                "enrichment_start_offset": start_offset,
                "enrichment_next_offset": au["next_offset"],
                "enriched_directly_v082": au["enriched_directly_v082"],
                "invariant_dependencies_v082": ir["invariant_dependencies_created"],
                "recursive_network_edges_v082": net["recursive_network_edges_created_v082"],
                "new_v082_derived_nodes_created": net["new_v082_derived_nodes_created"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.82_EXECUTION_RECEIPTS.json",
            {
                "version": "0.82",
                "timestamp": utc_now(),
                "receipts": {
                    "graph_projection_spectral": sp["status"],
                    "internal_relations": ir["status"],
                    "audit_and_adapt_enrichment": au["status"],
                    "networks_interop_derived": net["status"],
                    "concepts_15d_reps_methods": ccm["status"],
                    "electro_spectral_science": sci["status"],
                    "bio_history_obsidia": bho["status"],
                    "diff_prop_eval": dpe["status"],
                    "consumer_interfaces": iface["status"],
                    "canonical_revision": rev["status"],
                    "governance": gov["status"],
                },
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.82_FINAL_METRICS.json",
            {
                "version": "0.82",
                "timestamp": utc_now(),
                "total_contracts": len(eng.registry.descriptors()),
                "new_v082_contracts": 11,
                "fixed_contract_quota": "NONE",
                "fixed_enrichment_quota": "NONE",
                "canonical_nodes": rev["canonical_nodes"],
                "canonical_relations": rev["canonical_relations"],
                "sqlite_nodes_delta": nodes_delta,
                "sqlite_relations_delta": rels_delta,
                "projected_nodes_v082": sp["sparse_graph_metrics"]["projected_nodes"],
                "projected_edges_v082": sp["sparse_graph_metrics"]["projected_edges"],
                "projected_lambda2_v082": sp["spectral_metrics"]["algebraic_connectivity_lambda2"],
                "topological_connectivity_is_semantic_validity": sp["topological_connectivity_is_semantic_validity"],
                "v080_distinct_enriched_observed": au["v080_distinct_enriched_observed"],
                "v081_distinct_enriched_observed": au["v081_distinct_enriched_observed"],
                "v080_v081_overlap_observed": au["v080_v081_overlap_observed"],
                "enriched_directly_v082": au["enriched_directly_v082"],
                "invariant_dependencies_v082": ir["invariant_dependencies_created"],
                "recursive_network_edges_v082": net["recursive_network_edges_created_v082"],
                "new_v082_derived_nodes_created": net["new_v082_derived_nodes_created"],
                "nernst_perturbed_q10_volts": sci["nernst_perturbed_q10_volts"],
                "p4_degree_shannon_entropy_bits": sci["p4_degree_shannon_entropy_bits"],
                "empirical_validation_claimed": sci["empirical_validation_claimed"],
                "kx108_authority_preserved": gov["kx108_authority_preserved"],
                "freeze": gov["freeze"],
                "release": gov["release"],
                "disk_free_gb": gov["disk_free_gb"],
                "per_version_sqlite_copies": 0,
            },
        )
        print(
            f"V0.82 campaign completed: contracts={len(eng.registry.descriptors())}, "
            f"nodes={rev['canonical_nodes']} (+{nodes_delta}), "
            f"relations={rev['canonical_relations']} (+{rels_delta}), "
            f"projected_nodes={sp['sparse_graph_metrics']['projected_nodes']}, "
            f"enriched={au['enriched_directly_v082']}"
        )
    finally:
        eng.close()


if __name__ == "__main__":
    main()
