from __future__ import annotations

import json
from pathlib import Path
from worldgraph.runtime import RuntimeEngine, RuntimeContext


def main():
    engine = RuntimeEngine("artifacts/v0.31/uwg_v031_candidate.sqlite3")
    ctx = RuntimeContext(engine.store, "uwg-v031-scientific-operations-exercise")
    source_id = "2a2025e8-3511-5be7-8cef-2a89dd21621c"
    if engine.store.node_kind(source_id) != "source":
        raise RuntimeError("The acquired CC BY scientific source is unavailable")
    model = engine.registry.invoke("scientific.model.register_v031", ctx, {
        "source_id": source_id, "title": "First-order rate law generalization exercise",
        "domain": "chemical kinetics", "model_kind": "ordinary_differential_equation",
        "equations": [{"expression": "k*x", "label": "first-order rate expression",
                       "source_locator": "V0.31 capability fixture; not attributed to the article",
                       "output_unit": "1/second"}],
        "variables": [{"symbol": "x", "label": "State variable", "unit": "dimensionless",
                       "definition": "Synthetic dimensionless state for capability execution.",
                       "source_locator": "V0.31 capability fixture"}],
        "parameters": [{"symbol": "k", "value": -0.5, "unit": "1/minute",
                        "source_locator": "V0.31 capability fixture", "label": "Synthetic decay coefficient"}],
        "conditions": ["synthetic exercise only", "constant rate coefficient", "not an empirical fit"],
    })
    calculation = engine.registry.invoke("scientific.calculation.evaluate_v031", ctx, {
        "expression_id": model["equation_ids"][0],
        "values": {"k": {"value": -0.5, "unit": "1/minute"},
                   "x": {"value": 4, "unit": "dimensionless"}},
        "output_unit": "1/second", "target_unit": "1/minute",
    })
    simulation = engine.registry.invoke("scientific.simulation.integrate_euler_v031", ctx, {
        "model_id": model["model_id"], "derivative_expression": "k*x", "state_variable": "x",
        "parameters": {"k": {"value": -0.5, "unit": "1/minute"}}, "initial_value": 4,
        "start_time": 0, "end_time": 2, "time_step": 0.1,
        "time_unit": "minute", "state_unit": "dimensionless", "synthetic_scenario": True,
    })
    try:
        engine.registry.invoke("scientific.observation.record_v031", ctx, {
            "source_id": source_id, "locator": "fixture only", "observation_type": "synthetic fixture",
            "attributes": {"value": 1}, "value_role": "synthetic capability fixture"})
        guard = "FAIL_OPEN"
    except ValueError:
        guard = "PASS_REJECTED_SYNTHETIC_AS_OBSERVATION"
    report = {
        "status": "IMPLEMENTED_AND_EXERCISED", "source_id": source_id,
        "model": {"id": model["model_id"], "equation_count": len(model["equation_ids"]),
                  "variable_count": len(model["variable_ids"]), "parameter_count": len(model["parameter_ids"]),
                  "condition_count": len(model["condition_ids"]), "validation_status": model["validation_status"]},
        "calculation": {"id": calculation["id"], "value": calculation["value"], "unit": calculation["unit"],
                        "unit_normalization": calculation["unit_normalization"],
                        "is_observation": calculation["context"]["is_observation"]},
        "simulation": {"id": simulation["id"], "step_count": simulation["step_count"],
                       "points": len(simulation["trajectory"]), "time_unit_base": simulation["time_unit"],
                       "state_unit_base": simulation["state_unit"], "synthetic": simulation["context"]["synthetic_scenario"],
                       "dimensional_check": simulation["context"]["unit_dimensionality_check"]},
        "observation_guard": guard,
        "epistemic_limit": "Synthetic fixture exercise only; no scientific datum, validation or empirical performance claimed.",
    }
    Path("artifacts/v0.31/V0.31_SCIENTIFIC_OPERATIONS_EXERCISE.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    engine.close()
    print(json.dumps(report, ensure_ascii=False))


if __name__ == "__main__":
    main()
