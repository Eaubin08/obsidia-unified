from __future__ import annotations

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    db_path = tmp_path / "uwg_v059_test.sqlite3"
    eng = RuntimeEngine(db_path)
    ctx = RuntimeContext(eng.store, "v059-test")
    return eng, ctx, db_path


def test_v059_registers_60_contracts_total_2511_plus(tmp_path):
    eng, _, _ = _setup(tmp_path)
    try:
        descs = eng.registry.descriptors()
        v059 = [d for d in descs if d.get("version") == "0.59"]
        assert len(descs) >= 2511
        assert len(v059) == 60
    finally:
        eng.close()


def test_v059_fractal_propagation_relations_and_guards(tmp_path):
    eng, ctx, db_path = _setup(tmp_path)
    try:
        eng.store.put_node({"id": "f59-a", "domain": "fluid_mechanics", "invariants": ["kelvin"], "mechanisms": ["vortex"]}, "concept")
        eng.store.put_node({"id": "f59-b", "domain": "fluid_mechanics", "invariants": ["kelvin"], "mechanisms": ["vortex"]}, "phenomenon")

        nav = eng.registry.invoke("fractal.scale_navigate.run_v059", ctx, {
            "canonical_db": str(db_path),
            "anchor_id": "f59-a",
            "direction": "global_to_local",
        })
        assert len(nav["levels_traversed"]) == 9
        assert nav["ordinary_tree_is_fractal"] is False

        fguard = eng.registry.invoke("fractal.invariants_vs_tree.guard_v059", ctx, {
            "has_scale_invariance_evidence": False,
            "is_tree_only": True,
        })
        assert fguard["demonstrated_fractal"] is False
        assert fguard["ordinary_tree_only"] is True

        rel = eng.registry.invoke("relation.twelve_typed_build.v059", ctx, {
            "left_id": "f59-a",
            "right_id": "f59-b",
            "category": "physical",
            "basis": ["shared_invariants"],
            "conditions": ["inviscid"],
            "canonical_db": str(db_path),
            "persist": True,
        })
        assert rel["persisted"] is True

        weak = eng.registry.invoke("relation.twelve_typed_build.v059", ctx, {
            "left_id": "f59-a",
            "right_id": "f59-b",
            "category": "physical",
            "basis": ["it_metadata"],
            "canonical_db": str(db_path),
            "persist": True,
        })
        assert weak["persisted"] is False

        ho = eng.registry.invoke("meta_relation.ten_ops_higher.build_v059", ctx, {
            "canonical_db": str(db_path),
            "edge_ids": [rel["relation_id"], "e-other"],
            "persist": True,
        })
        assert ho["meta_built"] == 1
        assert ho["reciprocity_is_symmetry"] is False
        assert ho["transitivity_assumed"] is False

        dmulti = eng.registry.invoke("derived.compose_multi_inputs.run_v059", ctx, {
            "canonical_db": str(db_path),
            "inputs_by_type": {"concepts": ["f59-a"], "relations": [rel["relation_id"]]},
            "operation": "fractal_synthesis",
            "conditions": ["inviscid"],
            "persist": True,
        })
        assert dmulti["persisted"] is True

        anti_sj = eng.registry.invoke("derived.anti_self_justify_and_shared.guard_v059", ctx, {
            "derived_id": dmulti["derived_id"],
            "result_a": dmulti,
            "result_b": dmulti,
        })
        assert anti_sj["independent_confirmations"] is False

        ao = eng.registry.invoke("propagation.anti_ouroboros_trace.guard_v059", ctx, {
            "new_intellectual_gain": 0,
            "trace_only_steps": 3,
        })
        assert ao["anti_ouroboros_triggered"] is True
        assert ao["allow_continue"] is False
    finally:
        eng.close()
