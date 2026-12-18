import pytest

from worldgraph.contracts import SourceInterpretationResult, SourceRecord
from worldgraph.runtime import RuntimeContext, RuntimeEngine


def _engine(tmp_path):
    engine = RuntimeEngine(tmp_path / "v031-science.sqlite3")
    source = SourceRecord(id="source:v031-test", uri="fixture:v031", title="Test source",
                          allowed=True, status="retrieved", domain="physics", content_hash="test-hash")
    engine.store.put_node(source, "source")
    return engine, RuntimeContext(engine.store, "v031-science-test")


def test_reference_only_status_is_a_distinct_supported_interpreter_state():
    result = SourceInterpretationResult(source_id="source:test", provider="Europe PMC",
                                        schema_id="europepmc.fulltext-jats.v1",
                                        status="FACT_REFERENCE_ONLY", counts={"semantic_text_segments": 0})
    assert result.status == "FACT_REFERENCE_ONLY"


def test_generic_model_calculation_simulation_and_observation_are_separate(tmp_path):
    engine, ctx = _engine(tmp_path)
    try:
        names = set(engine.registry._items)
        assert {"scientific.model.register_v031", "scientific.calculation.evaluate_v031",
                "scientific.observation.record_v031", "scientific.simulation.integrate_euler_v031"} <= names
        model = engine.registry.invoke("scientific.model.register_v031", ctx, {
            "source_id": "source:v031-test", "title": "First-order decay fixture", "domain": "physics",
            "model_kind": "ordinary_differential_equation",
            "equations": [{"expression": "k*x", "source_locator": "fixture equation", "output_unit": "1/second"}],
            "variables": [{"symbol": "x", "label": "state", "unit": "dimensionless",
                           "definition": "A fixture state variable", "source_locator": "fixture"}],
            "parameters": [{"symbol": "k", "value": -0.5, "unit": "1/second",
                            "source_locator": "fixture"}],
            "conditions": ["synthetic exercise", "constant parameter"],
        })
        calculation = engine.registry.invoke("scientific.calculation.evaluate_v031", ctx, {
            "expression_id": model["equation_ids"][0],
            "values": {"k": {"value": -0.5, "unit": "1/second"},
                       "x": {"value": 4, "unit": "dimensionless"}},
            "output_unit": "1/second", "target_unit": "1/minute"})
        assert calculation["value"] == pytest.approx(-120)
        assert calculation["context"]["is_observation"] is False
        with pytest.raises(ValueError, match="unit|dimension"):
            engine.registry.invoke("scientific.calculation.evaluate_v031", ctx, {
                "expression_id": model["equation_ids"][0],
                "values": {"k": {"value": -0.5, "unit": "meter"},
                           "x": {"value": 4, "unit": "dimensionless"}},
                "output_unit": "1/second"})
        simulation = engine.registry.invoke("scientific.simulation.integrate_euler_v031", ctx, {
            "model_id": model["model_id"], "derivative_expression": "k*x", "state_variable": "x",
            "parameters": {"k": {"value": -0.5, "unit": "1/minute"}}, "initial_value": 4,
            "start_time": 0, "end_time": 2, "time_step": 0.1,
            "time_unit": "minute", "state_unit": "dimensionless", "synthetic_scenario": True})
        assert simulation["step_count"] == 20
        assert simulation["context"]["is_observation"] is False
        with pytest.raises(ValueError, match="derivative unit"):
            engine.registry.invoke("scientific.simulation.integrate_euler_v031", ctx, {
                "model_id": model["model_id"], "derivative_expression": "k+x", "state_variable": "x",
                "parameters": {"k": {"value": 1, "unit": "meter"}}, "initial_value": 4,
                "start_time": 0, "end_time": 2, "time_step": 0.1,
                "time_unit": "second", "state_unit": "dimensionless"})
        with pytest.raises(ValueError, match="synthetic fixtures"):
            engine.registry.invoke("scientific.observation.record_v031", ctx, {
                "source_id": "source:v031-test", "locator": "fixture", "observation_type": "fixture",
                "attributes": {"value": 3}, "value_role": "synthetic fixture"})
        observation = engine.registry.invoke("scientific.observation.record_v031", ctx, {
            "source_id": "source:v031-test", "locator": "table 1, row 2", "observation_type": "reported measurement",
            "attributes": {"value": 3.2, "unit": "meter"}, "value_role": "source-reported observation"})
        assert observation["activity_type"] == "OBSERVATION"
        assert engine.store.node_kind(observation["observation_id"]) == "observation"
    finally:
        engine.close()
