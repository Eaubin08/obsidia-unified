from __future__ import annotations

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    eng = RuntimeEngine(tmp_path / "uwg_v050_test.sqlite3", allowed_hosts={"en.wikipedia.org"})
    ctx = RuntimeContext(eng.store, "v050-test")
    return eng, ctx


def test_v050_registers_160_contracts(tmp_path):
    eng, _ = _setup(tmp_path)
    descs = eng.registry.descriptors()
    v050 = [d for d in descs if d.get("version") == "0.50"]
    assert len(descs) >= 1956
    assert len(v050) == 160


def test_v050_11_relations_property_tiers_and_math_physics(tmp_path):
    eng, ctx = _setup(tmp_path)
    prov = eng.registry.invoke("relation.eleven_classes.classify_v050", ctx, {"predicate": "EXTRACTED_FROM_SOURCE"})
    assert prov["relation_class"] == "provenance"
    assert prov["is_scientific_knowledge"] is False

    phys = eng.registry.invoke("relation.eleven_classes.classify_v050", ctx, {"predicate": "PHYSICAL_INTERACTS_WITH"})
    assert phys["relation_class"] == "physical"
    assert phys["is_scientific_knowledge"] is True

    tiers = eng.registry.invoke("concept.property_tier.distinguish_v050", ctx, {"concept_id": "c-water", "essential": ["H2O"], "contextual": ["liquid at 298K"], "observed": ["Cp=75.3 J/mol/K"]})
    assert tiers["tiers_distinct"] is True

    rev = eng.registry.invoke("math.problem_to_method.reverse_lookup_v050", ctx, {"problem_class": "navier_stokes"})
    assert "sobolev_embedding" in rev["applicable_methods"]

    adv = eng.registry.invoke("math.nonlinear_transfer.advection_v050", ctx, {"u_values": [0.0, 1.0, 0.5, 0.0], "dx": 0.1})
    assert adv["max_advection"] > 0

    heis = eng.registry.invoke("physics.quantum.uncertainty_heisenberg_v050", ctx, {"delta_x_m": 1e-10, "delta_p_kg_m_s": 1e-22})
    assert heis["satisfies_bound"] is True


def test_v050_chinese_four_axes_gap_methods_and_governance(tmp_path):
    eng, ctx = _setup(tmp_path)
    hz = eng.registry.invoke("language.chinese_four_axes.analyze_v050", ctx, {"character": "道", "formation": "compound_ideograph", "usage": "abstract_noun", "meaning": "way/principle", "pronunciation": "dào", "era": "Zhou"})
    assert hz["four_axes_distinct"] is True

    m4 = eng.registry.invoke("method.four_status.classify_v050", ctx, {"known": True, "applicable": True, "executed": False, "verified": False})
    assert m4["stage"] == "method_applicable"
    assert m4["is_verified"] is False

    gap = eng.registry.invoke("gap.twelve_step_chain.execute_v050", ctx, {"need_id": "n-50", "query": "entropy", "anchor_ids": []})
    assert gap["gap_closed"] is False
    assert gap["business_status"] == "PARTIAL_RESULT"

    gov = eng.registry.invoke("governance.v050_invariants.verify_v050", ctx, {})
    assert gov["kx108_authority"] == "UNCHANGED"
    assert gov["obsidia_rebuilt"] is False
