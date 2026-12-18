from __future__ import annotations

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    eng = RuntimeEngine(tmp_path / "uwg_v046_test.sqlite3")
    ctx = RuntimeContext(eng.store, "v046-test")
    return eng, ctx


def test_v046_registers_120_contracts(tmp_path):
    eng, _ = _setup(tmp_path)
    descs = eng.registry.descriptors()
    v046 = [d for d in descs if d.get("version") == "0.46"]
    assert len(descs) >= 1376
    assert len(v046) == 120


def test_v046_acquisition_and_substantive_knowledge(tmp_path):
    eng, ctx = _setup(tmp_path)
    eng.store.put_node({"id": "c-thermo", "label": "Thermodynamics"}, "concept")
    pipe = eng.registry.invoke("acquisition.pipeline.run_end_to_end_v046", ctx, {
        "domain": "thermodynamics", "source_id": "src-thermo-1",
        "text": "Entropy measures energy dispersal; in reversible processes dS = dQ/T.",
        "target_concept_ids": ["c-thermo"], "persist": True,
    })
    assert pipe["business_status"] == "BUSINESS_RESULT_COMPLETE"
    assert pipe["raw_body_retained"] is False
    assert pipe["relations_linked"] == 1

    react = eng.registry.invoke("knowledge.acquired.reactivate_v046", ctx, {"capitalized_id": pipe["capitalized_id"]})
    assert react["reactivated"] is True
    assert react["survives_restart"] is True


def test_v046_math_physics_and_safe_ast(tmp_path):
    eng, ctx = _setup(tmp_path)
    z = eng.registry.invoke("math.zeta_dirichlet.critical_strip_v046", ctx, {"t_imag": 14.134725, "terms": 100})
    assert z["proof_claimed"] is False

    ns = eng.registry.invoke("physics.fluid_navier_stokes.scale_v046", ctx, {"rho": 1000.0, "mu": 1e-3, "u": 1.0, "L": 0.1, "freq": 2.0})
    assert ns["regularity_solved"] is False
    assert ns["reynolds"] == 100000.0

    bad = eng.registry.invoke("science.safe_ast_system.solve_v046", ctx, {"equations": ["__import__('os').system('ls')"], "variables": ["x"]})
    assert bad["all_safe"] is False

    good = eng.registry.invoke("science.safe_ast_system.solve_v046", ctx, {"equations": ["x + y - 10", "x - y - 2"], "variables": ["x", "y"]})
    assert good["all_safe"] is True
    assert good["solutions"][0]["x"] == "6"


def test_v046_living_cognition_history_and_convergence(tmp_path):
    eng, ctx = _setup(tmp_path)
    swarm = eng.registry.invoke("living.swarm_colony.model_v046", ctx, {"taxon": "Apis mellifera", "local_rules": ["waggle dance"], "emergent_behavior": "foraging allocation", "persist": True})
    assert swarm["bio_analogy_is_proof"] is False

    hanzi = eng.registry.invoke("language.chinese_writing.analyze_v046", ctx, {"character_or_category": "河", "liu_shu_class": "phono_semantic", "semantic_radical": "氵", "phonetic_component": "可", "meaning": "river"})
    assert hanzi["liu_shu_class"] == "phono_semantic"

    rel_cls = eng.registry.invoke("history.temporal_relation.classify_v046", ctx, {"a_year": -2000, "b_year": -1500, "documented_influence": False})
    assert rel_cls["classification"] == "succession"
    assert rel_cls["causality_from_order"] is False

    meth = eng.registry.invoke("method.historical.verify_native_v046", ctx, {})
    assert meth["total_historical_methods"] == 15
    assert "reciprocite" in meth["native_executable"]


def test_v046_native_gates_strict_dag_and_complexity(tmp_path):
    eng, ctx = _setup(tmp_path)

    # 1. 4-stage acquisition rejects empty comprehension
    empty_acq = eng.registry.invoke("acquisition.stages_four.execute_v046", ctx, {"domain": "physics", "local_text": "", "persist": False})
    assert empty_acq["content_retrieved"] is False
    assert empty_acq["business_status"] == "PREREQUISITES_MISSING"

    # 2. Strict DAG catches duplicate IDs & missing dependencies
    bad_dag = eng.registry.invoke("composition.dag.validate_topology_v046", ctx, {
        "nodes": [{"id": "a", "depends_on": ["missing"]}, {"id": "a"}]
    })
    assert bad_dag["valid"] is False
    assert "a" in bad_dag["duplicate_ids"]
    assert len(bad_dag["missing_dependencies"]) == 1

    # 3. Strict DAG persists & reloads intermediate results on resume
    dag_res = eng.registry.invoke("composition.dag.strict_execute_v046", ctx, {
        "dag_id": "strict-dag-1",
        "nodes": [{"id": "s1", "capability": "science.ast_complexity.guard_v046", "payload": {"expression": "x + 1"}}],
        "persist": True,
    })
    assert dag_res["business_status"] == "BUSINESS_RESULT_COMPLETE"
    reloaded = eng.registry.invoke("capitalization.intermediate_state.reload_v046", ctx, {"dag_id": "strict-dag-1"})
    assert reloaded["found"] is True
    assert "s1" in reloaded["intermediate_results"]

    # 4. Complexity guard blocks huge exponent DoS
    huge_exp = eng.registry.invoke("science.ast_complexity.guard_v046", ctx, {"expression": "2**999999"})
    assert huge_exp["safe"] is False
    assert "exponent_limit_exceeded" in huge_exp["rejected_reason"]

    # 5. Provenance & observation verification refuses bare string/boolean spoofing
    ver = eng.registry.invoke("science.provenance_observation.verify_v046", ctx, {"source_id": "fake-src", "observation_id": "fake-obs"})
    assert ver["empirical_validation_supported"] is False
    assert len(ver["missing"]) == 2
