"""Exercise COMPLÉMENT V0.52 (15 structural deepening contracts) on uwg_v052_candidate.sqlite3."""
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
    eng = RuntimeEngine(CANDIDATE_DB)
    deep_receipts: dict = {"version": "0.52-deepening", "started_at": utc_now(), "steps": {}}
    try:
        ctx = RuntimeContext(eng.store, "uwg-v052-deepening")
        descs = eng.registry.descriptors()
        v052_descs = [d for d in descs if d.get("version") == "0.52"]

        # Find persisted nodes with rich knowledge payloads (mechanisms, properties, laws, invariants)
        rows = eng.store.db.execute(
            "SELECT id, kind, payload FROM nodes WHERE kind IN ('concept','phenomenon','law','knowledge','assertion','scientific_model') ORDER BY updated_at DESC LIMIT 300"
        ).fetchall()
        rich_ids: list[str] = []
        for rid, kind, raw in rows:
            if not raw:
                continue
            try:
                pl = json.loads(raw)
            except Exception:
                continue
            if any(pl.get(k) for k in ("mechanisms", "properties", "laws", "invariants", "variables", "conditions")):
                rich_ids.append(str(rid))
            if len(rich_ids) >= 30:
                break

        # 1. Separate knowledge vs metadata
        if rich_ids:
            deep_receipts["steps"]["knowledge_vs_metadata"] = eng.registry.invoke(
                "content.knowledge_vs_metadata.separate_v052", ctx, {"record_id": rich_ids[0]}
            )

        # 2. Non-destructive qualification of V0.51 relations
        deep_receipts["steps"]["v051_status_qualify"] = eng.registry.invoke(
            "relation.v051_status_qualify.v052", ctx, {"limit": 200, "persist": True}
        )

        # 3. Substantial relation construction among compatible pairs
        built_rels: list[str] = []
        for i in range(min(len(rich_ids), 15)):
            for j in range(i + 1, min(len(rich_ids), 15)):
                res = eng.registry.invoke("relation.substantial_construct.v052", ctx, {
                    "left_id": rich_ids[i],
                    "right_id": rich_ids[j],
                    "persist": True,
                })
                if res.get("persisted") and res.get("relation_id"):
                    built_rels.append(res["relation_id"])
                if len(built_rels) >= 12:
                    break
            if len(built_rels) >= 12:
                break
        deep_receipts["steps"]["substantial_relations_built"] = built_rels

        # 4. Second-level meta-relation & authorized compose on real edges
        edge_rows = eng.store.db.execute("SELECT id FROM edges ORDER BY rowid DESC LIMIT 10").fetchall()
        edge_ids = [str(r[0]) for r in edge_rows]
        if len(edge_ids) >= 2:
            deep_receipts["steps"]["second_level_deep"] = eng.registry.invoke(
                "meta_relation.second_level_deep.v052", ctx, {"relation_a": edge_ids[0], "relation_b": edge_ids[1], "persist": True}
            )
            deep_receipts["steps"]["authorized_compose"] = eng.registry.invoke(
                "meta_relation.authorized_compose.v052", ctx, {"relation_a": edge_ids[0], "relation_b": edge_ids[1], "rule_name": "conditional_chain_v052"}
            )

        # 5. Complete explicit path & reuse compare
        if len(rich_ids) >= 2:
            deep_receipts["steps"]["complete_explicit_path"] = eng.registry.invoke(
                "path.complete_explicit.build_v052", ctx, {"source_id": rich_ids[0], "target_id": rich_ids[1], "max_depth": 3}
            )

        # 6. Executed 15D content transform, fragment ownership, vertical deep synth, structural convergence, executed derived transform
        if rich_ids:
            deep_receipts["steps"]["content_transform_15d"] = eng.registry.invoke(
                "dimension.content_transform.execute_v052", ctx, {"record_id": rich_ids[0], "target_dimension": "scale", "target_value": "macro", "persist": True}
            )
            deep_receipts["steps"]["fragment_ownership"] = eng.registry.invoke(
                "concept.fragment_ownership_verify.v052", ctx, {"concept_id": rich_ids[0], "candidate_ids": rich_ids[1:6]}
            )
            deep_receipts["steps"]["vertical_deep_synth"] = eng.registry.invoke(
                "concept.vertical_deep_synth.v052", ctx, {"concept_id": rich_ids[0], "persist": True}
            )
        if len(rich_ids) >= 2:
            deep_receipts["steps"]["structural_convergence"] = eng.registry.invoke(
                "convergence.structural_extract_compare.v052", ctx, {"left_id": rich_ids[0], "right_id": rich_ids[1]}
            )
            deep_receipts["steps"]["executed_derived_transform"] = eng.registry.invoke(
                "derived.execute_transformation.run_v052", ctx, {
                    "premise_ids": rich_ids[:2],
                    "transformation_type": "invariant_extraction",
                    "conditions": ["same_physical_regime"],
                    "persist": True,
                }
            )

        # 7. Wave A-G orchestration + reactivate on new edge + deepening audit
        q_row = eng.store.db.execute(
            "SELECT id FROM nodes WHERE kind = 'consolidation_wave_queue_v052' ORDER BY updated_at DESC LIMIT 1"
        ).fetchone()
        if q_row:
            qid = str(q_row[0])
            deep_receipts["steps"]["wave_a_to_g"] = eng.registry.invoke(
                "propagation.wave_a_to_g.orchestrate_v052", ctx, {"queue_id": qid, "waves_to_run": ["A", "B", "C", "D", "E", "F", "G"], "batch_size": 250}
            )
            if built_rels:
                deep_receipts["steps"]["reactivate_on_new_edge"] = eng.registry.invoke(
                    "propagation.reactivate_on_new_edge.v052", ctx, {"queue_id": qid, "new_relation_ids": built_rels[:5]}
                )

        deep_receipts["steps"]["deepening_audit"] = eng.registry.invoke(
            "governance.deepening_v052_audit.v052", ctx, {}
        )

        final_nodes = eng.store.db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        final_rels = eng.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    finally:
        eng.close()

    integ = integrity_report(CANDIDATE_DB)
    deep_receipts["finished_at"] = utc_now()
    deep_receipts["integrity"] = integ
    deep_receipts["final"] = {
        "nodes": final_nodes,
        "relations": final_rels,
        "contracts_total": len(descs),
        "contracts_v052": len(v052_descs),
    }

    (ART_DIR / "UWG_V0.52_DEEPENING_RECEIPTS.json").write_text(json.dumps(deep_receipts, indent=2, default=str), encoding="utf-8")

    # Update UWG_V0.52_FINAL_METRICS.json with updated counts
    metrics_path = ART_DIR / "UWG_V0.52_FINAL_METRICS.json"
    metrics = json.loads(metrics_path.read_text(encoding="utf-8")) if metrics_path.exists() else {}
    metrics.update({
        "contracts_total": len(descs),
        "contracts_v052": len(v052_descs),
        "final_nodes": final_nodes,
        "node_delta": final_nodes - int(metrics.get("baseline_nodes") or 166444),
        "final_relations": final_rels,
        "relation_delta": final_rels - int(metrics.get("baseline_relations") or 125603),
        "substantial_relations_built": len(built_rels),
        "integrity": integ.get("integrity"),
        "deepening_completed_at": utc_now(),
    })
    metrics_path.write_text(json.dumps(metrics, indent=2, default=str), encoding="utf-8")
    print(f"V0.52 deepening complete: nodes={final_nodes}, rels={final_rels}, substantial_built={len(built_rels)}, contracts={len(descs)}, integrity={integ.get('integrity')}")


if __name__ == "__main__":
    main()
