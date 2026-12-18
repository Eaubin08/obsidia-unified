from __future__ import annotations

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    db_path = tmp_path / "uwg_v060_test.sqlite3"
    eng = RuntimeEngine(db_path)
    ctx = RuntimeContext(eng.store, "v060-test")
    return eng, ctx, db_path


def test_v060_registers_28_contracts_total_2539_plus(tmp_path):
    eng, _, _ = _setup(tmp_path)
    try:
        descs = eng.registry.descriptors()
        v060 = [d for d in descs if d.get("version") == "0.60"]
        assert len(descs) >= 2539
        assert len(v060) == 28
    finally:
        eng.close()


def test_v060_conceptual_phenomenon_crystallization_and_multi_angle(tmp_path):
    eng, ctx, db_path = _setup(tmp_path)
    try:
        eng.store.put_node({
            "id": "c60-1",
            "domain": "fluid_mechanics",
            "properties": ["incompressible", "rotational"],
            "conditions": ["high_reynolds"],
            "invariants": ["kelvin_circulation"],
            "mechanisms": ["vortex_stretching"],
        }, "concept")
        eng.store.put_node({
            "id": "p60-1",
            "domain": "fluid_mechanics",
            "constituents": ["fluid_parcel"],
            "states": ["laminar", "turbulent"],
            "variables": ["velocity", "pressure"],
            "interactions": ["viscous_shear"],
            "laws": ["navier_stokes"],
            "mechanisms": ["energy_cascade"],
        }, "phenomenon")

        cc = eng.registry.invoke("concept.crystallize_deep.run_v060", ctx, {"canonical_db": str(db_path), "concept_id": "c60-1", "persist": True})
        assert cc["crystal_id"] is not None
        assert "kelvin_circulation" in cc["invariants"]
        assert cc["source_fragments_preserved"] is True

        pr = eng.registry.invoke("phenomenon.reconstruct_g123.run_v060", ctx, {"canonical_db": str(db_path), "phenomenon_id": "p60-1", "persist": True})
        assert pr["crystal_id"] is not None
        assert pr["brody_reconstructed"] is False
        assert "observations" in pr["missing_components"]

        tp = eng.registry.invoke("phenomenon.tier_passage_exec.v060", ctx, {"g1_g2_g3": pr["g1_g2_g3"], "target_tier": "calculable"})
        assert tp["passage_allowed"] is True

        mrel = eng.registry.invoke("relation.multi_angle_simultaneous.build_v060", ctx, {
            "canonical_db": str(db_path),
            "left_id": "c60-1",
            "right_id": "p60-1",
            "angles": ["conceptual", "physical", "methodological"],
            "basis": ["shared_domain_mechanisms"],
            "conditions": ["incompressible"],
            "persist": True,
        })
        assert mrel["relations_built"] == 3
        assert mrel["lexical_only_rejected"] is True

        pconv = eng.registry.invoke("path.multi_path_converge.compare_v060", ctx, {
            "paths": [
                {"node_ids": ["a", "b"], "premises": ["src-1"]},
                {"node_ids": ["c", "b"], "premises": ["src-1"]},
            ],
            "target_id": "b",
        })
        assert pconv["routes_count"] == 2
        assert pconv["independent_confirmations"] is False

        sci = eng.registry.invoke("derived.execute_scientific_calc.v060", ctx, {
            "canonical_db": str(db_path),
            "values": [3.0, 4.0],
            "operation": "l2_energy_mean",
            "premises": ["p60-1"],
            "persist": True,
        })
        assert sci["executed"] is True
        assert sci["result_value"] == 12.5
        assert sci["proof_claimed"] is False
    finally:
        eng.close()
