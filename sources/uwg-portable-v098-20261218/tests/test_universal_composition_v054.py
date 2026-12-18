from __future__ import annotations

from worldgraph.contracts import RelationRecord, stable_identifier
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    db_path = tmp_path / "uwg_v054_test.sqlite3"
    eng = RuntimeEngine(db_path)
    ctx = RuntimeContext(eng.store, "v054-test")
    return eng, ctx, db_path


def test_v054_registers_60_contracts_total_2211_plus(tmp_path):
    eng, _, _ = _setup(tmp_path)
    try:
        descs = eng.registry.descriptors()
        v054 = [d for d in descs if d.get("version") == "0.54"]
        assert len(descs) >= 2211
        assert len(v054) == 60
    finally:
        eng.close()


def test_v054_disk_guard_economic_manifest_and_path_compose(tmp_path):
    eng, ctx, db_path = _setup(tmp_path)
    try:
        guard_blocked = eng.registry.invoke("persistence.heavy_write_guard.check_v054", ctx, {
            "target_dir": str(tmp_path),
            "estimated_bytes": 10_000_000_000_000,
        })
        assert guard_blocked["allowed"] is False

        man = eng.registry.invoke("persistence.differential_manifest.build_v054", ctx, {
            "baseline_db": str(db_path),
            "delta_records": [{"id": "delta-1", "type": "path_composition"}],
            "manifest_dir": str(tmp_path / "man54"),
        })
        assert man["reconstructible"] is True
        assert man["delta_count"] == 1

        j_res = eng.registry.invoke("persistence.differential_journal.append_v054", ctx, {
            "journal_path": str(tmp_path / "man54" / "delta.jsonl"),
            "entries": [{"id": "delta-1", "kind": "composed_path"}],
        })
        assert j_res["appended_count"] == 1

        pa = {"node_ids": ["n1", "n2"], "predicates": ["P1"], "conditions": ["c1"], "provenances": ["s1"]}
        pb = {"node_ids": ["n2", "n3"], "predicates": ["P2"], "conditions": ["c2"], "provenances": ["s2"]}
        comp = eng.registry.invoke("path.compose_justified.run_v054", ctx, {
            "path_a": pa,
            "path_b": pb,
            "composition_rule": "aligned_causal_chain",
        })
        assert comp["composed"] is True
        assert comp["composed_path"]["node_ids"] == ["n1", "n2", "n3"]
        assert comp["topological_is_logical"] is False

        cls = eng.registry.invoke("path.complementary_opposing.classify_v054", ctx, {"path_a": pa, "path_b": pb})
        assert cls["relation_type"] == "bifurcating_or_shared_hub"
    finally:
        eng.close()


def test_v054_meta_relations_derived_exec_and_governance(tmp_path):
    eng, ctx, _ = _setup(tmp_path)
    try:
        e1 = RelationRecord(id=stable_identifier("e54", "a", "b"), subject_id="a", object_id="b", participants=["a", "b"], predicate="DRIVES", epistemic_status="derived")
        e2 = RelationRecord(id=stable_identifier("e54", "b", "a"), subject_id="b", object_id="a", participants=["b", "a"], predicate="MODULATES", epistemic_status="derived")
        eng.store.put_edge(e1)
        eng.store.put_edge(e2)

        meta = eng.registry.invoke("meta_relation.full_taxonomy.analyze_v054", ctx, {"relation_a": e1.id, "relation_b": e2.id})
        assert "reciprocal" in meta["classifications"]
        assert meta["reciprocity_is_symmetry"] is False
        assert meta["transitivity_assumed"] is False

        num = eng.registry.invoke("derived.execute_numeric_symbolic.v054", ctx, {"values": [2.0, 4.0, 6.0], "operation": "mean", "units": "m/s"})
        assert num["executed"] is True
        assert num["result_value"] == 4.0

        guard = eng.registry.invoke("derived.intent_vs_executed.guard_v054", ctx, {"transformation_executed": False, "has_result_payload": False})
        assert guard["valid_derived"] is False

        gov = eng.registry.invoke("governance.v054_invariants.verify_v054", ctx, {})
        assert gov["all_passed"] is True
    finally:
        eng.close()
