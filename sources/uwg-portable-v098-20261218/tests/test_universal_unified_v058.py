from __future__ import annotations

import json
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    db_path = tmp_path / "uwg_v058_test.sqlite3"
    eng = RuntimeEngine(db_path)
    ctx = RuntimeContext(eng.store, "v058-test")
    return eng, ctx, db_path


def test_v058_registers_60_contracts_total_2451_plus(tmp_path):
    eng, _, _ = _setup(tmp_path)
    try:
        descs = eng.registry.descriptors()
        v058 = [d for d in descs if d.get("version") == "0.58"]
        assert len(descs) >= 2451
        assert len(v058) == 60
        chk = eng.registry.invoke("canonical.registry_2391_plus.check_v058", RuntimeContext(eng.store, "chk"), {})
        assert chk["continuity_ok"] is True
        assert chk["v057_present"] is True
    finally:
        eng.close()


def test_v058_relations_conflicts_derivations_and_guards(tmp_path):
    eng, ctx, db_path = _setup(tmp_path)
    try:
        eng.store.put_node({"id": "u58-a", "domain": "physics", "invariants": ["energy"], "mechanisms": ["wave"]}, "concept")
        eng.store.put_node({"id": "u58-b", "domain": "physics", "invariants": ["energy"], "mechanisms": ["wave"]}, "phenomenon")

        weak = eng.registry.invoke("relation.substantial_typed.build_v058", ctx, {
            "left_id": "u58-a",
            "right_id": "u58-b",
            "category": "physical",
            "basis": ["lexical_only"],
            "canonical_db": str(db_path),
            "persist": True,
        })
        assert weak["persisted"] is False
        assert weak["lexical_or_provenance_only_rejected"] is True

        strong = eng.registry.invoke("relation.substantial_typed.build_v058", ctx, {
            "left_id": "u58-a",
            "right_id": "u58-b",
            "category": "physical",
            "basis": ["shared_invariants"],
            "conditions": ["closed_system"],
            "canonical_db": str(db_path),
            "persist": True,
        })
        assert strong["persisted"] is True

        ho = eng.registry.invoke("meta_relation.higher_order.build_v058", ctx, {
            "canonical_db": str(db_path),
            "edge_ids": [strong["relation_id"], "e-other"],
            "persist": True,
        })
        assert ho["meta_built"] == 1
        assert ho["transitivity_assumed"] is False
        assert ho["reciprocity_is_symmetry"] is False

        gen5 = eng.registry.invoke("derivation.gen5_extend.execute_v058", ctx, {
            "canonical_db": str(db_path),
            "parent_ids": ["u58-a", "u58-b"],
            "operation": "gen5_test",
            "conditions": ["closed_system"],
            "persist": True,
        })
        assert gen5["generation"] == 5
        assert gen5["persisted"] is True
        assert gen5["self_justification_blocked"] is True

        cls = eng.registry.invoke("conflicts.eight_way_classify.run_v058", ctx, {
            "conflicts": [{"id": "c-1", "kind": "world_event", "historical_db": "v030"}],
            "canonical_db": str(db_path),
        })
        assert cls["qualified_count"] == 1
        assert cls["auto_merged"] is False

        no_copy = eng.registry.invoke("storage.v058_no_copy_audit.v058", ctx, {"v058_dir": str(tmp_path / "empty_v058")})
        assert no_copy["clean"] is True
    finally:
        eng.close()
