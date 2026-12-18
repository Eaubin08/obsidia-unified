from __future__ import annotations

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    eng = RuntimeEngine(tmp_path / "uwg_v047_test.sqlite3", allowed_hosts={"webbook.nist.gov"})
    ctx = RuntimeContext(eng.store, "v047-test")
    return eng, ctx


def test_v047_registers_130_contracts(tmp_path):
    eng, _ = _setup(tmp_path)
    descs = eng.registry.descriptors()
    v047 = [d for d in descs if d.get("version") == "0.47"]
    assert len(descs) >= 1506
    assert len(v047) == 130


def test_v047_zeta_eta_functional_eq_and_physics(tmp_path):
    eng, ctx = _setup(tmp_path)
    qual = eng.registry.invoke("math.zeta_dirichlet.qualify_v047", ctx, {"s_real": 0.5})
    assert qual["convergent_dirichlet_sum"] is False

    eta = eng.registry.invoke("math.zeta_eta.alternating_eval_v047", ctx, {"s_real": 0.5, "s_imag": 14.13472514, "terms": 500})
    assert eta["proof_claimed"] is False

    fe = eng.registry.invoke("math.zeta.functional_equation_v047", ctx, {"s_real": 0.5, "s_imag": 14.13472514, "dps": 25})
    assert fe["abs_difference"] < 1e-18

    hp = eng.registry.invoke("math.zeta.high_precision_v047", ctx, {"t_imag": 14.13472514173469379, "dps": 25})
    assert hp["zeta_half_plus_it"]["abs"] < 1e-12

    ea = eng.registry.invoke("math.zeta.error_analysis_v047", ctx, {"t_imag": 14.13472514173469379, "terms": 400, "dps": 25})
    assert ea["eta_error"] < ea["dirichlet_error"]

    pars = eng.registry.invoke("math.harmonic_parseval.verify_v047", ctx, {"signal": [1.0, 2.0, -1.0, 0.5]})
    assert pars["parseval_holds"] is True

    lor = eng.registry.invoke("physics.relativity.lorentz_eval_v047", ctx, {"velocity_m_s": 0.0, "rest_mass_kg": 1.0})
    assert abs(lor["gamma"] - 1.0) < 1e-12


def test_v047_versioned_dag_invalidates_modified_plan(tmp_path):
    eng, ctx = _setup(tmp_path)
    nodes_v1 = [{"id": "s1", "capability": "math.zeta_dirichlet.qualify_v047", "payload": {"s_real": 0.5}}]
    r1 = eng.registry.invoke("dag.versioned.execute_v047", ctx, {"plan_id": "p-v47", "nodes": nodes_v1, "persist": True})
    assert r1["executed"] == ["s1"]

    r2 = eng.registry.invoke("dag.versioned.execute_v047", ctx, {"plan_id": "p-v47", "nodes": nodes_v1, "resume": True, "persist": True})
    assert r2["reused_steps"] == ["s1"]
    assert r2["stale_cache_invalidated"] is False

    nodes_v2 = [{"id": "s1", "capability": "math.zeta_dirichlet.qualify_v047", "payload": {"s_real": 2.0}}]
    r3 = eng.registry.invoke("dag.versioned.execute_v047", ctx, {"plan_id": "p-v47", "nodes": nodes_v2, "resume": True, "persist": True})
    assert r3["stale_cache_invalidated"] is True
    assert r3["executed"] == ["s1"]


def test_v047_acquisition_classification_and_governance(tmp_path):
    eng, ctx = _setup(tmp_path)
    eng.store.put_node({"id": "ext-1", "acquisition_mode": "external_http_succeeded"}, "source")
    eng.store.put_node({"id": "loc-1", "source_id": "ext-1"}, "knowledge_summary")
    eng.store.put_node({"id": "syn-1", "record_type": "fixture"}, "concept")
    cls = eng.registry.invoke("acquisition.provenance_mode.classify_v047", ctx, {"record_ids": ["ext-1", "loc-1", "syn-1"]})
    assert cls["external_http_succeeded"] == ["ext-1"]
    assert cls["local_ingestion"] == ["loc-1"]
    assert cls["synthetic_fixture"] == ["syn-1"]

    gov = eng.registry.invoke("governance.kx108_unchanged.verify_v047", ctx, {})
    assert gov["kx108_authority"] == "UNCHANGED"
    assert gov["obsidia_rebuilt"] is False
