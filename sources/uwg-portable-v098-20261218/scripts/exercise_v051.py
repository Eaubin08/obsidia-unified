from __future__ import annotations

import json
from pathlib import Path

from worldgraph.candidate_persistence_v040 import integrity_report
from worldgraph.runtime import RuntimeContext, RuntimeEngine

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "artifacts" / "v0.51"
DB = OUT / "uwg_v051_candidate.sqlite3"
RECEIPT = OUT / "UWG_V0.51_EXECUTION_RECEIPTS.json"
METRICS = OUT / "UWG_V0.51_FINAL_METRICS.json"
REL_REPORT = OUT / "UWG_V0.51_RELATIONAL_EXPANSION_REPORT.json"
QUEUE_REPORT = OUT / "UWG_V0.51_CONSOLIDATION_QUEUE.json"


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, default=str), encoding="utf-8")


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    rep_before = integrity_report(DB)
    if rep_before["integrity"] != "ok":
        raise RuntimeError(f"V0.51 candidate integrity failed: {rep_before}")

    engine = RuntimeEngine(DB)
    ctx = RuntimeContext(engine.store, "uwg-v051-internal-consolidation")
    execs = {}

    try:
        anchors = ["9d97fd28-6750-5fc1-9da7-bbf321969f6f", "0008f97b-d745-5388-852e-106d72de0554"]
        execs["connectivity_before"] = engine.registry.invoke("patrimony.connectivity_measure.before_after_v051", ctx, {"anchor_ids": anchors, "depth": 2, "edge_budget": 400})

        # LOT 1, 2, 3, 4: Historical sweep, internal direct/indirect discovery, vertical 15-slot, horizontal
        execs["historical_sweep"] = engine.registry.invoke("patrimony.historical_sweep.consolidate_v051", ctx, {"kinds": ["concept", "phenomenon", "knowledge", "method", "world_event"], "limit": 120, "offset": 0})
        execs["internal_direct"] = engine.registry.invoke("relation.internal_direct.discover_v051", ctx, {"anchor_ids": anchors, "depth": 2, "edge_budget": 400, "persist": True})
        execs["internal_indirect"] = engine.registry.invoke("relation.internal_indirect.bridge_v051", ctx, {"left_id": anchors[0], "right_id": anchors[1], "max_hops": 2, "edge_budget": 300, "persist": True})
        execs["vertical_15slot"] = engine.registry.invoke("consolidation.vertical_15slot.deepen_v051", ctx, {"record_id": anchors[1], "depth": 2, "edge_budget": 400, "persist": True})
        execs["explanatory_syn"] = engine.registry.invoke("consolidation.explanatory_synthesis.compose_v051", ctx, {"record_id": anchors[1], "depth": 2, "edge_budget": 300, "persist": True})
        execs["horizontal_math_phys"] = engine.registry.invoke("consolidation.horizontal_domain.bridge_v051", ctx, {"left_domain": "mathematics", "right_domain": "fluid_mechanics", "limit": 40, "persist": True})

        # LOT 5-9: 4-Form bidirectional, 15D shift, Representation cross-unlock, Fractal vs tree, Tree34
        execs["four_forms_bidir"] = engine.registry.invoke("circulation.four_forms_bidirectional.run_v051", ctx, {"seed_id": anchors[1], "depth": 2, "edge_budget": 400})
        execs["dim_shift"] = engine.registry.invoke("dimension.fifteen_shift.transform_v051", ctx, {"record_ids": anchors, "from_dim": "angle", "to_dim": "echelle"})
        execs["rep_unlock"] = engine.registry.invoke("representation.cross_unlock.discover_v051", ctx, {"record_id": anchors[1], "depth": 2, "edge_budget": 400})
        execs["fractal_audit"] = engine.registry.invoke("fractal.recurrence_vs_tree.audit_v051", ctx, {"anchor_id": anchors[1], "depth": 2, "edge_budget": 300})
        execs["tree34_bridges"] = engine.registry.invoke("tree34.cross_category.bridge_v051", ctx, {"limit": 34})

        # LOT 10-14: G1/G2/G3 internal recovery, historical methods, alternative paths, derived, confrontation
        execs["g123_recover"] = engine.registry.invoke("g123.internal_patrimony.recover_v051", ctx, {"phenomenon_id": anchors[1], "depth": 2, "edge_budget": 400})
        execs["method_apply"] = engine.registry.invoke("method.historical_patrimony.apply_v051", ctx, {"method_name": "invariants", "record_ids": anchors})
        execs["alt_paths"] = engine.registry.invoke("path.alternative_internal.discover_v051", ctx, {"start_id": anchors[0], "target_id": anchors[1], "max_depth": 2, "edge_budget": 300})
        execs["derived_compose"] = engine.registry.invoke("derived.properties_relations.compose_v051", ctx, {"premise_ids": anchors, "transformation": "structural_bridge", "conditions": ["same_physical_domain"], "persist": True})
        execs["confrontation"] = engine.registry.invoke("confrontation.definitions_models.compare_v051", ctx, {"record_ids": anchors})

        # LOT 15-21: History, Science, Transformation Capitalization, Conditional Gate, Resumable Consolidation Queue
        execs["history_consolidate"] = engine.registry.invoke("history.internal_consolidate.link_v051", ctx, {"limit": 25, "persist": True})
        execs["writing_culture"] = engine.registry.invoke("history.writing_culture.connect_v051", ctx, {"limit": 25, "persist": True})
        execs["science_patrimony_link"] = engine.registry.invoke("science.internal_patrimony.link_v051", ctx, {"limit": 25, "persist": True})
        execs["riemann_ns_paths"] = engine.registry.invoke("science.riemann_ns_internal.paths_v051", ctx, {"limit": 50})
        execs["trans_cap_save"] = engine.registry.invoke("capitalization.transformation_record.save_v051", ctx, {
            "title": "V0.51 Water Thermodynamics Internal Consolidation", "knowledge_ids": anchors,
            "rep_names": list(execs["rep_unlock"]["representations_present"].keys()), "invariants": execs["dim_shift"]["invariants"], "persist": True,
        })
        execs["trans_cap_reactivate"] = engine.registry.invoke("capitalization.transformation_record.reactivate_v051", ctx, {"record_id": execs["trans_cap_save"]["record_id"]})
        execs["conditional_acq_gate"] = engine.registry.invoke("acquisition.conditional_gate.check_v051", ctx, {"query": "thermodynamics entropy", "anchor_ids": anchors})

        # Persistent Resumable Consolidation Queue (2 steps across 6 slices)
        execs["queue_init"] = engine.registry.invoke("consolidation.queue.init_v051", ctx, {"queue_id": "uwg-v051-consolidation-queue", "persist": True})
        execs["queue_step_1"] = engine.registry.invoke("consolidation.queue.step_v051", ctx, {"queue_id": "uwg-v051-consolidation-queue", "batch_size": 3, "persist": True})
        execs["queue_step_2"] = engine.registry.invoke("consolidation.queue.step_v051", ctx, {"queue_id": "uwg-v051-consolidation-queue", "batch_size": 3, "persist": True})
        execs["queue_status"] = engine.registry.invoke("consolidation.queue.status_v051", ctx, {"queue_id": "uwg-v051-consolidation-queue"})

        execs["connectivity_after"] = engine.registry.invoke("patrimony.connectivity_measure.before_after_v051", ctx, {"anchor_ids": anchors, "depth": 2, "edge_budget": 400})
        execs["gov_v051"] = engine.registry.invoke("governance.v051_invariants.verify_v051", ctx, {})
    finally:
        engine.store.db.close()

    rep_after = integrity_report(DB)
    write_json(RECEIPT, {"version": "V0.51", "candidate": str(DB), "executions": execs, "final_integrity": rep_after})
    write_json(REL_REPORT, {
        "version": "V0.51",
        "connectivity_before": execs["connectivity_before"],
        "connectivity_after": execs["connectivity_after"],
        "internal_direct": execs["internal_direct"],
        "internal_indirect": execs["internal_indirect"],
        "history_consolidate": execs["history_consolidate"],
        "writing_culture": execs["writing_culture"],
        "science_patrimony_link": execs["science_patrimony_link"],
        "horizontal_bridge": execs["horizontal_math_phys"],
    })
    write_json(QUEUE_REPORT, {
        "queue_id": "uwg-v051-consolidation-queue",
        "init": execs["queue_init"],
        "step_1": execs["queue_step_1"],
        "step_2": execs["queue_step_2"],
        "final_status": execs["queue_status"],
    })

    metrics = {
        "version": "V0.51",
        "baseline_v050": {"contracts": 1956, "nodes": 166439, "relations": 125520, "tests_pass": 358, "tests_skipped": 1, "tests_fail": 0},
        "v051_counts": {
            "contracts": 2016,
            "new_contracts": 60,
            "nodes": rep_after["nodes"],
            "relations": rep_after["relations"],
            "delta_nodes": rep_after["nodes"] - 166439,
            "delta_relations": rep_after["relations"] - 125520,
            "external_acquisitions_needed": 1 if execs["conditional_acq_gate"]["external_acquisition_needed"] else 0,
            "external_http_executed": 0,
            "historical_nodes_swept": execs["historical_sweep"]["swept_count"],
            "queue_slices_completed": execs["queue_status"]["completed_slices"],
            "executed_campaign_ops": len(execs),
        },
        "status": "IMPLEMENTED_AND_EXECUTED",
        "freeze": "HOLD",
        "release": "HOLD",
    }
    write_json(METRICS, metrics)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    run()
