"""Exercise UWG V0.56 combinatorial knowledge expansion and unified differential runtime."""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.contracts import stable_identifier, utc_now
from worldgraph.runtime import RuntimeContext, RuntimeEngine


ROOT = Path(__file__).resolve().parents[1]
ART_DIR = ROOT / "artifacts" / "v0.56"
V53_DB = ROOT / "artifacts" / "v0.53" / "uwg_v053_candidate.sqlite3"
V54_DIR = ROOT / "artifacts" / "v0.54"
V55_DIR = ROOT / "artifacts" / "v0.55"


def main() -> None:
    ART_DIR.mkdir(parents=True, exist_ok=True)
    receipts: dict = {"version": "0.56", "started_at": utc_now(), "steps": {}}

    eng = RuntimeEngine(":memory:")
    try:
        ctx = RuntimeContext(eng.store, "uwg-v056-exercise")

        # 0. Disk space check
        dchk = eng.registry.invoke("persistence.disk_space_check.v056", ctx, {"target_dir": str(ART_DIR), "needed_bytes": 10_000_000})
        receipts["steps"]["disk_check"] = dchk

        # 1. Retrieve V0.54 & V0.55 compositions directly through runtime artifacts
        ret = eng.registry.invoke("exploitation.v054_v055_runtime.retrieve_v056", ctx, {
            "v054_dir": str(V54_DIR),
            "v055_dir": str(V55_DIR),
        })
        paths_v54 = (ret.get("retrieved_items") or {}).get("paths_v054") or []
        paths_v55 = (ret.get("retrieved_items") or {}).get("paths_v055") or []
        all_paths = paths_v54 + paths_v55
        receipts["steps"]["retrieved_v054_v055"] = {k: v for k, v in ret.items() if k != "retrieved_items"}

        # Extract real knowledge/method records from V0.53 SQLite (read-only)
        ro_conn = sqlite3.connect(f"file:{V53_DB.as_posix()}?mode=ro", uri=True)
        try:
            rows = ro_conn.execute(
                "SELECT id, payload FROM nodes WHERE kind IN ('concept','phenomenon','law','knowledge') ORDER BY updated_at DESC LIMIT 25"
            ).fetchall()
        finally:
            ro_conn.close()

        k_items = []
        for rid, raw in rows:
            try:
                pl = json.loads(raw or "{}")
            except Exception:
                continue
            pl.setdefault("id", str(rid))
            k_items.append(pl)

        # 2. Unified logical index & navigation
        j54 = str(V54_DIR / "uwg_v054_delta_journal.jsonl")
        j55 = str(V55_DIR / "uwg_v055_delta_journal.jsonl")
        j56 = str(ART_DIR / "uwg_v056_delta_journal.jsonl")

        idx_pre = eng.registry.invoke("unified.index.build_v056", ctx, {"v053_db_path": str(V53_DB), "journals": [j54, j55]})
        usearch = eng.registry.invoke("unified.search.query_v056", ctx, {"query": "derived", "v053_db_path": str(V53_DB), "journals": [j54, j55], "limit": 10})
        first_id = k_items[0]["id"] if k_items else "n0"
        unav = eng.registry.invoke("unified.relations.navigate_v056", ctx, {"start_id": first_id, "v053_db_path": str(V53_DB), "journals": [j54, j55], "depth": 2})
        receipts["steps"]["unified_search"] = usearch
        receipts["steps"]["unified_navigate"] = unav

        # 3. Combinatorial expansion (compatibility-filtered, non-Cartesian)
        comb = eng.registry.invoke("combinatorial.cross_type.execute_v056", ctx, {
            "knowledge_items": k_items[:12],
            "method_items": [{"id": "m.invariants", "requires": []}, {"id": "m.spectral", "requires": []}],
            "path_items": all_paths,
            "repr_items": ["graph", "tree34", "equation"],
            "max_outputs": 25,
        })
        receipts["steps"]["combinatorial_execute"] = comb

        # 4. Higher-order relations from composed relations
        ho_obj = eng.registry.invoke("higher_order.composed_rel_as_object.v056", ctx, {
            "composed_rel_id": "v056_comp_rel_1",
            "predicates": ["DRIVES", "MODULATES"],
            "premises": [first_id],
            "conditions": ["compatible_regime"],
        })
        ho_rel = eng.registry.invoke("higher_order.from_composed_rels.build_v056", ctx, {
            "composed_rel_a": ho_obj["object_id"],
            "composed_rel_b": "v055_comp_rel_1",
            "rule_name": "higher_order_chain_v056",
        })
        receipts["steps"]["higher_order_obj"] = ho_obj
        receipts["steps"]["higher_order_rel"] = ho_rel

        # 5. Multi-generation derived knowledge (Gen 1 -> Gen 2 -> Gen 3)
        g1 = eng.registry.invoke("derivation.multi_gen.execute_v056", ctx, {
            "parent_records": [{"id": first_id, "value": 4.0, "generation": 0}, {"id": k_items[1]["id"] if len(k_items) > 1 else "n1", "value": 8.0, "generation": 0}],
            "operation": "mean",
            "conditions": ["same_scale"],
        })
        g2 = eng.registry.invoke("derivation.multi_gen.execute_v056", ctx, {
            "parent_records": [{"id": g1["derived_id"], "value": g1["result_payload"]["value"], "generation": 1, "premise_chain": g1["premise_chain"]}],
            "operation": "mean",
            "conditions": ["same_scale"],
        })
        g3 = eng.registry.invoke("derivation.multi_gen.execute_v056", ctx, {
            "parent_records": [{"id": g2["derived_id"], "value": g2["result_payload"]["value"], "generation": 2, "premise_chain": g2["premise_chain"]}],
            "operation": "mean",
            "conditions": ["same_scale"],
        })
        ind_guard = eng.registry.invoke("derivation.common_premises_independence.guard_v056", ctx, {"result_a": g1, "result_b": g3})
        receipts["steps"]["derivations_multi_gen"] = {"gen1": g1, "gen2": g2, "gen3": g3, "independence_guard": ind_guard}

        # 6. Path convergence/bifurcation, 15D transform compose, repr path, 4 forms, method pair, Obsidia/History
        pconv = eng.registry.invoke("path.convergence_bifurcation.map_v056", ctx, {"paths": all_paths})
        dim_comp = eng.registry.invoke("dimension.transform_compose.run_v056", ctx, {"record": k_items[0] if k_items else {}, "shifts": ["angle", "scale", "representation"]})
        rpath = eng.registry.invoke("representation.path_between.build_v056", ctx, {"source_repr": "graph", "target_repr": "equation", "via_repr": "tree34"})
        mcomp = eng.registry.invoke("method.composable_pair.execute_v056", ctx, {"method_a": "invariants", "method_b": "residuals", "record": k_items[0] if k_items else {}})
        rns = eng.registry.invoke("science.riemann_ns_method_comb.v056", ctx, {"methods": ["spectral_decomposition", "sobolev_estimates", "invariants"]})
        hist = eng.registry.invoke("history.tree34_world_knowledge.link_v056", ctx, {"event": "scientific_revolution", "tree34_category": "sciences", "method_id": "invariants"})
        prop = eng.registry.invoke("propagation.from_comb_result.trigger_v056", ctx, {"result_id": g3["derived_id"], "result_payload": g3})
        receipts["steps"]["path_convergence"] = pconv
        receipts["steps"]["dim_compose"] = dim_comp
        receipts["steps"]["repr_path"] = rpath
        receipts["steps"]["method_compose"] = mcomp
        receipts["steps"]["riemann_ns"] = rns
        receipts["steps"]["history_link"] = hist
        receipts["steps"]["propagation_trigger"] = prop

        # 7. Campaign A-G, atomic delta write, manifest, idempotent replay & post-restart reuse
        q_res = eng.registry.invoke("campaign.v056_queue.resume_v056", ctx, {
            "v055_queue_path": str(V55_DIR / "UWG_V0.55_CONSOLIDATION_QUEUE.json"),
            "v056_queue_path": str(ART_DIR / "UWG_V0.56_CONSOLIDATION_QUEUE.json"),
        })
        w_res = eng.registry.invoke("campaign.v056_wave.step_v056", ctx, {
            "v056_queue_path": str(ART_DIR / "UWG_V0.56_CONSOLIDATION_QUEUE.json"),
            "waves": 4,
            "summary": {"combinatorial_executed": comb["executed_count"], "generations_executed": 3},
        })
        delta_entries = [
            eng.registry.invoke("capitalization.v056_delta_record.v056", ctx, {"entry_id": g3["derived_id"], "entry_type": "derived_gen3_v056", "depends_on": g3["premise_chain"], "payload": g3["result_payload"]})["entry"],
            eng.registry.invoke("capitalization.v056_delta_record.v056", ctx, {"entry_id": ho_rel["higher_order_id"], "entry_type": "higher_order_relation_v056", "depends_on": [ho_obj["object_id"]], "payload": ho_rel})["entry"],
            eng.registry.invoke("capitalization.v056_delta_record.v056", ctx, {"entry_id": stable_identifier("comb56", str(comb["executed_count"])), "entry_type": "combinatorial_batch_v056", "depends_on": [], "payload": comb["by_combination_type"]})["entry"],
        ]
        aw = eng.registry.invoke("capitalization.atomic_journal.write_v056", ctx, {"journal_path": j56, "entries": delta_entries})
        jdet = eng.registry.invoke("capitalization.incomplete_journal.detect_v056", ctx, {"journal_path": j56})
        man = eng.registry.invoke("persistence.v056_manifest.write_v056", ctx, {
            "manifest_path": str(ART_DIR / "UWG_V0.56_PERSISTENCE_MANIFEST.json"),
            "v053_db_path": str(V53_DB),
            "journals": [j54, j55, j56],
        })
        rver = eng.registry.invoke("campaign.v056_restart.verify_v056", ctx, {
            "manifest_path": str(ART_DIR / "UWG_V0.56_PERSISTENCE_MANIFEST.json"),
            "journals": [j54, j55, j56],
            "queue_path": str(ART_DIR / "UWG_V0.56_CONSOLIDATION_QUEUE.json"),
        })
        reuse_ver = eng.registry.invoke("capitalization.post_restart_reuse.verify_v056", ctx, {"journal_path": j56, "sample_id": g3["derived_id"]})
        receipts["steps"]["queue_resume"] = q_res
        receipts["steps"]["wave_step"] = w_res
        receipts["steps"]["atomic_write"] = aw
        receipts["steps"]["journal_integrity"] = jdet
        receipts["steps"]["manifest"] = man
        receipts["steps"]["restart_verify"] = rver
        receipts["steps"]["post_restart_reuse"] = reuse_ver

        # 8. Metrics & governance
        m_res = eng.registry.invoke("metrics.v056_distinct.compute_v056", ctx, {
            "stats": {
                "knowledge_deepened": 1,
                "new_relations": 0,
                "new_meta_relations": 1,
                "paths_composed": comb["by_combination_type"].get("path_path", 0),
                "comp_between_composed_paths": comb["by_combination_type"].get("path_path", 0),
                "new_derived_knowledge": 3,
                "derivation_generations_executed": 3,
                "premise_chain_max_depth": len(g3["premise_chain"]),
                "transformations_executed": len(dim_comp["composed_chain"]),
                "methods_composed": len(mcomp["composed_methods"]),
                "representations_connected": len(rpath["path"]),
                "useful_reactivations": len(prop["reactivation_targets"]),
                "propagation_results": len(prop["opened_explorations"]),
                "deepened_operations": 15,
            },
            "v053_db_path": str(V53_DB),
            "artifacts_dir": str(ART_DIR),
            "journals": [j54, j55, j56],
        })
        gov = eng.registry.invoke("governance.v056_invariants.verify_v056", ctx, {"v053_db_path": str(V53_DB)})
        descs = eng.registry.descriptors()
        v056_descs = [d for d in descs if d.get("version") == "0.56"]
    finally:
        eng.close()

    receipts["finished_at"] = utc_now()
    (ART_DIR / "UWG_V0.56_EXECUTION_RECEIPTS.json").write_text(json.dumps(receipts, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.56_COMBINATORIAL_EXPANSION_REPORT.json").write_text(json.dumps({
        "version": "0.56",
        "combinatorial_execute": comb,
        "higher_order_obj": ho_obj,
        "higher_order_rel": ho_rel,
        "path_convergence": pconv,
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.56_DERIVATION_GENERATIONS_REPORT.json").write_text(json.dumps({
        "version": "0.56",
        "generations": {"gen1": g1, "gen2": g2, "gen3": g3},
        "independence_guard": ind_guard,
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.56_PROPAGATION_REPORT.json").write_text(json.dumps({
        "version": "0.56",
        "propagation_trigger": prop,
        "restart_verify": rver,
        "post_restart_reuse": reuse_ver,
    }, indent=2, default=str), encoding="utf-8")
    (ART_DIR / "UWG_V0.56_FINAL_METRICS.json").write_text(json.dumps({
        "version": "V0.56",
        "execution_agent": "AGY",
        "generated_at": utc_now(),
        "baseline_contracts": 2271,
        "contracts_total": len(descs),
        "contracts_v056": len(v056_descs),
        "sqlite_patrimony": m_res.get("sqlite_patrimony"),
        "logical_patrimony": m_res.get("logical_patrimony"),
        "metrics": m_res.get("metrics"),
        "restart_verified": rver.get("restart_verified", False),
        "governance": gov,
        "freeze": "HOLD",
        "release": "HOLD",
    }, indent=2, default=str), encoding="utf-8")

    print(f"V0.56 exercise complete: contracts={len(descs)}, comb_exec={comb['executed_count']}, logical_distinct={m_res['logical_patrimony']['logical_distinct_objects']}, gen3_ok={g3['generation']==3}, restart_verified={rver.get('restart_verified')}")


if __name__ == "__main__":
    main()
