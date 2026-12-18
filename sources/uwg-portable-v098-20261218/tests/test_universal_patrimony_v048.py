from __future__ import annotations

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    eng = RuntimeEngine(tmp_path / "uwg_v048_test.sqlite3", allowed_hosts={"webbook.nist.gov", "api.crossref.org"})
    ctx = RuntimeContext(eng.store, "v048-test")
    return eng, ctx


def test_v048_registers_140_contracts(tmp_path):
    eng, _ = _setup(tmp_path)
    descs = eng.registry.descriptors()
    v048 = [d for d in descs if d.get("version") == "0.48"]
    assert len(descs) >= 1646
    assert len(v048) == 140


def test_v048_format_extract_and_math_physics(tmp_path):
    eng, ctx = _setup(tmp_path)
    j = eng.registry.invoke("acquisition.format_extract.parse_v048", ctx, {"raw_content": '{"title": "Navier-Stokes", "abstract": "Viscous fluid equations"}', "content_type": "json"})
    assert j["format_detected"] == "json"
    assert "Navier-Stokes" in j["extracted_text"]
    assert j["raw_retained"] is False

    x = eng.registry.invoke("acquisition.format_extract.parse_v048", ctx, {"raw_content": "<feed><entry><title>Riemann Zeta</title><summary>Critical strip</summary></entry></feed>", "content_type": "xml"})
    assert x["format_detected"] == "xml"
    assert "Riemann Zeta" in x["extracted_text"]

    lval = eng.registry.invoke("math.dirichlet_l_function.eval_v048", ctx, {"s_real": 2.0, "s_imag": 0.0, "mod_q": 4, "dps": 20})
    assert lval["proof_claimed"] is False
    assert abs(lval["l_value"]["real"] - 0.915965) < 1e-3

    lt = eng.registry.invoke("math.integral_transform.laplace_v048", ctx, {"expression": "exp(-2*t)", "t_var": "t", "s_var": "s"})
    assert "s + 2" in lt["laplace_transform"]

    sym = eng.registry.invoke("math.symmetries_invariants.check_v048", ctx, {"expression": "x**2", "var": "x", "transform_expr": "-x"})
    assert sym["invariant_under_transform"] is True

    five = eng.registry.invoke("physics.epistemic_five_way.classify_v048", ctx, {"is_reanalysis": True})
    assert five["epistemic_class"] == "reanalysis"
    assert five["empirical_validation_established"] is False


def test_v048_chinese_six_scripts_and_input_versioned_dag(tmp_path):
    eng, ctx = _setup(tmp_path)
    hz = eng.registry.invoke("language.chinese_six_scripts.analyze_v048", ctx, {"character": "江", "liu_shu_category": "phono_semantic", "semantic_radical": "氵", "phonetic_component": "工", "meaning": "river"})
    assert hz["ideographs_only_rejected"] is True

    nodes_a = [{"id": "s1", "capability": "physics.epistemic_five_way.classify_v048", "payload": {"is_simulation": True}}]
    nodes_b = [{"id": "s1", "capability": "physics.epistemic_five_way.classify_v048", "payload": {"is_observation": True}}]
    r1 = eng.registry.invoke("dag.input_versioned.execute_v048", ctx, {"plan_id": "p-v48", "nodes": nodes_a, "persist": True})
    assert r1["executed"] == ["s1"]

    r2 = eng.registry.invoke("dag.input_versioned.execute_v048", ctx, {"plan_id": "p-v48", "nodes": nodes_a, "resume": True, "persist": True})
    assert r2["reused_steps"] == ["s1"]
    assert r2["stale_cache_invalidated"] is False

    r3 = eng.registry.invoke("dag.input_versioned.execute_v048", ctx, {"plan_id": "p-v48", "nodes": nodes_b, "resume": True, "persist": True})
    assert r3["stale_cache_invalidated"] is True
    assert r3["executed"] == ["s1"]

    inv = eng.registry.invoke("governance.v048_invariants.verify_v048", ctx, {})
    assert inv["kx108_authority"] == "UNCHANGED"
    assert inv["obsidia_rebuilt"] is False
