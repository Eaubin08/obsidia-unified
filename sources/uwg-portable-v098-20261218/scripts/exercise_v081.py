"""Execute UWG V0.81 campaign directly on data/canonical/worldgraph.sqlite3."""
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
    artifacts_dir = Path("artifacts/v0.81")
    artifacts_dir.mkdir(parents=True, exist_ok=True)
    db_path = str(resolve_canonical_db_path())

    conn = sqlite3.connect(db_path)
    try:
        nodes_before = conn.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        rels_before = conn.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        conn.close()

    start_offset = 0
    v080_queue = Path("artifacts/v0.80/UWG_V0.80_CONSOLIDATION_QUEUE.json")
    if v080_queue.exists():
        try:
            qdata = json.loads(v080_queue.read_text(encoding="utf-8"))
            if qdata.get("enrichment_next_offset") is not None:
                start_offset = int(qdata["enrichment_next_offset"])
        except Exception:
            start_offset = 0

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "v081-canonical-campaign")

        # 1. Deep Internal Structural Relations (LOT 1)
        sr = eng.registry.invoke(
            "structural.property_mechanism_relations.exec_v081",
            ctx,
            {"db_path": db_path, "limit": 500, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.81_STRUCTURAL_EXPANSION_REPORT.json", sr)
        _write_json(
            artifacts_dir / "UWG_V0.81_PROPERTY_MECHANISM_RELATIONS_REPORT.json",
            {"counts_by_predicate": sr["counts_by_predicate"], "examples": sr["examples"]},
        )

        # 2. Reuse V0.80 Enrichments + Adaptive Enrichment (LOT 2 & 18)
        er = eng.registry.invoke(
            "enrichment.reuse_v080_and_adapt.exec_v081",
            ctx,
            {"db_path": db_path, "scan_window": 4000, "offset": start_offset, "persist": True},
        )
        _write_json(artifacts_dir / "UWG_V0.81_INTELLECTUAL_ENRICHMENT_REPORT.json", er)

        # 3-5. Exploit V0.80 Networks, Cross-Version Pipelines & V0.81 Derived Nodes (LOT 3-5)
        net = eng.registry.invoke("network.exploit_v080_networks.exec_v081", ctx, {"db_path": db_path, "persist": True})
        _write_json(artifacts_dir / "UWG_V0.81_NETWORK_OF_NETWORKS_REPORT.json", net)
        _write_json(artifacts_dir / "UWG_V0.81_RECURSIVE_GENERATIONS_REPORT.json", net)
        _write_json(
            artifacts_dir / "UWG_V0.81_DERIVED_KNOWLEDGE_REPORT.json",
            {"derived_nodes_reused": net["derived_nodes_reused"], "new_v081_derived_nodes_created": net["new_v081_derived_nodes_created"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.81_HISTORICAL_CAPABILITY_REUSE_REPORT.json",
            {"cross_version_pipelines_executed": net["cross_version_pipelines_executed"], "brody_rebuilt": net["brody_rebuilt"]},
        )

        # 6-11. Vertical/Horizontal Concepts, 15D, 15-Reps & Historical Methods (LOT 6-11)
        vh = eng.registry.invoke("convergence.vertical_horizontal_15d_v081.exec_v081", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.81_CONCEPTUAL_DEEPENING_REPORT.json", vh)
        _write_json(
            artifacts_dir / "UWG_V0.81_MULTIDIMENSIONAL_COMPOSITION_REPORT.json",
            {"dimensions_15_active": vh["dimensions_15_active"], "invented_coordinates_or_weights": vh["invented_coordinates_or_weights"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.81_REPRESENTATION_CONVERGENCE_REPORT.json",
            {"representations_15_active": vh["representations_15_active"], "invented_coordinates_or_weights": vh["invented_coordinates_or_weights"]},
        )
        _write_json(
            artifacts_dir / "UWG_V0.81_METHOD_AND_PATH_REPORT.json",
            {
                "founder_methods_redefined": vh["founder_methods_redefined"],
                "historical_methods_observed": vh["historical_methods_observed"],
                "historical_paths_observed": vh["historical_paths_observed"],
            },
        )

        # 12. Multi-Law Science (LOT 12)
        sci = eng.registry.invoke("science.multi_law_systems.exec_v081", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.81_MULTIDISCIPLINARY_SCIENCE_REPORT.json", sci)

        # 13-15. Biology, Universal History & Obsidia Transfers (LOT 13-15)
        bho = eng.registry.invoke("patrimony.bio_history_obsidia_v081.exec_v081", ctx, {"db_path": db_path})
        _write_json(artifacts_dir / "UWG_V0.81_BIOLOGICAL_MECHANISMS_REPORT.json", {"biological_nodes_observed": bho["biological_nodes_observed"]})
        _write_json(
            artifacts_dir / "UWG_V0.81_UNIVERSAL_HISTORY_REPORT.json",
            {"universal_history_symbolic_nodes_observed": bho["universal_history_symbolic_nodes_observed"], "tree34_trees": bho["tree34_trees"], "seven_temporalities_preserved": bho["seven_temporalities_preserved"]},
        )
        _write_json(artifacts_dir / "UWG_V0.81_STRUCTURAL_TRANSFER_REPORT.json", bho)

        # 16-17. Differential Propagation & Evaluation Capitalization (LOT 16-17)
        dpc = eng.registry.invoke("propagation.multidim_diff_v081.exec_v081", ctx, {"db_path": db_path, "budget": 250})
        _write_json(artifacts_dir / "UWG_V0.81_DIFFERENTIAL_PROPAGATION_REPORT.json", dpc)
        _write_json(
            artifacts_dir / "UWG_V0.81_UNIVERSAL_EXPLOITATION_REPORT.json",
            {"recreated_4_plus_4_cases": dpc["recreated_4_plus_4_cases"], "prior_evaluation_reports_capitalized": dpc["prior_evaluation_reports_capitalized"]},
        )

        # 19-20. Consumer Interfaces, Revision & Governance (LOT 19-20)
        iface = eng.registry.invoke("consumer.canonical_runtime_v081.verify_v081", ctx, {})
        _write_json(artifacts_dir / "UWG_V0.81_CONSUMER_INTERFACES_REPORT.json", iface)

        rev = eng.registry.invoke("persistence.canonical_revision_v081.update_v081", ctx, {"db_path": db_path})
        gov = eng.registry.invoke("governance.v081_invariants.check_v081", ctx, {"db_path": db_path})

        nodes_delta = rev["canonical_nodes"] - nodes_before
        rels_delta = rev["canonical_relations"] - rels_before

        _write_json(
            artifacts_dir / "UWG_V0.81_STORAGE_REPORT.json",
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
            artifacts_dir / "UWG_V0.81_CONSOLIDATION_QUEUE.json",
            {
                "version": "0.81",
                "updated_at": utc_now(),
                "enrichment_start_offset": start_offset,
                "enrichment_next_offset": er["next_offset"],
                "enriched_directly_v081": er["enriched_directly_v081"],
                "structural_relations_created_v081": sr["total_structural_relations_created"],
                "inter_network_edges_v081": net["inter_network_convergence_edges_created"],
                "new_derived_nodes_v081": net["new_v081_derived_nodes_created"],
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.81_EXECUTION_RECEIPTS.json",
            {
                "version": "0.81",
                "timestamp": utc_now(),
                "receipts": {
                    "structural_relations": sr["status"],
                    "reuse_v080_and_adapt": er["status"],
                    "networks_interop_derived": net["status"],
                    "vertical_horizontal_15d": vh["status"],
                    "multi_law_science": sci["status"],
                    "bio_history_obsidia": bho["status"],
                    "diff_prop_capitalize": dpc["status"],
                    "consumer_interfaces": iface["status"],
                    "canonical_revision": rev["status"],
                    "governance": gov["status"],
                },
            },
        )

        _write_json(
            artifacts_dir / "UWG_V0.81_FINAL_METRICS.json",
            {
                "version": "0.81",
                "timestamp": utc_now(),
                "total_contracts": len(eng.registry.descriptors()),
                "new_v081_contracts": 10,
                "fixed_contract_quota": "NONE",
                "fixed_enrichment_quota": "NONE",
                "canonical_nodes": rev["canonical_nodes"],
                "canonical_relations": rev["canonical_relations"],
                "sqlite_nodes_delta": nodes_delta,
                "sqlite_relations_delta": rels_delta,
                "structural_relations_created_v081": sr["total_structural_relations_created"],
                "enriched_premise_bridges_v081": er["enriched_premise_bridges_created"],
                "inter_network_convergence_edges_v081": net["inter_network_convergence_edges_created"],
                "new_v081_derived_nodes_created": net["new_v081_derived_nodes_created"],
                "enriched_directly_v081": er["enriched_directly_v081"],
                "electrochemistry_e_cell_volts": sci["electrochemistry"]["e_cell_volts"],
                "fiedler_algebraic_connectivity": sci["spectral_graph_p4"]["fiedler_algebraic_connectivity"],
                "repeated_152_vs_154_hz": sci["repeated_152_vs_154_hz"],
                "empirical_validation_claimed": sci["empirical_validation_claimed"],
                "kx108_authority_preserved": gov["kx108_authority_preserved"],
                "freeze": gov["freeze"],
                "release": gov["release"],
                "disk_free_gb": gov["disk_free_gb"],
                "per_version_sqlite_copies": 0,
            },
        )
        print(
            f"V0.81 campaign completed: contracts={len(eng.registry.descriptors())}, "
            f"nodes={rev['canonical_nodes']} (+{nodes_delta}), "
            f"relations={rev['canonical_relations']} (+{rels_delta}), "
            f"enriched={er['enriched_directly_v081']}, struct_rels={sr['total_structural_relations_created']}"
        )
    finally:
        eng.close()


if __name__ == "__main__":
    main()
