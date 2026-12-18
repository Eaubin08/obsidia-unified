from __future__ import annotations

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    eng = RuntimeEngine(tmp_path / "uwg_v044_test.sqlite3")
    ctx = RuntimeContext(eng.store, "v044-test")
    return eng, ctx


def test_v044_registers_80_contracts(tmp_path):
    eng, _ = _setup(tmp_path)
    descs = eng.registry.descriptors()
    v044 = [d for d in descs if d.get("version") == "0.44"]
    assert len(descs) >= 1156
    assert len(v044) == 80


def test_v044_core_dag_methods_and_capitalization(tmp_path):
    eng, ctx = _setup(tmp_path)
    dag = eng.registry.invoke("composition.dag.execute_v044", ctx, {
        "dag_id": "dag-test-1",
        "nodes": [
            {"id": "n1", "capability": "method.exponential_balance_v044", "payload": {"items": [{"scale": "micro", "value": 2.0}, {"scale": "macro", "value": 4.0}]}},
            {"id": "n2", "depends_on": ["n1"], "condition": {"from_node": "n1", "requires_key": "balanced_score"}, "capability": "interface.obsidia.bundle_v044", "payload": {"consumer": "obsidia", "record_ids": []}},
        ],
    })
    assert dag["executed"] == ["n1", "n2"]
    assert dag["partial_results"]["n1"]["invented_weights"] is False
    assert dag["partial_results"]["n2"]["kx108_unchanged"] is True

    compat = eng.registry.invoke("composition.compat.match_v044", ctx, {"source_capability": "science.chain.execute_v043", "target_capability": "confrontation.candidates.review_v043"})
    assert "source_capability" in compat

    eng.store.put_node({"id": "c-1", "domain": "physics", "epistemic_status": "source_attributed"}, "concept")
    eng.store.put_node({"id": "c-2", "domain": "physics", "epistemic_status": "source_attributed"}, "concept")
    inv = eng.registry.invoke("method.invariants_residuals.extract_v044", ctx, {"record_ids": ["c-1", "c-2"]})
    assert inv["invariants"]["domain"] == "physics"


def test_v044_science_math_and_physics(tmp_path):
    eng, ctx = _setup(tmp_path)
    sys_sol = eng.registry.invoke("science.system_equations.solve_v044", ctx, {"equations": ["x + y - 5", "x - y - 1"], "variables": ["x", "y"]})
    assert sys_sol["solutions"][0]["x"] == "3"

    calc = eng.registry.invoke("science.calculus.diff_integrate_v044", ctx, {"expression": "x**2", "variable": "x", "lower_limit": 0, "upper_limit": 3})
    assert calc["derivative"] == "2*x"
    assert abs(calc["definite_integral"] - 9.0) < 1e-6

    mat = eng.registry.invoke("science.matrix_spectral.analyze_v044", ctx, {"matrix": [[2.0, 0.0], [0.0, 3.0]]})
    assert abs(mat["determinant"] - 6.0) < 1e-6
    assert abs(mat["spectral_radius"] - 3.0) < 1e-6

    rk4 = eng.registry.invoke("science.ode.rk4_integrate_v044", ctx, {"rhs_expressions": ["-y"], "state_vars": ["y"], "initial_state": [1.0], "dt": 0.1, "steps": 5})
    assert rk4["bounded_ok"] is True

    hom = eng.registry.invoke("science.dimensional.homogeneity_v044", ctx, {"lhs_unit": "J", "rhs_unit": "kg * m**2 / s**2"})
    assert hom["homogeneous"] is True

    unc = eng.registry.invoke("science.uncertainty.propagate_v044", ctx, {"equation": "a * b", "values": {"a": 10.0, "b": 2.0}, "uncertainties": {"a": 0.1, "b": 0.2}})
    assert abs(unc["nominal_value"] - 20.0) < 1e-6

    sim = eng.registry.invoke("science.coupled_simulation.run_v044", ctx, {"mode": "harmonic_oscillator", "initial_state": {"x": 1.0, "v": 0.0}, "parameters": {"k": 1.0, "m": 1.0}, "dt": 0.01, "steps": 10})
    assert abs(sim["energy_or_mass_drift"]) < 1e-3

    pz = eng.registry.invoke("math.primes_zeta.explore_v044", ctx, {"limit_n": 30, "s_real": 2.0, "terms": 20})
    assert pz["prime_count"] == 10
    assert pz["proof_claimed"] is False

    re_num = eng.registry.invoke("physics.thermodynamics_fluid.evaluate_v044", ctx, {"density": 1000.0, "velocity": 0.5, "length": 0.01, "viscosity": 1e-3})
    assert re_num["reynolds_number"] == 5000.0


def test_v044_world_living_and_history_frieze(tmp_path):
    eng, ctx = _setup(tmp_path)
    bio = eng.registry.invoke("biology.obsidia_analogy.qualify_v044", ctx, {"bio_record_id": "ant-colony", "arch_concept": "swarm_memory"})
    assert bio["epistemic_status"] == "candidate_analogy"
    assert bio["is_computational_proof"] is False

    tier = eng.registry.invoke("interdisciplinary.epistemic_tier.classify_v044", ctx, {"has_provenance": False, "has_formal_isomorphism": True, "has_proof": False})
    assert tier["tier"] == "formal_correspondence"
    assert tier["auto_promoted_to_fact"] is False

    caus = eng.registry.invoke("history.causality.distinguish_v044", ctx, {"event_a_year": -3000, "event_b_year": -2500, "documented_influence": False})
    assert caus["relation_class"] == "succession"
    assert caus["causality_inferred_from_succession"] is False

    disc = eng.registry.invoke("history.science_discovery.record_v044", ctx, {
        "discovery": "Ideal Gas Law", "domain": "thermodynamics",
        "dates": {"phenomenon_date": "primordial", "observation_date": 1662, "formalization_date": 1834, "uwg_acquisition_date": 2026},
    })
    assert len(disc["distinct_dates_recorded"]) == 4
    assert disc["biographical_only"] is False

    fr = eng.registry.invoke("frieze.universal.construct_v044", ctx, {
        "label": "Origin of Writing & Quantification", "time_range": {"start": -3300, "end": -3000},
        "space": "Mesopotamia", "scale": "civilizational", "concepts": ["cuneiform"], "tree_ids": ["T12", "T21"],
    })
    assert fr["invented_weights"] is False
    assert "time_range" in fr["dimensions_populated"]
