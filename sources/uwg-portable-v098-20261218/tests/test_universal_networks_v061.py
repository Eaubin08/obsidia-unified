from __future__ import annotations

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    db_path = tmp_path / "uwg_v061_test.sqlite3"
    eng = RuntimeEngine(db_path)
    ctx = RuntimeContext(eng.store, "v061-test")
    return eng, ctx, db_path


def test_v061_registers_24_contracts_total_2563_plus(tmp_path):
    eng, _, _ = _setup(tmp_path)
    try:
        descs = eng.registry.descriptors()
        v061 = [d for d in descs if d.get("version") == "0.61"]
        assert len(descs) >= 2563
        assert len(v061) == 24
    finally:
        eng.close()


def test_v061_networks_mechanisms_set_relations_and_law_calc(tmp_path):
    eng, ctx, db_path = _setup(tmp_path)
    try:
        eng.store.put_node({"id": "c61-1", "domain": "fluid_mechanics", "invariants": ["kelvin"]}, "concept")
        eng.store.put_node({"id": "c61-2", "domain": "fluid_mechanics", "invariants": ["kelvin"]}, "concept")

        net = eng.registry.invoke("network.conceptual_deep.build_v061", ctx, {
            "canonical_db": str(db_path),
            "concept_ids": ["c61-1", "c61-2"],
            "persist": True,
        })
        assert net["edges_built"] == 1
        assert net["lexical_only_rejected"] is True
        assert net["neighbor_copy_blocked"] is True

        m1 = eng.registry.invoke("mechanism.extract_structured.v061", ctx, {
            "record": {"id": "m-1", "inputs": ["vorticity"], "outputs": ["energy_cascade"], "laws": ["navier_stokes"]},
        })
        m2 = eng.registry.invoke("mechanism.extract_structured.v061", ctx, {
            "record": {"id": "m-2", "inputs": ["energy_cascade"], "outputs": ["viscous_dissipation"], "laws": ["kolmogorov"]},
        })
        mc = eng.registry.invoke("mechanism.compose_compatible.run_v061", ctx, {
            "canonical_db": str(db_path),
            "mechanisms": [m1, m2],
            "persist": True,
        })
        assert mc["composed_count"] == 1
        assert mc["causality_from_succession_rejected"] is True

        srel = eng.registry.invoke("relations.set_to_set.build_v061", ctx, {
            "canonical_db": str(db_path),
            "set_a_ids": ["c61-1", "c61-2"],
            "set_b_ids": ["m-1", "m-2"],
            "relation_type": "mechanism_grounding",
            "rule_name": "shared_fluid_invariants",
            "persist": True,
        })
        assert srel["persisted"] is True
        assert srel["reciprocity_is_symmetry"] is False
        assert srel["transitivity_assumed"] is False

        calc = eng.registry.invoke("derived.scientific_law_calc.exec_v061", ctx, {
            "canonical_db": str(db_path),
            "premises": ["c61-1", "c61-2"],
            "persist": True,
        })
        assert calc["executed"] is True
        assert calc["empirical_validation_claimed"] is False
        assert calc["epistemic_status"] == "calculated_result"
        assert calc["result_value"] > 0
    finally:
        eng.close()
