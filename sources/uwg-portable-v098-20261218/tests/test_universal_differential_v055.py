from __future__ import annotations

import json
from worldgraph.contracts import RelationRecord, stable_identifier
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    db_path = tmp_path / "uwg_v055_test.sqlite3"
    eng = RuntimeEngine(db_path)
    ctx = RuntimeContext(eng.store, "v055-test")
    return eng, ctx, db_path


def test_v055_registers_60_contracts_total_2271_plus(tmp_path):
    eng, _, _ = _setup(tmp_path)
    try:
        descs = eng.registry.descriptors()
        v055 = [d for d in descs if d.get("version") == "0.55"]
        assert len(descs) >= 2271
        assert len(v055) == 60
    finally:
        eng.close()


def test_v055_logical_view_replay_and_recursive_paths(tmp_path):
    eng, ctx, db_path = _setup(tmp_path)
    try:
        j54 = tmp_path / "j54.jsonl"
        j55 = tmp_path / "j55.jsonl"
        j54.write_text(json.dumps({"id": "d54-1", "type": "path_comp"}) + "\n", encoding="utf-8")
        j55.write_text(json.dumps({"id": "d55-1", "type": "derived_comp", "depends_on": ["d54-1"]}) + "\n", encoding="utf-8")

        lv = eng.registry.invoke("differential.logical_view.build_v055", ctx, {
            "v053_db_path": str(db_path),
            "v054_journal_path": str(j54),
            "v055_journal_path": str(j55),
        })
        assert lv["v054_delta_count"] == 1
        assert lv["v055_delta_count"] == 1
        assert lv["manifest_only_rejected"] is True

        rep = eng.registry.invoke("differential.replay_deterministic.run_v055", ctx, {"journals": [str(j54), str(j55)]})
        assert rep["replayed_count"] == 2
        assert rep["manifest_only"] is False

        ca = {"node_ids": ["a", "b", "c"], "predicates": ["P1", "P2"], "conditions": ["c1"], "provenances": ["s1"], "composition_depth": 2}
        cb = {"node_ids": ["c", "d", "e"], "predicates": ["P3", "P4"], "conditions": ["c2"], "provenances": ["s2"], "composition_depth": 2}
        rc = eng.registry.invoke("path.compose_composed.run_v055", ctx, {"composed_a": ca, "composed_b": cb, "composition_rule": "recursive_chain_v055"})
        assert rc["composed"] is True
        assert rc["depth_level"] == 4
        assert rc["topological_concat_rejected"] is True

        guard = eng.registry.invoke("path.logical_vs_concat_guard.v055", ctx, {"has_rule": False, "conditions_compatible": True})
        assert guard["valid_intellectual_composition"] is False
    finally:
        eng.close()


def test_v055_meta_relations_derived_from_derived_and_propagation(tmp_path):
    eng, ctx, _ = _setup(tmp_path)
    try:
        e1 = RelationRecord(id=stable_identifier("e55", "x", "y"), subject_id="x", object_id="y", participants=["x", "y"], predicate="DRIVES", epistemic_status="derived")
        e2 = RelationRecord(id=stable_identifier("e55", "y", "x"), subject_id="y", object_id="x", participants=["y", "x"], predicate="DAMPENS", epistemic_status="derived")
        eng.store.put_edge(e1)
        eng.store.put_edge(e2)

        meta = eng.registry.invoke("meta_relation.twelve_ops.analyze_v055", ctx, {"relation_a": e1.id, "relation_b": e2.id, "conditions": ["c1"]})
        assert "reciprocal" in meta["detected_relations"]
        assert meta["reciprocity_is_symmetry"] is False
        assert meta["transitivity_assumed"] is False

        d2d = eng.registry.invoke("derived.from_derived.compose_v055", ctx, {
            "derived_inputs": [{"id": "d54-a", "result_value": 4.0}, {"id": "d54-b", "result_value": 6.0}],
            "source_inputs": ["src-1"],
            "method_name": "mean_aggregation",
            "conditions": ["same_units"],
        })
        assert d2d["executed"] is True
        assert d2d["result_payload"]["aggregated_numeric"] == 5.0
        assert d2d["self_justification_blocked"] is True

        anti_sj = eng.registry.invoke("derived.anti_self_justify.guard_v055", ctx, {"derived_id": "d-1", "premise_ids": ["d-1", "d-0"]})
        assert anti_sj["valid"] is False
        assert anti_sj["self_justified"] is True

        prop = eng.registry.invoke("propagation.from_composition.trigger_v055", ctx, {"composition_id": d2d["derived_id"], "composition_payload": d2d})
        assert prop["intellectual_gain"] is True

        mguard = eng.registry.invoke("method.executed_vs_declared.guard_v055", ctx, {"method_name": "invariants", "has_execution_output": False})
        assert mguard["counted_as_executed"] is False
    finally:
        eng.close()
