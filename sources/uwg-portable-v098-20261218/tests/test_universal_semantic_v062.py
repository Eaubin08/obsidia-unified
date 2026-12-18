from __future__ import annotations

from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _setup(tmp_path):
    db_path = tmp_path / "uwg_v062_test.sqlite3"
    eng = RuntimeEngine(db_path)
    ctx = RuntimeContext(eng.store, "v062-test")
    return eng, ctx, db_path


def test_v062_registers_26_contracts_total_2589_plus(tmp_path):
    eng, _, _ = _setup(tmp_path)
    try:
        descs = eng.registry.descriptors()
        v062 = [d for d in descs if d.get("version") == "0.62"]
        assert len(descs) >= 2589
        assert len(v062) == 26
    finally:
        eng.close()


def test_v062_linguistic_distinction_nature_rules_and_reynolds_downstream(tmp_path):
    eng, ctx, db_path = _setup(tmp_path)
    try:
        eng.store.put_node({"id": "ling-them", "label": "them"}, "concept")
        eng.store.put_node({"id": "sci-water", "label": "Spring water", "domain": "physics", "mechanisms": ["convection"], "invariants": ["mass"]}, "concept")
        eng.store.put_node({"id": "sci-pipe", "label": "Turbulent Pipe Flow", "domain": "physics", "mechanisms": ["shear_turbulence"], "invariants": ["mass"]}, "concept")

        dist = eng.registry.invoke("linguistic.knowledge_distinguish.run_v062", ctx, {
            "canonical_db": str(db_path),
            "record_ids": ["ling-them", "sci-water", "sci-pipe"],
            "persist": True,
        })
        assert dist["non_destructive"] is True
        assert dist["brody_reconstructed"] is False
        assert dist["by_semantic_role"]["pronoun_unresolved"] == 1
        assert dist["by_semantic_role"]["concept_scientific"] == 2

        snet = eng.registry.invoke("network.substantive_non_lexical.build_v062", ctx, {
            "canonical_db": str(db_path),
            "concept_ids": ["ling-them", "sci-water", "sci-pipe"],
            "persist": True,
        })
        assert "ling-them" in snet["excluded_linguistic"]
        assert snet["edges_built"] == 1

        rrule = eng.registry.invoke("relation.nature_compose_rules.v062", ctx, {
            "nature_a": "linguistic",
            "nature_b": "physical",
            "conditions_compatible": True,
        })
        assert rrule["composable"] is False

        mexec = eng.registry.invoke("mechanism.execute_compatible_chain.v062", ctx, {
            "canonical_db": str(db_path),
            "mech_a": {"id": "ma", "outputs": ["reynolds_num"], "unit": "dimensionless"},
            "mech_b": {"id": "mb", "inputs": ["reynolds_num"], "unit": "dimensionless"},
            "persist": True,
        })
        assert mexec["executed"] is True
        assert mexec["causality_from_correlation_rejected"] is True

        blasius = eng.registry.invoke("derived.downstream_fluid_regime.exec_v062", ctx, {
            "canonical_db": str(db_path),
            "reynolds_id": "re-61",
            "reynolds_value": 74715.5689,
            "persist": True,
        })
        assert blasius["executed"] is True
        assert blasius["regime"] == "turbulent_pipe_flow"
        assert blasius["empirical_validation_claimed"] is False
        assert 0.01 < blasius["friction_factor_blasius"] < 0.03
    finally:
        eng.close()
