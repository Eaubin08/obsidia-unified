from __future__ import annotations

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    eng = RuntimeEngine(tmp_path / "uwg_v045_test.sqlite3")
    ctx = RuntimeContext(eng.store, "v045-test")
    return eng, ctx


def test_v045_registers_100_contracts(tmp_path):
    eng, _ = _setup(tmp_path)
    descs = eng.registry.descriptors()
    v045 = [d for d in descs if d.get("version") == "0.45"]
    assert len(descs) >= 1256
    assert len(v045) == 100


def test_v045_obsidia_math_physics_bio_cognition(tmp_path):
    eng, ctx = _setup(tmp_path)
    zeta = eng.registry.invoke("obsidia.math.zeta_functional.evaluate_v045", ctx, {"s_real": 2.0, "s_imag": 0.0, "terms": 50, "prime_limit": 30})
    assert zeta["proof_claimed"] is False
    assert abs(zeta["partial_sum"]["real"] - 1.625) < 0.05

    ns = eng.registry.invoke("obsidia.physics.navier_stokes.terms_v045", ctx, {"rho": 1000.0, "mu": 1e-3, "u_scale": 1.0, "L_scale": 0.01})
    assert ns["reynolds_number"] == 10000.0
    assert ns["regularity_solved"] is False

    fdim = eng.registry.invoke("obsidia.math.fractal_dimension.compute_v045", ctx, {"scales": [1.0, 0.5, 0.25], "counts": [1.0, 2.0, 4.0]})
    assert abs(fdim["estimated_dimension"] - 1.0) < 1e-6

    ent = eng.registry.invoke("obsidia.physics.information_entropy.compute_v045", ctx, {"probabilities": [0.5, 0.5], "base": 2.0})
    assert abs(ent["shannon_entropy"] - 1.0) < 1e-6

    swarm = eng.registry.invoke("obsidia.bio.swarm_selforg.model_v045", ctx, {"species_or_system": "Ant Colony", "mechanisms": ["stigmergy"]})
    assert swarm["bio_analogy_is_proof"] is False

    pack = eng.registry.invoke("acquisition.substantive_pack.ingest_v045", ctx, {
        "domain": "complex_analysis", "title": "Cauchy Integral Theorem",
        "definitions": ["Holomorphic function"], "equations": ["oint f(z) dz = 0"],
        "conditions": ["Simply connected domain"], "exceptions": ["Isolated singularities"],
    })
    assert pack["raw_text_retained"] is False


def test_v045_history_convergence_and_composition(tmp_path):
    eng, ctx = _setup(tmp_path)
    kh = eng.registry.invoke("history.knowledge.problem_to_revision_v045", ctx, {
        "title": "Thermodynamics", "domain": "physics", "initial_problem": "Heat engine efficiency",
        "observations": ["Calorimetry"], "formalisms": ["dS >= dQ/T"], "revisions": ["Statistical mechanics"],
    })
    assert kh["completeness"] > 0.2

    st = eng.registry.invoke("history.knowledge.seven_temporalities_v045", ctx, {
        "subject": "Entropy", "phenomenon_date": "primordial", "observation_date": 1824,
        "description_date": 1850, "formalization_date": 1865, "confirmation_date": 1877,
        "revision_date": 1948, "uwg_acquisition_date": 2026,
    })
    assert st["all_seven_present"] is True

    fb = eng.registry.invoke("dag.branch.fallback_v045", ctx, {
        "primary_capability": "concept.substantive.synthesize_v043", "primary_payload": {"concept_id": "missing-id"},
        "fallback_capability": "method.heritage.select_and_compose_v043", "fallback_payload": {"problem_type": "fallback"},
    })
    assert fb["used_fallback"] is True

    cond = eng.registry.invoke("capitalization.semantic_condense_and_reconstruct" if False else "capitalization.semantic_condense.modal_v045", ctx, {"anchor_ids": [kh["chain_id"]], "persist": True})
    rec = eng.registry.invoke("capitalization.subgraph.reconstruct_v045", ctx, {"condensation_id": cond["condensation_id"]})
    assert rec["is_snapshot_copy"] is False
    assert rec["reconstructed_nodes"] >= 1


def test_v045_doctrinal_fidelity_safe_sympy_and_topo_dag(tmp_path):
    eng, ctx = _setup(tmp_path)
    # 1. Effective acquisition & native comprehension
    eff = eng.registry.invoke("acquisition.effective_chain.execute_v045", ctx, {
        "domain": "thermodynamics",
        "local_text": "Entropy is a state function defined by dS = dQ_rev / T in reversible processes.",
        "persist": True,
    })
    assert eff["acquired"] is True
    assert eff["raw_body_retained"] is False

    # 2. Controlled math parser rejects unsafe expressions before SymPy
    bad = eng.registry.invoke("science.expression.safe_parse_v045", ctx, {"expression": "__import__('os').system('echo x')"})
    assert bad["safe"] is False
    good = eng.registry.invoke("science.safe_sympy.evaluate_v045", ctx, {"expression": "sin(x) + 2*x", "variables": {"x": 0.0}})
    assert good["safe"] is True
    assert good["epistemic_class"] == "synthetic_calculation"

    # 3. Topological DAG detects cycles & propagates partial status honestly
    cyc = eng.registry.invoke("composition.dag.cycle_check_v045", ctx, {
        "nodes": [{"id": "a", "depends_on": ["b"]}, {"id": "b", "depends_on": ["a"]}]
    })
    assert cyc["has_cycle"] is True

    topo = eng.registry.invoke("composition.dag.topological_execute_v045", ctx, {
        "dag_id": "topo-honest-1",
        "nodes": [{"id": "n1", "capability": "knowledge.gap.effective_close_v045", "payload": {"need_id": "n1", "phenomenon_id": "missing"}}],
    })
    assert topo["internal_partial"] is True
    assert topo["business_status"] == "PARTIAL_RESULT"

    # 4. Historical method deviation qualification
    dev = eng.registry.invoke("method.historical_deviation.qualify_v045", ctx, {"method_name": "balance_exponentielle"})
    assert dev["deviation_detected"] is True
    assert dev["replacement_invented"] is False

    # 5. G3 strict calculable/simulable gating
    eng.store.put_node({"id": "mod-incomplete", "variables": ["T"], "laws": ["IdealGas"]}, "scientific_model")
    gate = eng.registry.invoke("phenomenon.calculable_simulable.gate_v045", ctx, {"model_id": "mod-incomplete"})
    assert gate["calculable"] is False
    assert gate["simulable"] is False
