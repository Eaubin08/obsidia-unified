from __future__ import annotations

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    eng = RuntimeEngine(tmp_path / "uwg_v049_test.sqlite3", allowed_hosts={"en.wikipedia.org", "api.crossref.org"})
    ctx = RuntimeContext(eng.store, "v049-test")
    return eng, ctx


def test_v049_registers_150_contracts(tmp_path):
    eng, _ = _setup(tmp_path)
    descs = eng.registry.descriptors()
    v049 = [d for d in descs if d.get("version") == "0.49"]
    assert len(descs) >= 1796
    assert len(v049) == 150


def test_v049_materialization_creates_nodes_and_relations_without_cliques(tmp_path):
    eng, ctx = _setup(tmp_path)
    eng.store.put_node({"id": "c-anchor-1", "label": "Navier-Stokes"}, "concept")
    eng.store.put_node({"id": "src-ext-1", "uri": "https://en.wikipedia.org/api/rest_v1/page/summary/Navier", "allowed": True}, "source")
    comp = eng.registry.invoke("comprehension.deep_structure.extract_v047", ctx, {
        "text": "Fluid Mechanics\nNavier-Stokes equations describe viscous fluid flow. Viscosity is internal friction in a fluid.",
        "domain": "fluid_mechanics", "source_id": "src-ext-1", "persist": True,
    })
    mat = eng.registry.invoke("knowledge.acquisition_to_graph.materialize_v049", ctx, {
        "comprehension_id": comp["comprehension_id"], "source_id": "src-ext-1",
        "anchor_ids": ["c-anchor-1"], "max_links": 4, "persist": True,
    })
    assert mat["materialized_nodes"] >= 1
    assert mat["persisted_relations"] >= 1
    assert mat["clique_avoided"] is True

    rt = eng.registry.invoke("acquisition.resource_type.classify_v049", ctx, {"url": "https://webbook.nist.gov/cgi/cbook.cgi", "format": "html", "text": "Shomate"})
    assert rt["resource_type"] == "scientific_table"
    assert rt["is_bibliographic_only"] is False


def test_v049_math_physics_chinese_history_and_governance(tmp_path):
    eng, ctx = _setup(tmp_path)
    hz = eng.registry.invoke("math.hardy_z.critical_line_scan_v049", ctx, {"t_start": 13.8, "t_end": 14.5, "steps": 10, "dps": 20})
    assert hz["proof_claimed"] is False
    assert len(hz["sign_change_brackets"]) >= 1

    sing = eng.registry.invoke("math.singularity.poles_residues_v049", ctx, {"expression": "1/(z - 2)", "var": "z"})
    assert "2" in sing["poles"]
    assert sing["residues"]["2"] == "1"

    sob = eng.registry.invoke("math.sobolev_norm.discrete_eval_v049", ctx, {"u_values": [0.0, 1.0, 0.0], "dx": 0.5})
    assert sob["h1_norm"] > sob["l2_norm"]

    hess = eng.registry.invoke("physics.thermochemistry.hess_cycle_v049", ctx, {"step_enthalpies_kj_mol": [-110.5, -283.0]})
    assert abs(hess["total_delta_h_kj_mol"] - (-393.5)) < 1e-6

    ch = eng.registry.invoke("language.chinese_formation_usage.analyze_v049", ctx, {"character": "來", "formation_category": "pictograph", "usage_category": "phonetic_loan"})
    assert ch["distinction_preserved"] is True

    m2m = eng.registry.invoke("knowledge_history.method_to_modern.trace_v049", ctx, {"historical_method": "Euler-Maclaurin", "modern_application": "High-precision Zeta", "documented_steps": ["1735 summation", "2026 mpmath"]})
    assert m2m["documented"] is True

    gov = eng.registry.invoke("governance.v049_invariants.check_v049", ctx, {})
    assert gov["kx108_authority"] == "UNCHANGED"
    assert gov["obsidia_rebuilt"] is False
