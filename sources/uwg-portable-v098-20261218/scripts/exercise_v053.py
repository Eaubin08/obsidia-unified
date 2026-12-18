"""Exercise UWG V0.53 recursive relational expansion against artifacts/v0.53/uwg_v053_candidate.sqlite3."""
from __future__ import annotations

import json
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeContext, RuntimeEngine


ROOT = Path(__file__).resolve().parents[1]
ART_DIR = ROOT / "artifacts" / "v0.53"
CANDIDATE_DB = ART_DIR / "uwg_v053_candidate.sqlite3"


def main() -> None:
    ART_DIR.mkdir(parents=True, exist_ok=True)
    receipts: dict = {"version": "0.53", "started_at": utc_now(), "steps": {}}

    eng = RuntimeEngine(CANDIDATE_DB)
    try:
        ctx = RuntimeContext(eng.store, "uwg-v053-exercise")
        base_nodes = 166508
        base_rels = 125604
        receipts["baseline"] = {"nodes": base_nodes, "relations": base_rels}

        # 1. Resume from V0.52 queue / init V0.53 propagation queue (25,000 objects)
        q_init = eng.registry.invoke("propagation.campaign_queue.resume_or_init_v053", ctx, {
            "queue_name": "v053_recursive_main",
            "batch_size": 5000,
            "scan_limit": 25000,
        })
        qid = q_init["queue_id"]
        receipts["steps"]["queue_init"] = q_init

        # 2. Run 5 adaptive recursive waves (~25,000 objects swept across cursors)
        wave_steps = []
        for _ in range(5):
            w = eng.registry.invoke("propagation.campaign_wave.step_v053", ctx, {
                "queue_id": qid,
                "waves": 1,
                "batch_size": 5000,
            })
            wave_steps.append(w)
        receipts["steps"]["wave_steps"] = wave_steps

        # 3. Domain-indexed substantial 1st-level relation construction
        domain_links = []
        created_rel_ids: list[str] = []
        for dom in ("physics", "mathematics", "biology", "history", "cosmology", "fluid_mechanics"):
            dl = eng.registry.invoke("relation.batch_domain_link.run_v053", ctx, {
                "domain": dom,
                "limit": 300,
                "max_new": 15,
                "persist": True,
            })
            domain_links.append(dl)
            created_rel_ids.extend(dl.get("relation_ids") or [])
        receipts["steps"]["domain_links"] = domain_links

        # 4. Pick real persisted edges & rich nodes for meta-relations, transforms, paths & derived
        edge_rows = eng.store.db.execute("SELECT id FROM edges ORDER BY rowid DESC LIMIT 20").fetchall()
        edge_ids = [str(r[0]) for r in edge_rows]
        rich_rows = eng.store.db.execute(
            "SELECT id FROM nodes WHERE kind IN ('concept','phenomenon','law','knowledge','assertion') ORDER BY updated_at DESC LIMIT 30"
        ).fetchall()
        rich_ids = [str(r[0]) for r in rich_rows]

        if edge_ids:
            receipts["steps"]["rel_as_object"] = eng.registry.invoke("relation.as_object.inspect_v053", ctx, {"relation_id": edge_ids[0]})
            receipts["steps"]["rel_transform"] = eng.registry.invoke("relation_transform.apply.v053", ctx, {
                "relation_id": edge_ids[0],
                "transform_type": "scale",
                "target_value": "macro",
            })
            receipts["steps"]["reciprocity_vs_mirror"] = eng.registry.invoke("relation_transform.reciprocity_vs_mirror.v053", ctx, {"relation_id": edge_ids[0]})
        if len(edge_ids) >= 2:
            receipts["steps"]["meta_rich_classify"] = eng.registry.invoke("meta_relation.rich_classify.run_v053", ctx, {
                "relation_a": edge_ids[0],
                "relation_b": edge_ids[1],
                "persist": True,
            })
            receipts["steps"]["meta_open_compose"] = eng.registry.invoke("meta_relation.open_depth_compose.v053", ctx, {
                "relation_ids": edge_ids[:2],
                "rule_name": "recursive_chain_v053",
                "budget": 10,
            })

        prop_seeds = created_rel_ids[:8] or edge_ids[:8]
        receipts["steps"]["recursive_propagation"] = eng.registry.invoke("propagation.recursive_waves.run_v053", ctx, {
            "seed_relation_ids": prop_seeds,
            "max_waves": 3,
            "budget_per_wave": 15,
            "persist": True,
        })

        if len(rich_ids) >= 2:
            receipts["steps"]["dim_15_expand"] = eng.registry.invoke("dimension.fifteen_expand_rels.v053", ctx, {"record_id": rich_ids[0]})
            receipts["steps"]["repr_cross_retrieve"] = eng.registry.invoke("representation.cross_retrieve.v053", ctx, {
                "record_id": rich_ids[0],
                "source_repr": "graph",
                "target_repr": "equation",
            })
            receipts["steps"]["concept_deepen"] = eng.registry.invoke("concept.deepen_from_rels.v053", ctx, {"concept_id": rich_ids[0], "persist": True})
            receipts["steps"]["full_path_build"] = eng.registry.invoke("path.full_record_build.v053", ctx, {
                "source_id": rich_ids[0],
                "target_id": rich_ids[1],
                "max_depth": 3,
                "persist": True,
            })
            receipts["steps"]["derived_execute"] = eng.registry.invoke("derived.compose_and_execute.v053", ctx, {
                "premise_ids": rich_ids[:3],
                "operation_type": "property_composition",
                "rule_name": "v053_patrimony_composition",
                "conditions": ["compatible_regime"],
                "persist": True,
            })
            receipts["steps"]["g123_passages"] = eng.registry.invoke("g123.internal_passages.v053", ctx, {"phenomenon_id": rich_ids[0]})
            receipts["steps"]["confrontation"] = eng.registry.invoke("confrontation.multi_context.compare_v053", ctx, {
                "record_ids": rich_ids[:10],
                "persist": True,
            })

        receipts["steps"]["obsidia_converge"] = eng.registry.invoke("science.obsidia_riemann_ns.converge_v053", ctx, {"limit": 400, "persist": True})
        receipts["steps"]["history_tree34"] = eng.registry.invoke("history.tree34_frieze_fractals.consolidate_v053", ctx, {"limit": 400, "persist": True})
        receipts["steps"]["conditional_acq_gate"] = eng.registry.invoke("acquisition.conditional_v053.gate_v053", ctx, {
            "topic": "recursive_consolidation",
            "blocking_gap_verified": False,
            "allow_external": False,
        })

        comp_metrics = eng.registry.invoke("metrics.v053_comprehensive.report_v053", ctx, {"queue_id": qid, "cursor_id": qid})
        cov_measure = eng.registry.invoke("scale.coverage_cumulative.measure_v053", ctx, {"cursor_id": qid})
        gov_check = eng.registry.invoke("governance.v053_invariants.verify_v053", ctx, {})
        gain_audit = eng.registry.invoke("propagation.intellectual_gain.audit_v053", ctx, {"queue_id": qid})

        receipts["steps"]["comprehensive_metrics"] = comp_metrics
        receipts["steps"]["coverage_measure"] = cov_measure
        receipts["steps"]["governance"] = gov_check
        receipts["steps"]["gain_audit"] = gain_audit

        q_node = eng.store.get_node(qid)
    finally:
        eng.close()

    # 5. Real close + reopen verification
    eng2 = RuntimeEngine(CANDIDATE_DB)
    try:
        ctx2 = RuntimeContext(eng2.store, "uwg-v053-restart")
        react_res = eng2.registry.invoke("propagation.campaign_queue.reactivate_after_restart_v053", ctx2, {"queue_id": qid})
        restart_ver = eng2.registry.invoke("capitalization.v053_restart.verify_v053", ctx2, {
            "db_path": str(CANDIDATE_DB),
            "expected_ids": [qid] + rich_ids[:4],
        })
        receipts["steps"]["restart_reactivate"] = react_res
        receipts["steps"]["restart_verify"] = restart_ver

        final_nodes = eng2.store.db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        final_rels = eng2.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
        descs = eng2.registry.descriptors()
        v053_descs = [d for d in descs if d.get("version") == "0.53"]
    finally:
        eng2.close()

    integ = integrity_report(CANDIDATE_DB)
    receipts["finished_at"] = utc_now()
    receipts["integrity"] = integ
    receipts["final"] = {
        "nodes": final_nodes,
        "relations": final_rels,
        "node_delta": final_nodes - base_nodes,
        "relation_delta": final_rels - base_rels,
        "contracts_total": len(descs),
        "contracts_v053": len(v053_descs),
    }

    (ART_DIR / "UWG_V0.53_EXECUTION_RECEIPTS.json").write_text(json.dumps(receipts, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.53_RELATIONAL_EXPANSION_REPORT.json").write_text(json.dumps({
        "version": "0.53",
        "generated_at": utc_now(),
        "baseline_relations": base_rels,
        "final_relations": final_rels,
        "relation_delta": final_rels - base_rels,
        "domain_links": domain_links,
        "rel_as_object": receipts["steps"].get("rel_as_object"),
        "rel_transform": receipts["steps"].get("rel_transform"),
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.53_META_RELATIONS_REPORT.json").write_text(json.dumps({
        "version": "0.53",
        "generated_at": utc_now(),
        "meta_rich_classify": receipts["steps"].get("meta_rich_classify"),
        "meta_open_compose": receipts["steps"].get("meta_open_compose"),
        "reciprocity_vs_mirror": receipts["steps"].get("reciprocity_vs_mirror"),
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.53_RECURSIVE_PROPAGATION_REPORT.json").write_text(json.dumps({
        "version": "0.53",
        "generated_at": utc_now(),
        "wave_steps": wave_steps,
        "recursive_propagation": receipts["steps"].get("recursive_propagation"),
        "gain_audit": gain_audit,
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.53_PATRIMONY_COVERAGE_REPORT.json").write_text(json.dumps({
        "version": "0.53",
        "generated_at": utc_now(),
        "coverage_measure": cov_measure,
        "comprehensive_metrics": comp_metrics,
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.53_CONSOLIDATION_QUEUE.json").write_text(json.dumps({
        "version": "0.53",
        "queue_id": qid,
        "resumed_from_v052": q_init.get("resumed_from_v052"),
        "waves_completed": (q_node or {}).get("waves_completed"),
        "processed_count": len((q_node or {}).get("processed_ids", [])),
        "pending_count": len((q_node or {}).get("pending_ids", [])),
        "restart_reactivate": react_res,
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.53_FINAL_METRICS.json").write_text(json.dumps({
        "version": "V0.53",
        "execution_agent": "AGY",
        "generated_at": utc_now(),
        "baseline_contracts": 2091,
        "contracts_total": len(descs),
        "contracts_v053": len(v053_descs),
        "baseline_nodes": base_nodes,
        "final_nodes": final_nodes,
        "node_delta": final_nodes - base_nodes,
        "baseline_relations": base_rels,
        "final_relations": final_rels,
        "relation_delta": final_rels - base_rels,
        "metrics": comp_metrics.get("metrics"),
        "coverage_measure": cov_measure,
        "restart_verified": restart_ver.get("passed", False),
        "integrity": integ.get("integrity"),
        "freeze": "HOLD",
        "release": "HOLD",
    }, indent=2, default=str), encoding="utf-8")

    m = comp_metrics.get("metrics") or {}
    print(f"V0.53 exercise complete: swept={m.get('objects_swept')}, rels={base_rels}->{final_rels}, nodes={base_nodes}->{final_nodes}, contracts={len(descs)}, integrity={integ.get('integrity')}")


if __name__ == "__main__":
    main()
