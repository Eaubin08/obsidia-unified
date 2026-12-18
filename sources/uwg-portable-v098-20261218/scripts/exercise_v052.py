"""Exercise UWG V0.52 large-scale internal knowledge expansion against uwg_v052_candidate.sqlite3."""
from __future__ import annotations

import json
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeContext, RuntimeEngine


ROOT = Path(__file__).resolve().parents[1]
ART_DIR = ROOT / "artifacts" / "v0.52"
CANDIDATE_DB = ART_DIR / "uwg_v052_candidate.sqlite3"


def main() -> None:
    ART_DIR.mkdir(parents=True, exist_ok=True)
    receipts: dict = {"version": "0.52", "started_at": utc_now(), "steps": {}}

    eng = RuntimeEngine(CANDIDATE_DB)
    try:
        ctx = RuntimeContext(eng.store, "uwg-v052-exercise")
        base_nodes = 166444
        base_rels = 125603
        receipts["baseline"] = {"nodes": base_nodes, "relations": base_rels}

        # 1. Sweep >= 3,600 nodes in 3 batches
        sweeps = []
        collected_ids: list[str] = []
        for off in (0, 1200, 2400):
            s_res = eng.registry.invoke("scale.patrimony_batch.sweep_v052", ctx, {
                "batch_size": 1200,
                "offset": off,
                "exclude_technical": False,
            })
            sweeps.append({k: v for k, v in s_res.items() if k != "non_technical_ids"})
            collected_ids.extend(s_res.get("non_technical_ids") or [])
        receipts["steps"]["patrimony_sweeps"] = sweeps
        total_swept = sum(s.get("swept_count", 0) for s in sweeps)

        # Sample rich intellectual/scientific/historical anchors + high-degree anchor for meta-relations
        rich_rows = eng.store.db.execute(
            "SELECT id FROM nodes WHERE kind IN ('concept','knowledge','phenomenon','law','historical_event','assertion','method','model') ORDER BY updated_at DESC LIMIT 40"
        ).fetchall()
        sample_ids = [str(r[0]) for r in rich_rows] or collected_ids[:40]
        if not sample_ids:
            rows = eng.store.db.execute("SELECT id FROM nodes ORDER BY updated_at DESC LIMIT 40").fetchall()
            sample_ids = [str(r[0]) for r in rows]
        anchor_row = eng.store.db.execute(
            "SELECT source FROM edges GROUP BY source ORDER BY COUNT(*) DESC LIMIT 1"
        ).fetchone()
        meta_anchor = str(anchor_row[0]) if anchor_row else sample_ids[0]

        # 2. Domain index & object breakdown
        receipts["steps"]["domain_index"] = eng.registry.invoke("scale.domain_index.build_v052", ctx, {"limit": 5000})
        receipts["steps"]["object_breakdown"] = eng.registry.invoke("scale.domain_object_breakdown.compute_v052", ctx, {"limit": 5000})

        # 3. Persistent wave queue init + 4 adaptive waves
        q_init = eng.registry.invoke("consolidation.wave_queue.init_v052", ctx, {
            "wave_name": "v052_main_campaign",
            "batch_size": 500,
            "scan_limit": 4000,
        })
        qid = q_init["queue_id"]
        receipts["steps"]["wave_queue_init"] = q_init

        wave_exec = eng.registry.invoke("scale.adaptive_wave.execute_v052", ctx, {
            "queue_id": qid,
            "waves": 4,
            "batch_size": 500,
        })
        receipts["steps"]["adaptive_wave_exec"] = wave_exec

        # 4. Vertical enrichment & internal relation expansion across domains
        receipts["steps"]["knowledge_enrich_batch"] = eng.registry.invoke("scale.knowledge_enrich.batch_v052", ctx, {
            "record_ids": sample_ids[:25],
            "persist": True,
        })
        rel_expansions = []
        for dom in ("mathematics", "physics", "biology", "history", "cognition", "fluid_mechanics", "thermodynamics"):
            rel_expansions.append(eng.registry.invoke("scale.internal_relations.expand_v052", ctx, {
                "domain": dom,
                "limit": 300,
                "persist": True,
            }))
        receipts["steps"]["internal_relations_expand"] = rel_expansions
        receipts["steps"]["indirect_guard"] = eng.registry.invoke("scale.indirect_to_direct.guard_v052", ctx, {
            "has_transformation_rule": False,
            "path_length": 3,
        })

        # 5. Meta-relations (relations between relations)
        anchor = meta_anchor
        receipts["steps"]["meta_pair_analyze"] = eng.registry.invoke("meta_relation.pair_analyze.run_v052", ctx, {
            "anchor_id": anchor,
            "edge_limit": 40,
            "persist": True,
        })
        receipts["steps"]["meta_composable_chain"] = eng.registry.invoke("meta_relation.composable_chain.discover_v052", ctx, {
            "anchor_id": anchor,
            "edge_limit": 40,
        })
        receipts["steps"]["meta_not_proof_guard"] = eng.registry.invoke("meta_relation.composition_not_proof.guard_v052", ctx, {})

        # 6. 15D shifts, 15 representations, 4 forms, methods, cycles & alternative paths
        receipts["steps"]["dim_multi_transform"] = eng.registry.invoke("dimension.multi_transform.batch_v052", ctx, {
            "record_ids": sample_ids[:15],
            "persist": True,
        })
        receipts["steps"]["repr_fifteen_audit"] = eng.registry.invoke("representation.fifteen_audit.verify_v052", ctx, {
            "record_ids": sample_ids[:20],
        })
        receipts["steps"]["four_forms_batch"] = eng.registry.invoke("circulation.four_forms_scale.batch_v052", ctx, {
            "seed_ids": sample_ids[:15],
        })
        receipts["steps"]["method_multi_compare"] = eng.registry.invoke("method.multi_transform.compare_v052", ctx, {
            "record_ids": sample_ids[:10],
        })
        receipts["steps"]["method_no_status_only"] = eng.registry.invoke("method.no_status_only.guard_v052", ctx, {})
        receipts["steps"]["path_multihop"] = eng.registry.invoke("path.multihop_alternatives.discover_v052", ctx, {
            "source_id": sample_ids[0],
            "target_id": sample_ids[min(5, len(sample_ids) - 1)],
            "depth": 3,
        })
        receipts["steps"]["path_cycle_audit"] = eng.registry.invoke("path.legitimate_cycle_vs_circularity.audit_v052", ctx, {
            "anchor_ids": sample_ids[:5],
            "depth": 2,
            "edge_budget": 40,
        })

        # 7. Derived knowledge, G1/G2/G3, Obsidia convergence, Universal History, Confrontation
        receipts["steps"]["derived_compose"] = eng.registry.invoke("derived.compose_and_preserve.run_v052", ctx, {
            "premise_ids": sample_ids[:3],
            "method_id": "method.invariants",
            "transformation_rule": "structural_invariant_projection",
            "conditions": ["same_scale_and_regime"],
            "epistemic_tier": "derived_knowledge",
            "persist": True,
        })
        receipts["steps"]["g123_reconstruct_batch"] = eng.registry.invoke("g123.internal_reconstruct_batch.run_v052", ctx, {
            "record_ids": sample_ids[:15],
            "persist": True,
        })
        receipts["steps"]["obsidia_pillars"] = eng.registry.invoke("science.obsidia_pillars.connect_v052", ctx, {"limit": 500})
        receipts["steps"]["riemann_ns_structural"] = eng.registry.invoke("science.riemann_ns_structural.link_v052", ctx, {"limit": 300, "persist": True})
        receipts["steps"]["living_obsidia_bridge"] = eng.registry.invoke("living.obsidia_memory_bridge.consolidate_v052", ctx, {"limit": 300, "persist": True})
        receipts["steps"]["history_universal_batch"] = eng.registry.invoke("history.universal_consolidate.batch_v052", ctx, {"limit": 400, "persist": True})
        receipts["steps"]["history_seven_temp"] = eng.registry.invoke("history.seven_temporalities_batch.audit_v052", ctx, {"limit": 200})
        receipts["steps"]["confrontation_preserve"] = eng.registry.invoke("confrontation.disagreements_preserve.run_v052", ctx, {
            "record_ids": sample_ids[:10],
            "persist": True,
        })

        # 8. Conditional acquisition gate, metrics, governance & queue status
        receipts["steps"]["conditional_acq_gate"] = eng.registry.invoke("acquisition.conditional_v052.gate_v052", ctx, {
            "topic": "internal_consolidation_wave",
            "internal_gap_verified": False,
            "allow_external": False,
        })
        sem_vs_doc = eng.registry.invoke("metrics.semantic_vs_doc.report_v052", ctx, {"sample_limit": 50000})
        pat_cov = eng.registry.invoke("metrics.patrimony_coverage.report_v052", ctx, {"queue_id": qid})
        gov_inv = eng.registry.invoke("governance.v052_invariants.verify_v052", ctx, {})
        conn_delta = eng.registry.invoke("consolidation.connectivity_delta.measure_v052", ctx, {
            "baseline_nodes": base_nodes,
            "baseline_relations": base_rels,
        })
        q_status = eng.registry.invoke("consolidation.wave_queue.status_v052", ctx, {"queue_id": qid})

        receipts["steps"]["semantic_vs_doc"] = sem_vs_doc
        receipts["steps"]["patrimony_coverage"] = pat_cov
        receipts["steps"]["governance_invariants"] = gov_inv
        receipts["steps"]["connectivity_delta"] = conn_delta
        receipts["steps"]["wave_queue_status"] = q_status

        q_node = eng.store.get_node(qid)
    finally:
        eng.close()

    # 9. Real close + reopen runtime restart verification
    eng2 = RuntimeEngine(CANDIDATE_DB)
    try:
        ctx2 = RuntimeContext(eng2.store, "uwg-v052-restart")
        react_res = eng2.registry.invoke("consolidation.wave_queue.reactivate_v052", ctx2, {"queue_id": qid})
        restart_ver = eng2.registry.invoke("capitalization.wave_restart.verify_v052", ctx2, {
            "db_path": str(CANDIDATE_DB),
            "expected_ids": [qid] + sample_ids[:5],
        })
        receipts["steps"]["restart_reactivate"] = react_res
        receipts["steps"]["restart_verify"] = restart_ver

        final_nodes = eng2.store.db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        final_rels = eng2.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        descs = eng2.registry.descriptors()
        v052_descs = [d for d in descs if d.get("version") == "0.52"]
    finally:
        eng2.close()

    integ = integrity_report(CANDIDATE_DB)
    receipts["finished_at"] = utc_now()
    receipts["integrity"] = integ
    receipts["total_swept_objects"] = total_swept
    receipts["final"] = {
        "nodes": final_nodes,
        "relations": final_rels,
        "node_delta": final_nodes - base_nodes,
        "relation_delta": final_rels - base_rels,
        "contracts_total": len(descs),
        "contracts_v052": len(v052_descs),
    }

    (ART_DIR / "UWG_V0.52_EXECUTION_RECEIPTS.json").write_text(json.dumps(receipts, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.52_RELATIONAL_EXPANSION_REPORT.json").write_text(json.dumps({
        "version": "0.52",
        "generated_at": utc_now(),
        "baseline_relations": base_rels,
        "final_relations": final_rels,
        "relation_delta": final_rels - base_rels,
        "semantic_vs_doc": sem_vs_doc,
        "meta_pair_analyze": receipts["steps"]["meta_pair_analyze"],
        "meta_composable_chain": receipts["steps"]["meta_composable_chain"],
        "indirect_guard": receipts["steps"]["indirect_guard"],
        "meta_not_proof_guard": receipts["steps"]["meta_not_proof_guard"],
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.52_PATRIMONY_COVERAGE_REPORT.json").write_text(json.dumps({
        "version": "0.52",
        "generated_at": utc_now(),
        "total_swept_objects": total_swept,
        "patrimony_coverage": pat_cov,
        "domain_index": receipts["steps"]["domain_index"],
        "object_breakdown": receipts["steps"]["object_breakdown"],
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.52_CONSOLIDATION_QUEUE.json").write_text(json.dumps({
        "version": "0.52",
        "queue_id": qid,
        "status": q_status,
        "restart_reactivate": react_res,
        "wave_history": (q_node or {}).get("wave_history", []),
        "processed_count": len((q_node or {}).get("processed_ids", [])),
        "pending_count": len((q_node or {}).get("pending_ids", [])),
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.52_FINAL_METRICS.json").write_text(json.dumps({
        "version": "V0.52",
        "execution_agent": "AGY",
        "generated_at": utc_now(),
        "baseline_contracts": 2016,
        "contracts_total": len(descs),
        "contracts_v052": len(v052_descs),
        "baseline_nodes": base_nodes,
        "final_nodes": final_nodes,
        "node_delta": final_nodes - base_nodes,
        "baseline_relations": base_rels,
        "final_relations": final_rels,
        "relation_delta": final_rels - base_rels,
        "total_swept_objects": total_swept,
        "wave_objects_processed": wave_exec.get("objects_swept", 0),
        "integrity": integ.get("integrity"),
        "restart_verified": restart_ver.get("verified_count", 0) == len([qid] + sample_ids[:5]),
        "freeze": "HOLD",
        "release": "HOLD",
    }, indent=2, default=str), encoding="utf-8")

    print(f"V0.52 exercise complete: swept={total_swept}, nodes={base_nodes}->{final_nodes}, rels={base_rels}->{final_rels}, contracts={len(descs)}, integrity={integ.get('integrity')}")


if __name__ == "__main__":
    main()
