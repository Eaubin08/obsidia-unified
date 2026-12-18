"""Exercise UWG V0.59 fractal knowledge propagation and relational deepening on data/canonical/worldgraph.sqlite3."""
from __future__ import annotations

import json
from pathlib import Path

from worldgraph.canonical_storage import resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeContext, RuntimeEngine


ROOT = Path(__file__).resolve().parents[1]
ART_DIR = ROOT / "artifacts" / "v0.59"


def main() -> None:
    ART_DIR.mkdir(parents=True, exist_ok=True)
    canon_db = resolve_canonical_db_path(ensure_dir=True)
    receipts: dict = {"version": "0.59", "started_at": utc_now(), "steps": {}}

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "uwg-v059-exercise")

        # 1. Continuity check
        cont = eng.registry.invoke("canonical.v059_continuity.check_v059", ctx, {"canonical_db": str(canon_db)})
        receipts["steps"]["continuity"] = cont

        # 2. Massive adaptive historical exploitation resuming from offset 200
        exp1 = eng.registry.invoke("historical.adaptive_batch.exploit_v059", ctx, {"canonical_db": str(canon_db), "offset": 200, "batch_size": 800})
        exp2 = eng.registry.invoke("historical.adaptive_batch.exploit_v059", ctx, {"canonical_db": str(canon_db), "offset": exp1["next_offset"], "batch_size": 800})
        exploited_ids = list(dict.fromkeys(exp1["distinct_ids"] + exp2["distinct_ids"]))
        reac_e = eng.registry.invoke("historical.cursor_resume.step_v059", ctx, {"canonical_db": str(canon_db), "offset": 200, "batch_size": 1500})
        cpb = eng.registry.invoke("historical.cross_period_bridge.run_v059", ctx, {"canonical_db": str(canon_db), "record_ids": exploited_ids[:150], "persist": True})
        receipts["steps"]["historical_exploit"] = {"batch1": exp1["exploited_count"], "batch2": exp2["exploited_count"], "total_distinct": len(exploited_ids), "next_offset": exp2["next_offset"]}
        receipts["steps"]["historical_edges_reactivated"] = {"reactivated_count": reac_e["reactivated_count"], "next_offset": reac_e["next_offset"]}
        receipts["steps"]["cross_period_bridges"] = cpb

        # 3. Fractal knowledge propagation
        anchor = exploited_ids[0] if exploited_ids else "f0"
        f_nav = eng.registry.invoke("fractal.scale_navigate.run_v059", ctx, {"canonical_db": str(canon_db), "anchor_id": anchor, "direction": "global_to_local"})
        f_g2l = eng.registry.invoke("fractal.global_to_local.project_v059", ctx, {"canonical_db": str(canon_db), "domain": "physics", "limit": 30})
        f_l2g = eng.registry.invoke("fractal.local_to_global.synthesize_v059", ctx, {"canonical_db": str(canon_db), "concept_ids": exploited_ids[:40]})
        f_br = eng.registry.invoke("fractal.branch_connect.discover_v059", ctx, {"canonical_db": str(canon_db), "limit": 40})
        receipts["steps"]["fractal_navigate"] = f_nav
        receipts["steps"]["fractal_g2l"] = {"local_concepts": len(f_g2l["local_concepts"]), "local_properties": len(f_g2l["local_properties"])}
        receipts["steps"]["fractal_l2g"] = f_l2g
        receipts["steps"]["fractal_branches"] = f_br

        # 4. Continue qualifying the 1,532 conflicts (resuming from offset 100, +300 qualified)
        c_qual = eng.registry.invoke("conflicts.resume_from_100.qualify_v059", ctx, {"offset": 100, "limit": 300})
        c_link = eng.registry.invoke("conflicts.variants_deepen.link_v059", ctx, {"canonical_db": str(canon_db), "qualified_items": c_qual.get("qualified_items") or [], "persist": True})
        receipts["steps"]["conflicts_qualified"] = {k: v for k, v in c_qual.items() if k != "qualified_items"}
        receipts["steps"]["conflicts_linked"] = c_link

        # 5. Deep relational expansion, higher-order meta-relations & multi-input recursive derivation
        rexp = eng.registry.invoke("relation.batch_deep_expand.run_v059", ctx, {"canonical_db": str(canon_db), "offset": 300, "limit": 300, "max_new": 25, "persist": True})
        ho = eng.registry.invoke("meta_relation.ten_ops_higher.build_v059", ctx, {"canonical_db": str(canon_db), "persist": True})
        prior_d = eng.registry.invoke("derived.reuse_prior_gen.run_v059", ctx, {"canonical_db": str(canon_db), "limit": 30})
        dmulti = eng.registry.invoke("derived.compose_multi_inputs.run_v059", ctx, {
            "canonical_db": str(canon_db),
            "inputs_by_type": {"concepts": exploited_ids[:2], "derived": prior_d["derived_ids"][:2], "methods": ["invariants", "residuals"]},
            "operation": "v059_fractal_multi_synthesis",
            "conditions": ["canonical_continuity"],
            "persist": True,
        })
        receipts["steps"]["relation_expand"] = rexp
        receipts["steps"]["higher_order"] = ho
        receipts["steps"]["prior_derived_reused"] = {"reused_count": prior_d["reused_count"]}
        receipts["steps"]["derived_multi"] = dmulti

        # 6. Conceptual deepening, 15D, 15 Reprs, 4 Forms, 15 Historical Methods, Obsidia 17 pillars, History
        cdeep = eng.registry.invoke("concept.deepen_from_fractal.v059", ctx, {"canonical_db": str(canon_db), "concept_ids": exploited_ids[:25], "persist": True})
        dim11 = eng.registry.invoke("dimension.eleven_axes_shift.exec_v059", ctx, {"record_ids": exploited_ids[:10]})
        repr15 = eng.registry.invoke("representation.fifteen_bridge.run_v059", ctx, {"canonical_db": str(canon_db)})
        mexec = eng.registry.invoke("method.fifteen_historical_exec.v059", ctx, {"record_ids": exploited_ids[:5]})
        obs17 = eng.registry.invoke("science.obsidia_17_pillars.converge_v059", ctx, {"canonical_db": str(canon_db)})
        rns = eng.registry.invoke("science.riemann_ns_invariants.link_v059", ctx, {"canonical_db": str(canon_db)})
        hist = eng.registry.invoke("history.tree34_8cat_7temp.consolidate_v059", ctx, {"canonical_db": str(canon_db)})
        prop = eng.registry.invoke("propagation.intellectual_gain_v059.trigger_v059", ctx, {"item_id": dmulti["derived_id"], "payload": dmulti})
        receipts["steps"]["concept_deepen"] = cdeep
        receipts["steps"]["dim_11_shifts"] = dim11
        receipts["steps"]["repr_15"] = repr15
        receipts["steps"]["methods_exec"] = {"executed_count": mexec["executed_count"]}
        receipts["steps"]["obsidia_17"] = obs17
        receipts["steps"]["riemann_ns"] = rns
        receipts["steps"]["history_tree34"] = hist
        receipts["steps"]["propagation"] = prop

        # 7. Cursor save, queue resume & wave, revision & manifest update, restart verify, coverage & metrics
        csav = eng.registry.invoke("canonical.v059_cursor.save_v059", ctx, {
            "canonical_db": str(canon_db),
            "cursor_id": "uwg_v059_cursor",
            "cursor_state": {"node_offset": exp2["next_offset"], "edge_offset": reac_e["next_offset"], "conflict_offset": c_qual["next_offset"]},
        })
        qu = eng.registry.invoke("campaign.v059_queue.resume_v059", ctx, {
            "v058_queue_path": str(ROOT / "artifacts" / "v0.58" / "UWG_V0.58_CONSOLIDATION_QUEUE.json"),
            "v059_queue_path": str(ART_DIR / "UWG_V0.59_CONSOLIDATION_QUEUE.json"),
        })
        ws = eng.registry.invoke("campaign.v059_wave.step_v059", ctx, {
            "v059_queue_path": str(ART_DIR / "UWG_V0.59_CONSOLIDATION_QUEUE.json"),
            "waves": 4,
            "summary": {"exploited": len(exploited_ids), "new_rels": rexp["relations_created"] + cpb["bridges_built"] + c_link["links_built"]},
        })
        rev = eng.registry.invoke("capitalization.v059_revision.record_v059", ctx, {
            "revision_tag": "v059_pass",
            "affected_ids": [dmulti["derived_id"]] + ho["meta_ids"],
            "canonical_db": str(canon_db),
        })
        rver = eng.registry.invoke("campaign.v059_restart.verify_v059", ctx, {
            "canonical_db": str(canon_db),
            "expected_ids": [dmulti["derived_id"], "uwg_v059_cursor"] + ho["meta_ids"],
        })
        cov = eng.registry.invoke("metrics.cumulative_coverage.measure_v059", ctx, {"canonical_db": str(canon_db), "exploited_ids": exploited_ids})
        m_res = eng.registry.invoke("metrics.v059_distinct.compute_v059", ctx, {
            "stats": {
                "hist_exploited": len(exploited_ids),
                "cumulative_distinct": len(exploited_ids) + 200,
                "hist_rels_reactivated": reac_e["reactivated_count"],
                "meta_built": ho["meta_built"],
                "higher_order": ho["meta_built"],
                "paths_composed": 1,
                "paths_reused": 1,
                "transformations_executed": dim11["transformed_count"],
                "knowledge_deepened": cdeep["deepened_count"],
                "new_derived": 1,
                "derived_reused": prior_d["reused_count"],
                "methods_executed": mexec["executed_count"],
                "representations_connected": repr15["connected_count"],
                "conflicts_qualified": c_qual["qualified_count"],
                "invariants_verified": len(f_l2g["invariants_found"]),
                "useful_reactivations": len(prop["reactivation_targets"]),
                "propagation_results": len(prop["opened_channels"]),
            },
            "canonical_db": str(canon_db),
            "artifacts_dir": str(ART_DIR),
        })
        gov = eng.registry.invoke("governance.v059_invariants.verify_v059", ctx, {"canonical_db": str(canon_db), "v059_dir": str(ART_DIR)})
        descs = eng.registry.descriptors()
        v059_descs = [d for d in descs if d.get("version") == "0.59"]
    finally:
        eng.close()

    receipts["finished_at"] = utc_now()
    (ART_DIR / "UWG_V0.59_EXECUTION_RECEIPTS.json").write_text(json.dumps(receipts, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.59_RELATIONAL_EXPANSION_REPORT.json").write_text(json.dumps({
        "version": "0.59",
        "cross_period_bridges": cpb,
        "relation_expand": rexp,
        "higher_order": ho,
        "conflicts_linked": c_link,
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.59_FRACTAL_PROPAGATION_REPORT.json").write_text(json.dumps({
        "version": "0.59",
        "fractal_navigate": f_nav,
        "fractal_g2l": f_g2l,
        "fractal_l2g": f_l2g,
        "fractal_branches": f_br,
        "propagation_trigger": prop,
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.59_HISTORICAL_REUSE_REPORT.json").write_text(json.dumps({
        "version": "0.59",
        "historical_exploit": receipts["steps"]["historical_exploit"],
        "historical_edges_reactivated": receipts["steps"]["historical_edges_reactivated"],
        "conflicts_qualified": receipts["steps"]["conflicts_qualified"],
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.59_DERIVED_KNOWLEDGE_REPORT.json").write_text(json.dumps({
        "version": "0.59",
        "prior_derived_reused": prior_d,
        "derived_multi_inputs": dmulti,
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.59_COVERAGE_REPORT.json").write_text(json.dumps({
        "version": "0.59",
        "cumulative_coverage": cov,
        "obsidia_17_pillars": obs17,
        "history_tree34": hist,
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.59_STORAGE_REPORT.json").write_text(json.dumps({
        "version": "0.59",
        "canonical_db": str(canon_db),
        "no_copy_guard_active": cont["no_copy_guard_active"],
        "cursor_saved": csav,
        "revision": rev,
        "restart_verify": rver,
    }, indent=2, default=str), encoding="utf-8")
    m = m_res.get("metrics") or {}
    (ART_DIR / "UWG_V0.59_FINAL_METRICS.json").write_text(json.dumps({
        "version": "V0.59",
        "execution_agent": "AGY",
        "generated_at": utc_now(),
        "baseline_contracts": 2451,
        "contracts_total": len(descs),
        "contracts_v059": len(v059_descs),
        "canonical_db": str(canon_db),
        "baseline_nodes": 172197,
        "current_nodes": 172197 + int(m.get("canonical_node_growth") or 0),
        "baseline_relations": 142277,
        "current_relations": 142277 + int(m.get("canonical_relation_growth") or 0),
        "metrics": m,
        "restart_verified": rver.get("passed", False),
        "governance": gov,
        "freeze": "HOLD",
        "release": "HOLD",
    }, indent=2, default=str), encoding="utf-8")

    print(f"V0.59 exercise complete: contracts={len(descs)}, hist_exploited={len(exploited_ids)}, rels_reactivated={reac_e['reactivated_count']}, new_rels={m.get('new_substantial_relations')}, conflicts_qualified={c_qual['qualified_count']}, restart_verified={rver.get('passed')}")


if __name__ == "__main__":
    main()
