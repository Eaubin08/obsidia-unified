from __future__ import annotations

import json
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    db_path = tmp_path / "uwg_v056_test.sqlite3"
    eng = RuntimeEngine(db_path)
    ctx = RuntimeContext(eng.store, "v056-test")
    return eng, ctx, db_path


def test_v056_registers_60_contracts_total_2331_plus(tmp_path):
    eng, _, _ = _setup(tmp_path)
    try:
        descs = eng.registry.descriptors()
        v056 = [d for d in descs if d.get("version") == "0.56"]
        assert len(descs) >= 2331
        assert len(v056) == 60
    finally:
        eng.close()


def test_v056_unified_index_atomic_journal_and_idempotent_replay(tmp_path):
    eng, ctx, db_path = _setup(tmp_path)
    try:
        j56 = tmp_path / "uwg_v056_delta.jsonl"
        w1 = eng.registry.invoke("capitalization.atomic_journal.write_v056", ctx, {
            "journal_path": str(j56),
            "entries": [
                {"id": "d56-1", "type": "combinatorial_result", "source": "a", "target": "b", "properties": ["linear"], "invariants": ["energy"]},
                {"id": "d56-1", "type": "combinatorial_result", "source": "a", "target": "b"},
            ],
        })
        assert w1["atomic"] is True
        assert w1["written_count"] == 1

        det = eng.registry.invoke("capitalization.incomplete_journal.detect_v056", ctx, {"journal_path": str(j56)})
        assert det["clean"] is True
        assert det["valid_lines"] == 1

        idx = eng.registry.invoke("unified.index.build_v056", ctx, {"v053_db_path": str(db_path), "journals": [str(j56)]})
        assert idx["diff_objects_count"] == 1
        assert idx["index_ready"] is True

        res = eng.registry.invoke("unified.identity.resolve_v056", ctx, {"entity_id": "d56-1", "v053_db_path": str(db_path), "journals": [str(j56)]})
        assert res["found"] is True

        props = eng.registry.invoke("unified.properties.fetch_v056", ctx, {"entity_id": "d56-1", "v053_db_path": str(db_path), "journals": [str(j56)]})
        assert "energy" in props["invariants"]
    finally:
        eng.close()


def test_v056_combinatorial_higher_order_multigen_and_methods(tmp_path):
    eng, ctx, _ = _setup(tmp_path)
    try:
        k1 = {"id": "k-1", "domain": "physics", "invariants": ["energy"], "variables": ["v"], "properties": ["p"]}
        k2 = {"id": "k-2", "domain": "physics", "invariants": ["energy"], "conditions": ["inviscid"]}
        m1 = {"id": "m-1", "requires": ["v"]}
        p1 = {"node_ids": ["a", "b"], "predicates": ["P1"], "conditions": ["c1"], "provenances": ["s1"]}
        p2 = {"node_ids": ["b", "c"], "predicates": ["P2"], "conditions": ["c2"], "provenances": ["s2"]}

        comb = eng.registry.invoke("combinatorial.cross_type.execute_v056", ctx, {
            "knowledge_items": [k1, k2],
            "method_items": [m1],
            "path_items": [p1, p2],
            "repr_items": ["graph", "equation"],
            "max_outputs": 10,
        })
        assert comb["cartesian_blind_rejected"] is True
        assert comb["executed_count"] >= 3

        ho = eng.registry.invoke("higher_order.from_composed_rels.build_v056", ctx, {
            "composed_rel_a": "cr-1",
            "composed_rel_b": "cr-2",
            "rule_name": "conditional_meta_rule",
        })
        assert ho["built"] is True
        assert ho["transitivity_assumed"] is False
        assert ho["reciprocity_is_symmetry"] is False

        g1 = eng.registry.invoke("derivation.multi_gen.execute_v056", ctx, {
            "parent_records": [{"id": "src-1", "value": 10.0, "generation": 0}, {"id": "src-2", "value": 20.0, "generation": 0}],
            "operation": "mean",
            "conditions": ["same_scale"],
        })
        assert g1["generation"] == 1
        assert g1["result_payload"]["value"] == 15.0

        g2 = eng.registry.invoke("derivation.multi_gen.execute_v056", ctx, {
            "parent_records": [{"id": g1["derived_id"], "value": 15.0, "generation": 1, "premise_chain": g1["premise_chain"]}],
            "operation": "mean",
        })
        assert g2["generation"] == 2
        assert g2["self_justification_blocked"] is True

        ind = eng.registry.invoke("derivation.common_premises_independence.guard_v056", ctx, {"result_a": g1, "result_b": g2})
        assert ind["independent_confirmations"] is False

        mexec = eng.registry.invoke("method.composable_pair.execute_v056", ctx, {"method_a": "invariants", "method_b": "residuals", "record": k1})
        assert mexec["executed"] is True
        assert mexec["declared_only_rejected"] is True
    finally:
        eng.close()
