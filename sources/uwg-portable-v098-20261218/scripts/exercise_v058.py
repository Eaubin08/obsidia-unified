"""Exercise UWG V0.58 unified patrimony relational expansion directly on data/canonical/worldgraph.sqlite3."""
from __future__ import annotations

import json
from pathlib import Path

from worldgraph.canonical_storage import resolve_canonical_db_path
from worldgraph.contracts import utc_now
from worldgraph.runtime import RuntimeContext, RuntimeEngine


ROOT = Path(__file__).resolve().parents[1]
ART_DIR = ROOT / "artifacts" / "v0.58"


def main() -> None:
    ART_DIR.mkdir(parents=True, exist_ok=True)
    canon_db = resolve_canonical_db_path(ensure_dir=True)
    receipts: dict = {"version": "0.58", "started_at": utc_now(), "steps": {}}

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "uwg-v058-exercise")

        # 1. Continuity & Registry checks (2391+ contracts, permanent canonical DB, backup retention)
        cont = eng.registry.invoke("canonical.continuity_v058.verify_v058", ctx, {"canonical_db": str(canon_db)})
        reg_chk = eng.registry.invoke("canonical.registry_2391_plus.check_v058", ctx, {})
        bak_ret = eng.registry.invoke("canonical.backup_retention.check_v058", ctx, {})
        receipts["steps"]["continuity"] = cont
        receipts["steps"]["registry_check"] = reg_chk
        receipts["steps"]["backup_retention"] = bak_ret

        # 2. Exploit recovered historical assets (5649 nodes, 16648 edges, 7 differential objects)
        mob = eng.registry.invoke("historical.recovered_5649.mobilize_v058", ctx, {"canonical_db": str(canon_db), "limit": 200})
        reac_edges = eng.registry.invoke("historical.recovered_edges_16648.reactivate_v058", ctx, {"canonical_db": str(canon_db), "limit": 200})
        cross_p = eng.registry.invoke("historical.cross_period_links.discover_v058", ctx, {"canonical_db": str(canon_db), "limit": 120, "persist": True})
        diff_7 = eng.registry.invoke("differential.reunified_7.exploit_v058", ctx, {"canonical_db": str(canon_db)})
        receipts["steps"]["historical_mobilize"] = mob
        receipts["steps"]["historical_edges_reactivate"] = reac_edges
        receipts["steps"]["cross_period_links"] = cross_p
        receipts["steps"]["differential_7_exploit"] = diff_7

        # 3. Qualify preserved 1,532 identity conflicts (non-destructive, zero auto-merge)
        cload = eng.registry.invoke("conflicts.1532_pool.load_v058", ctx, {})
        ccls = eng.registry.invoke("conflicts.eight_way_classify.run_v058", ctx, {
            "conflicts": cload.get("sample_conflicts") or [],
            "canonical_db": str(canon_db),
            "limit": 100,
        })
        crel = eng.registry.invoke("conflicts.revision_relations.build_v058", ctx, {
            "qualified_items": ccls.get("qualified_items") or [],
            "canonical_db": str(canon_db),
            "persist": True,
        })
        receipts["steps"]["conflicts_loaded"] = {"loaded_count": cload["loaded_count"]}
        receipts["steps"]["conflicts_classified"] = {k: v for k, v in ccls.items() if k != "qualified_items"}
        receipts["steps"]["conflict_relations_built"] = crel

        # 4. Substantial relational, higher-order, path & Gen 5 combinatorial expansion in canonical DB
        rexp = eng.registry.invoke("relation.batch_canonical_expand.run_v058", ctx, {"canonical_db": str(canon_db), "limit": 300, "max_new": 25, "persist": True})
        ho = eng.registry.invoke("meta_relation.higher_order.build_v058", ctx, {"canonical_db": str(canon_db), "persist": True})
        pcomp = eng.registry.invoke("path.canonical_compose.build_v058", ctx, {"canonical_db": str(canon_db), "limit": 100})
        preuse = eng.registry.invoke("path.composed_reuse.run_v058", ctx, {"paths": pcomp.get("paths") or []})
        sample_ids = mob.get("sample_ids") or ["u-0", "u-1"]
        comb = eng.registry.invoke("combinatorial.canonical_cross.run_v058", ctx, {
            "knowledge_items": [{"id": sid, "domain": "physics"} for sid in sample_ids[:6]],
            "paths": pcomp.get("paths") or [],
            "methods": ["invariants", "reciprocity", "residuals"],
            "max_outputs": 20,
        })
        gen5 = eng.registry.invoke("derivation.gen5_extend.execute_v058", ctx, {
            "canonical_db": str(canon_db),
            "parent_ids": sample_ids[:3],
            "operation": "gen5_canonical_synthesis",
            "conditions": ["unified_patrimony_regime"],
            "persist": True,
        })
        receipts["steps"]["relation_expand"] = rexp
        receipts["steps"]["higher_order"] = ho
        receipts["steps"]["path_compose"] = {"paths_built": pcomp["paths_built"]}
        receipts["steps"]["path_reuse"] = preuse
        receipts["steps"]["combinatorial_cross"] = {"executed_count": comb["executed_count"]}
        receipts["steps"]["gen5_derived"] = gen5

        # 5. Conceptual deepening, G1/G2/G3, 15 reprs/dims, 34 trees, historical methods, Obsidia & History
        cdeep = eng.registry.invoke("concept.deepen_15slots_canonical.v058", ctx, {"canonical_db": str(canon_db), "concept_ids": sample_ids[:15], "persist": True})
        g123 = eng.registry.invoke("concept.g123_deep_passage.v058", ctx, {"canonical_db": str(canon_db), "limit": 50})
        reprs = eng.registry.invoke("representation.fifteen_connect.run_v058", ctx, {"canonical_db": str(canon_db)})
        dims = eng.registry.invoke("dimension.fifteen_transform.exec_v058", ctx, {"record_ids": sample_ids[:5]})
        t34 = eng.registry.invoke("circulation.four_forms_34trees.bridge_v058", ctx, {"canonical_db": str(canon_db)})
        mexec = eng.registry.invoke("method.canonical_compose_exec.v058", ctx, {"record_ids": sample_ids[:5]})
        obs = eng.registry.invoke("science.obsidia_riemann_ns.link_v058", ctx, {"canonical_db": str(canon_db)})
        hist = eng.registry.invoke("history.frieze_tree34_7temp.link_v058", ctx, {"canonical_db": str(canon_db)})
        receipts["steps"]["concept_deepen"] = cdeep
        receipts["steps"]["g123"] = g123
        receipts["steps"]["representations"] = reprs
        receipts["steps"]["dimensions"] = dims
        receipts["steps"]["four_forms_34trees"] = t34
        receipts["steps"]["methods_exec"] = {"executed_count": mexec["executed_count"]}
        receipts["steps"]["obsidia_links"] = obs
        receipts["steps"]["history_links"] = hist

        # 6. Cumulative queue, manifest update, revision record, restart & integrity verify
        qu = eng.registry.invoke("campaign.v058_queue.resume_v058", ctx, {
            "v057_queue_path": str(ROOT / "artifacts" / "v0.57" / "UWG_V0.57_CONSOLIDATION_QUEUE.json"),
            "v058_queue_path": str(ART_DIR / "UWG_V0.58_CONSOLIDATION_QUEUE.json"),
        })
        ws = eng.registry.invoke("campaign.v058_wave.step_v058", ctx, {
            "v058_queue_path": str(ART_DIR / "UWG_V0.58_CONSOLIDATION_QUEUE.json"),
            "waves": 4,
            "summary": {"new_relations": rexp["relations_created"] + cross_p["links_built"] + crel["relations_built"], "gen5": gen5["derived_id"]},
        })
        reac = eng.registry.invoke("campaign.v058_reactivate.run_v058", ctx, {
            "v058_queue_path": str(ART_DIR / "UWG_V0.58_CONSOLIDATION_QUEUE.json"),
            "target_ids": sample_ids[:5],
        })
        man_upd = eng.registry.invoke("canonical.manifest_v058.update_v058", ctx, {"canonical_db": str(canon_db), "v058_notes": "unified_relational_and_combinatorial_expansion"})
        rev_rec = eng.registry.invoke("capitalization.v058_revision.record_v058", ctx, {"revision_tag": "v058_pass", "affected_ids": [gen5["derived_id"]] + ho["meta_ids"]})
        rver = eng.registry.invoke("campaign.v058_restart.verify_v058", ctx, {"canonical_db": str(canon_db), "expected_ids": [gen5["derived_id"]] + ho["meta_ids"]})
        integ = eng.registry.invoke("canonical.v058_integrity.check_v058", ctx, {"canonical_db": str(canon_db)})

        # 7. Distinct metrics & governance
        m_res = eng.registry.invoke("metrics.v058_distinct.compute_v058", ctx, {
            "stats": {
                "recovered_exploited": mob["mobilized_count"],
                "hist_rels_reactivated": reac_edges["reactivated_count"],
                "meta_relations_built": ho["meta_built"],
                "knowledge_deepened": cdeep["deepened_count"],
                "new_derived": 1,
                "paths_composed": pcomp["paths_built"],
                "paths_reused": preuse["reused_count"],
                "methods_executed": mexec["executed_count"],
                "transformations_executed": dims["transformed_count"],
                "representations_connected": reprs["connected_count"],
                "conflicts_qualified": ccls["qualified_count"],
                "useful_reactivations": reac["reactivated_count"],
                "deepened_operations": 15,
                "temp_files_cleaned": 0,
            },
            "canonical_db": str(canon_db),
            "artifacts_dir": str(ART_DIR),
        })
        gov = eng.registry.invoke("governance.v058_invariants.verify_v058", ctx, {"canonical_db": str(canon_db), "v058_dir": str(ART_DIR)})
        gr = eng.registry.invoke("metrics.canonical_growth.measure_v058", ctx, {"canonical_db": str(canon_db)})

        receipts["steps"]["queue"] = qu
        receipts["steps"]["wave_step"] = ws
        receipts["steps"]["manifest_update"] = man_upd
        receipts["steps"]["revision"] = rev_rec
        receipts["steps"]["restart_verify"] = rver
        receipts["steps"]["integrity"] = integ
        receipts["steps"]["governance"] = gov

        descs = eng.registry.descriptors()
        v058_descs = [d for d in descs if d.get("version") == "0.58"]
    finally:
        eng.close()

    receipts["finished_at"] = utc_now()
    (ART_DIR / "UWG_V0.58_EXECUTION_RECEIPTS.json").write_text(json.dumps(receipts, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.58_RELATIONAL_EXPANSION_REPORT.json").write_text(json.dumps({
        "version": "0.58",
        "cross_period_links": cross_p,
        "relation_expand": rexp,
        "higher_order": ho,
        "conflict_relations_built": crel,
        "canonical_growth": gr,
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.58_HISTORICAL_REUSE_REPORT.json").write_text(json.dumps({
        "version": "0.58",
        "historical_mobilize": mob,
        "historical_edges_reactivate": reac_edges,
        "differential_7_exploit": diff_7,
        "conflicts_classified": {k: v for k, v in ccls.items() if k != "qualified_items"},
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.58_DERIVED_KNOWLEDGE_REPORT.json").write_text(json.dumps({
        "version": "0.58",
        "gen5_derived": gen5,
        "combinatorial_cross": {"executed_count": comb["executed_count"]},
        "path_compose": {"paths_built": pcomp["paths_built"]},
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.58_STORAGE_REPORT.json").write_text(json.dumps({
        "version": "0.58",
        "canonical_db": str(canon_db),
        "no_copy_guard_active": cont["no_copy_guard_active"],
        "backup_retention": bak_ret,
        "integrity": integ,
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.58_FINAL_METRICS.json").write_text(json.dumps({
        "version": "V0.58",
        "execution_agent": "AGY",
        "generated_at": utc_now(),
        "baseline_contracts": 2391,
        "contracts_total": len(descs),
        "contracts_v058": len(v058_descs),
        "canonical_db": str(canon_db),
        "baseline_nodes": 172170,
        "current_nodes": gr["current_nodes"],
        "node_delta": gr["node_delta"],
        "baseline_relations": 142252,
        "current_relations": gr["current_relations"],
        "relation_delta": gr["relation_delta"],
        "metrics": m_res.get("metrics"),
        "restart_verified": rver.get("passed", False),
        "integrity": integ.get("integrity"),
        "governance": gov,
        "freeze": "HOLD",
        "release": "HOLD",
    }, indent=2, default=str), encoding="utf-8")

    print(f"V0.58 exercise complete: contracts={len(descs)}, nodes=172170->{gr['current_nodes']}, rels=142252->{gr['current_relations']}, conflicts_qualified={ccls['qualified_count']}, integrity={integ['integrity']}")


if __name__ == "__main__":
    main()
