"""Source-grounded, domain-neutral scientific equation/model operations.

All operations use the canonical UWG registry and graph. Calculations,
observations, models and numerical simulations are different record types with
separate provenance and epistemic statuses.
"""
from __future__ import annotations

import math
from typing import Any

from .contracts import CapabilityDescriptor, MathematicalExpression, ObservationRecord, RelationRecord, stable_identifier


def _expression_unit(expression, symbol_units, ureg):
    """Infer dimensional units for the safe arithmetic subset, without claiming physical validity."""
    import sympy as sp
    if expression.is_Symbol:
        return symbol_units[str(expression)]
    if expression.is_Number:
        return ureg.dimensionless
    if expression.is_Add:
        units = [_expression_unit(item, symbol_units, ureg) for item in expression.args]
        if any(unit.dimensionality != units[0].dimensionality for unit in units[1:]):
            raise ValueError("addition/subtraction combines dimensionally incompatible terms")
        return units[0]
    if expression.is_Mul:
        result = ureg.dimensionless
        for item in expression.args:
            result = result * _expression_unit(item, symbol_units, ureg)
        return result
    if expression.is_Pow:
        base, power = expression.args
        if not power.is_number:
            raise ValueError("unit propagation requires a numeric exponent")
        return _expression_unit(base, symbol_units, ureg) ** float(power)
    if expression.func in {sp.exp, sp.log, sp.sin, sp.cos, sp.tan}:
        arg_unit = _expression_unit(expression.args[0], symbol_units, ureg)
        if arg_unit.dimensionality != ureg.dimensionless.dimensionality:
            raise ValueError(f"{expression.func.__name__} requires a dimensionless argument")
        return ureg.dimensionless
    if expression.func == sp.Abs:
        return _expression_unit(expression.args[0], symbol_units, ureg)
    raise ValueError(f"unit propagation does not support expression node {expression.func}")


def install_scientific_model_generalization_v031(engine, registry) -> None:
    def require_source(ctx, source_id: str) -> dict:
        source = ctx.store.get_node(source_id)
        if not source or ctx.store.node_kind(source_id) != "source":
            raise ValueError("source_id must identify a persisted UWG source")
        return source

    def safe_parse(expression: str):
        from .method_engine import _expr
        return _expr(expression)

    def relation(ctx, subject_id, object_id, predicate, source_ids, context):
        if not subject_id or not object_id or subject_id == object_id:
            return None
        edge = RelationRecord(
            id=stable_identifier("uwg.v031.scientific-model-link", subject_id, predicate, object_id),
            subject_id=subject_id, object_id=object_id, participants=[subject_id, object_id],
            predicate=predicate, epistemic_status="asserted_in_source", uncertainty=0.25,
            provenance_ids=list(dict.fromkeys(source_ids)),
            compatibility_conditions=["The link records model structure and does not establish empirical validity."],
            context={**context, "scientific_validity_established": False},
        )
        ctx.store.put_edge(edge)
        return edge.id

    def register_model(ctx, data):
        source_id = str(data.get("source_id", ""))
        require_source(ctx, source_id)
        title = str(data.get("title", "")).strip()
        domain = str(data.get("domain", "unknown"))
        equations = data.get("equations", [])
        variables = data.get("variables", [])
        parameters = data.get("parameters", [])
        conditions = data.get("conditions", [])
        if not title or not isinstance(equations, list) or not equations:
            raise ValueError("title and one or more explicit equations are required")
        if not all(isinstance(item, dict) for item in [*variables, *parameters]) or not all(isinstance(item, str) for item in conditions):
            raise ValueError("variables and parameters must be structured records; conditions must be text")
        model_id = stable_identifier("uwg.v031.scientific-model", source_id, title, equations)
        variable_ids = []
        parameter_ids = []
        condition_ids = []
        equation_ids = []
        links = []
        for value in variables:
            symbol = str(value.get("symbol", "")).strip()
            if not symbol or len(symbol) > 64:
                raise ValueError("each variable requires a short explicit symbol")
            rid = stable_identifier("uwg.v031.scientific-variable", source_id, model_id, symbol)
            record = {
                "id": rid, "record_type": "scientific_variable_candidate", "symbol": symbol,
                "label": str(value.get("label") or f"Variable {symbol}")[:250],
                "definition": str(value.get("definition") or "")[:2000],
                "role": str(value.get("role") or "unresolved_role"), "unit": str(value.get("unit") or ""),
                "domain": domain, "source_id": source_id, "source_locator": str(value.get("source_locator") or ""),
                "epistemic_status": "source_attributed_candidate",
                "context": {"definition_extracted": bool(value.get("definition")), "validated": False},
                "provenance_ids": [source_id],
            }
            ctx.store.put_node(record, "scientific_variable")
            variable_ids.append(rid)
            edge_id = relation(ctx, model_id, rid, "SCIENTIFIC_MODEL_HAS_VARIABLE", [source_id], {"symbol": symbol})
            if edge_id: links.append(edge_id)
        for value in parameters:
            symbol = str(value.get("symbol", "")).strip()
            if not symbol or "value" not in value:
                raise ValueError("each explicit coefficient/parameter requires symbol and value")
            number = float(value["value"])
            if not math.isfinite(number):
                raise ValueError("scientific parameter value must be finite")
            rid = stable_identifier("uwg.v031.scientific-parameter", source_id, model_id, symbol, number, value.get("unit"))
            record = {
                "id": rid, "record_type": "scientific_parameter_candidate", "symbol": symbol,
                "label": str(value.get("label") or f"Coefficient {symbol}")[:250],
                "value": number, "unit": str(value.get("unit") or ""),
                "domain": domain, "source_id": source_id, "source_locator": str(value.get("source_locator") or ""),
                "valid_range": value.get("valid_range"), "phase": value.get("phase"),
                "epistemic_status": "asserted_in_source" if value.get("source_locator") else "candidate",
                "context": {"coefficient_is_measurement": False, "measurement_uncertainty_not_inferred": True},
                "provenance_ids": [source_id],
            }
            ctx.store.put_node(record, "scientific_parameter")
            parameter_ids.append(rid)
            edge_id = relation(ctx, model_id, rid, "SCIENTIFIC_MODEL_HAS_PARAMETER", [source_id], {"symbol": symbol})
            if edge_id: links.append(edge_id)
        model = {
            "id": model_id, "record_type": "scientific_model_candidate", "model_kind": str(data.get("model_kind") or "equation_model"),
            "label": title, "domain": domain, "source_id": source_id,
            "variable_ids": variable_ids, "parameter_ids": parameter_ids, "equation_ids": [],
            "condition_ids": [], "model_assumptions": list(dict.fromkeys(str(x) for x in conditions)),
            "source_locators": list(dict.fromkeys(str(x.get("source_locator") or "") for x in equations if isinstance(x, dict))),
            "epistemic_status": "source_attributed_model_candidate", "validation_status": "NOT_VALIDATED",
            "simulation_status": "NOT_RUN", "observation_status": "NOT_AN_OBSERVATION",
            "context": {"calculation_model_observation_simulation_are_distinct": True,
                        "parameters_are_coefficients_not_observations": True,
                        "conditions_are_preserved": True, "truth_promoted": False},
            "provenance_ids": [source_id],
        }
        ctx.store.put_node(model, "explanatory_model")
        for index, condition in enumerate(dict.fromkeys(str(x) for x in conditions)):
            cid = stable_identifier("uwg.v031.model-condition", model_id, index, condition)
            ctx.store.put_node({"id": cid, "record_type": "scientific_model_condition_candidate",
                                "label": condition[:300], "text": condition[:2000], "model_id": model_id,
                                "domain": domain, "epistemic_status": "asserted_in_source",
                                "provenance_ids": [source_id]}, "scientific_condition")
            condition_ids.append(cid)
            edge_id = relation(ctx, model_id, cid, "SCIENTIFIC_MODEL_CONDITIONED_BY", [source_id], {"condition_index": index})
            if edge_id: links.append(edge_id)
        for index, item in enumerate(equations):
            if not isinstance(item, dict) or not str(item.get("expression", "")).strip():
                raise ValueError("each equation requires explicit expression text")
            expression = str(item["expression"]).strip()
            locator = str(item.get("source_locator") or "")
            try:
                parsed = safe_parse(expression)
                symbols = sorted(str(symbol) for symbol in parsed.free_symbols)
                parsed_text = str(parsed)
                parse_status = "parsed_not_scientifically_validated"
            except Exception as exc:
                symbols, parsed_text = [], ""
                parse_status = f"unparsed:{type(exc).__name__}"
            eid = stable_identifier("uwg.v031.scientific-equation", source_id, model_id, index, expression)
            record = MathematicalExpression(
                id=eid, source_id=source_id, expression=expression, variables=symbols,
                syntax_tree={"parsed_expression": parsed_text, "parse_status": parse_status},
                assumptions=list(dict.fromkeys([*conditions, *[str(x) for x in item.get("conditions", [])]])),
                domain=domain, source_locator=locator, epistemic_status="asserted_in_source",
                formal_validation=False,
                context={"model_id": model_id, "equation_label": str(item.get("label") or f"Equation {index + 1}"),
                         "output_unit": str(item.get("output_unit") or ""),
                         "calculation_or_simulation_performed": False, "scientific_validation": False},
            )
            ctx.store.put_node(record, "mathematical_expression")
            equation_ids.append(eid)
            edge_id = relation(ctx, model_id, eid, "SCIENTIFIC_MODEL_HAS_EQUATION", [source_id], {"equation_index": index})
            if edge_id: links.append(edge_id)
        model.update({"equation_ids": equation_ids, "condition_ids": condition_ids})
        ctx.store.put_node(model, "explanatory_model")
        ctx.store.save_event("scientific.model.registered_v031", {"model_id": model_id,
                             "equations": len(equation_ids), "variables": len(variable_ids),
                             "parameters": len(parameter_ids), "conditions": len(condition_ids),
                             "source_id": source_id, "validation_status": "NOT_VALIDATED"})
        return {"status": "source_attributed_model_candidate_built", "model_id": model_id,
                "equation_ids": equation_ids, "variable_ids": variable_ids, "parameter_ids": parameter_ids,
                "condition_ids": condition_ids, "relation_ids": links,
                "validation_status": "NOT_VALIDATED", "simulation_status": "NOT_RUN"}

    registry.register(CapabilityDescriptor(
        name="scientific.model.register_v031", version="0.31",
        description="Construct a source-grounded scientific model with explicit equations, variables, coefficients, conditions, units and typed graph relations; never imply empirical validation",
        inputs=["source_id", "equations", "variables", "parameters", "conditions"],
        outputs=["persisted model, equations, variables, parameters, conditions and relations"]), register_model)

    def evaluate_calculation(ctx, data):
        from sympy import N
        import pint
        expression_id = str(data.get("expression_id", ""))
        expression_record = ctx.store.get_node(expression_id)
        if not expression_record or ctx.store.node_kind(expression_id) != "mathematical_expression":
            raise ValueError("expression_id must identify a persisted mathematical expression")
        source_id = str(expression_record.get("source_id", ""))
        require_source(ctx, source_id)
        values = data.get("values", {})
        if not isinstance(values, dict):
            raise ValueError("values must map equation symbols to numeric values")
        parsed = safe_parse(str(expression_record.get("expression", "")))
        symbols = {str(symbol): symbol for symbol in parsed.free_symbols}
        missing = sorted(set(symbols) - set(values))
        extra = sorted(set(values) - set(symbols))
        if missing or extra:
            raise ValueError(f"calculation symbol coverage mismatch; missing={missing}, extra={extra}")
        ureg = pint.UnitRegistry()
        numeric_values = {}
        typed_values = {}
        symbol_units = {}
        for name, value in values.items():
            item = value if isinstance(value, dict) else {"value": value}
            number = float(item.get("value"))
            if not math.isfinite(number):
                raise ValueError("calculation values must be finite")
            unit_text = str(item.get("unit") or "dimensionless")
            try:
                quantity = number * ureg(unit_text)
                base_quantity = quantity.to_base_units()
            except Exception as exc:
                raise ValueError(f"invalid scientific input unit for {name}: {exc}") from exc
            numeric_values[symbols[name]] = float(base_quantity.magnitude)
            symbol_units[name] = ureg(str(base_quantity.units))
            typed_values[name] = {"value": number, "unit": str(item.get("unit") or ""),
                                  "base_value": float(base_quantity.magnitude), "base_unit": str(base_quantity.units),
                                  "role": str(item.get("role") or "unclassified_input")}
        result_value = complex(N(parsed.subs(numeric_values), 18))
        if abs(result_value.imag) > 1e-12 or not math.isfinite(result_value.real):
            raise ValueError("calculation result must be finite and real")
        inferred_unit = _expression_unit(parsed, symbol_units, ureg)
        output_unit = str(data.get("output_unit") or (expression_record.get("context") or {}).get("output_unit") or "")
        normalized_value = float(result_value.real)
        normalization = None
        target_unit = str(data.get("target_unit") or "")
        q = normalized_value * inferred_unit
        if output_unit:
            try:
                q = q.to(output_unit)
            except Exception as exc:
                raise ValueError(f"declared output unit is dimensionally incompatible with the equation: {exc}") from exc
        if target_unit:
            try:
                before = float(q.magnitude)
                converted = q.to(target_unit)
                normalized_value = float(converted.magnitude)
                normalization = {"engine": "Pint", "from_unit": str(q.units),
                                 "to_unit": target_unit, "factor": float(converted.magnitude / before) if before else None,
                                 "dimension": str(q.dimensionality), "conversion_checked": True}
                q = converted
            except Exception as exc:
                raise ValueError(f"target unit is dimensionally incompatible with calculated result: {exc}") from exc
        else:
            normalized_value = float(q.magnitude)
        calculation_id = stable_identifier("uwg.v031.scientific-calculation", expression_id, typed_values, output_unit, target_unit)
        record = {
            "id": calculation_id, "record_type": "scientific_calculation_candidate",
            "activity_type": "CALCULATION", "expression_id": expression_id,
            "expression": expression_record.get("expression"), "values": typed_values,
            "value": normalized_value, "unit": target_unit or output_unit or str(q.units),
            "calculation_engine": "SymPy through allowlisted UWG expression parser",
            "unit_normalization": normalization, "source_ids": [source_id],
            "epistemic_status": "computed_from_explicit_inputs",
            "context": {"is_observation": False, "is_model": False, "is_simulation": False,
                        "empirical_validation": False, "dimensional_consistency": "unit-propagated for allowlisted arithmetic; not a full physical validation",
                        "calculation_reproducible": True},
            "provenance_ids": [source_id, expression_id],
        }
        ctx.store.put_node(record, "scientific_calculation")
        ctx.store.save_event("scientific.calculation.completed_v031", {"calculation_id": calculation_id,
                             "expression_id": expression_id, "unit_conversion": bool(normalization),
                             "empirical_validation": False})
        return {"status": "calculation_completed_not_empirically_validated", **record}

    registry.register(CapabilityDescriptor(
        name="scientific.calculation.evaluate_v031", version="0.31",
        description="Evaluate a source-linked explicit expression from complete numeric inputs, separately recording calculation and optional Pint unit conversion",
        inputs=["expression_id", "values", "output_unit", "optional target_unit"],
        outputs=["computed result with provenance and explicit non-observation/non-simulation status"]), evaluate_calculation)

    def record_observation(ctx, data):
        source_id = str(data.get("source_id", ""))
        require_source(ctx, source_id)
        if not data.get("locator") or not data.get("observation_type"):
            raise ValueError("an observation requires an exact source locator and observation_type")
        value_role = str(data.get("value_role") or "source-reported observation").casefold()
        if any(marker in value_role for marker in ("synthetic", "fixture", "calculation", "simulation", "model output")):
            raise ValueError("synthetic fixtures, calculations, simulations and model outputs cannot be recorded as observations")
        if value_role not in {"source-reported observation", "measured", "direct measurement", "observed"}:
            raise ValueError("observation value_role must explicitly identify a measured or source-reported observation")
        attributes = data.get("attributes", {})
        if not isinstance(attributes, dict) or not any(key in attributes for key in ("value", "measurement", "observed_value")):
            raise ValueError("an observation requires a source-reported numeric/value field")
        numeric_value = next((attributes[key] for key in ("value", "measurement", "observed_value") if key in attributes), None)
        if isinstance(numeric_value, bool) or not isinstance(numeric_value, (int, float)) or not math.isfinite(float(numeric_value)):
            raise ValueError("only an explicit finite numeric measurement can be recorded as a scientific observation")
        record = ObservationRecord(
            id=stable_identifier("uwg.v031.observation", source_id, data["locator"], data["observation_type"], attributes),
            source_id=source_id, modality=str(data.get("modality") or "source_table"),
            observation_type=str(data["observation_type"]), attributes=attributes,
            locator=str(data["locator"]), epistemic_status="observed",
            provenance_ids=[source_id], context={"activity_type": "OBSERVATION",
                "calculation_performed": False, "model_output": False, "simulation_output": False,
                "source_value_role": "source-reported observation",
                "conditions": list(data.get("conditions", [])),
                "uncertainty": data.get("uncertainty")},
        )
        ctx.store.put_node(record, "observation")
        return {"status": "source_observation_recorded", "observation_id": record.id,
                "activity_type": "OBSERVATION", "provenance_ids": [source_id],
                "calculation": False, "model": False, "simulation": False}

    registry.register(CapabilityDescriptor(
        name="scientific.observation.record_v031", version="0.31",
        description="Record only an explicitly source-located measured/reported observation; never infer observations from calculations or model parameters",
        inputs=["source_id", "locator", "observation_type", "attributes", "conditions"],
        outputs=["typed observation with source locator and non-model activity status"]), record_observation)

    def simulate_euler(ctx, data):
        import sympy as sp
        import pint
        model_id = str(data.get("model_id", ""))
        model = ctx.store.get_node(model_id)
        if not model or model.get("record_type") != "scientific_model_candidate":
            raise ValueError("model_id must identify a persisted source-grounded scientific model")
        source_id = str(model.get("source_id", ""))
        require_source(ctx, source_id)
        state = str(data.get("state_variable", "x"))
        expression = str(data.get("derivative_expression", "")).strip()
        params = data.get("parameters", {})
        if not expression or not isinstance(params, dict):
            raise ValueError("derivative_expression and explicit parameters are required")
        parsed = safe_parse(expression)
        symbols = {str(symbol): symbol for symbol in parsed.free_symbols}
        if state not in symbols or set(symbols) - {state, *map(str, params.keys())}:
            raise ValueError("derivative symbols must be the state variable or supplied parameters")
        ureg = pint.UnitRegistry()
        parameter_units = {}
        values = {symbols[state]: 0.0}
        normalized_params = {}
        for name, item in params.items():
            spec = item if isinstance(item, dict) else {"value": item}
            number = float(spec.get("value"))
            if not math.isfinite(number): raise ValueError("simulation parameters must be finite")
            unit_text = str(spec.get("unit") or data.get("rate_parameter_unit") or "dimensionless")
            try:
                quantity = (number * ureg(unit_text)).to_base_units()
            except Exception as exc:
                raise ValueError(f"invalid simulation parameter unit for {name}: {exc}") from exc
            values[symbols[str(name)]] = float(quantity.magnitude)
            parameter_units[str(name)] = ureg(str(quantity.units))
            normalized_params[str(name)] = {"value": number, "unit": unit_text,
                                            "base_value": float(quantity.magnitude), "base_unit": str(quantity.units)}
        initial = float(data.get("initial_value"))
        t0, t1, dt = float(data.get("start_time", 0)), float(data.get("end_time")), float(data.get("time_step"))
        if not all(math.isfinite(x) for x in (initial, t0, t1, dt)) or t1 <= t0 or dt <= 0:
            raise ValueError("finite initial/time values and a positive forward interval are required")
        time_unit = str(data.get("time_unit") or "second")
        state_unit = str(data.get("state_unit") or "dimensionless")
        try:
            state_quantity = (initial * ureg(state_unit)).to_base_units()
            time_quantity = (1 * ureg(time_unit)).to_base_units()
            t0 = float((t0 * ureg(time_unit)).to_base_units().magnitude)
            t1 = float((t1 * ureg(time_unit)).to_base_units().magnitude)
            dt = float((dt * ureg(time_unit)).to_base_units().magnitude)
        except Exception as exc:
            raise ValueError(f"invalid state/time units: {exc}") from exc
        initial = float(state_quantity.magnitude)
        symbol_units = {state: ureg(str(state_quantity.units)), **parameter_units}
        try:
            derivative_unit = _expression_unit(parsed, symbol_units, ureg)
            expected_derivative_unit = ureg(str(state_quantity.units)) / ureg(str(time_quantity.units))
            if derivative_unit.dimensionality != expected_derivative_unit.dimensionality:
                raise ValueError("derivative units do not match state-unit per time-unit")
        except Exception as exc:
            raise ValueError(f"simulation derivative unit check failed: {exc}") from exc
        steps_float = (t1 - t0) / dt
        steps = round(steps_float)
        if abs(steps_float - steps) > 1e-9 or steps < 1 or steps > 10000:
            raise ValueError("time interval must be an integer number of 1..10000 steps")
        requested_time_unit = time_unit
        requested_state_unit = state_unit
        time_unit = str(time_quantity.units)
        state_unit = str(state_quantity.units)
        func = sp.lambdify([symbols[state], *[symbols[str(key)] for key in params]], parsed, modules=["math"])
        ordered_params = [normalized_params[str(key)]["base_value"] for key in params]
        trajectory = [{"time": t0, "state": initial}]
        x = initial
        for index in range(steps):
            dx = float(func(x, *ordered_params))
            if not math.isfinite(dx): raise ValueError("derivative became non-finite")
            x = x + dt * dx
            if not math.isfinite(x): raise ValueError("simulation state became non-finite")
            if index + 1 == steps or (index + 1) % max(1, steps // 100) == 0:
                trajectory.append({"time": t0 + (index + 1) * dt, "state": x})
        simulation_id = stable_identifier("uwg.v031.euler-simulation", model_id, expression, initial, t0, t1, dt, params)
        result = {
            "id": simulation_id, "record_type": "scientific_simulation_candidate",
            "activity_type": "SIMULATION", "model_id": model_id, "source_id": source_id,
            "derivative_expression": expression, "state_variable": state,
            "initial_value": initial, "start_time": t0, "end_time": t1, "time_step": dt,
            "state_unit": state_unit, "time_unit": time_unit, "parameters": normalized_params,
            "requested_units": {"state": requested_state_unit, "time": requested_time_unit},
            "numerical_method": "explicit_Euler", "step_count": steps, "trajectory": trajectory,
            "epistemic_status": "numerically_simulated_candidate",
            "context": {"is_observation": False, "is_calculation": False,
                        "is_model_definition": False, "synthetic_scenario": bool(data.get("synthetic_scenario", True)),
                        "model_validity_established": False, "numerical_error_estimated": False,
                        "unit_dimensionality_check": "state derivative dimensions checked; values normalized to base units",
            },
            "provenance_ids": [source_id, model_id],
        }
        ctx.store.put_node(result, "scientific_simulation")
        ctx.store.save_event("scientific.simulation.completed_v031", {"simulation_id": simulation_id,
                             "model_id": model_id, "steps": steps,
                             "synthetic_scenario": result["context"]["synthetic_scenario"],
                             "empirical_observation": False})
        return {"status": "simulation_completed_as_candidate", **result}

    registry.register(CapabilityDescriptor(
        name="scientific.simulation.integrate_euler_v031", version="0.31",
        description="Integrate a single explicit source-grounded model derivative with bounded forward Euler steps and clearly separated synthetic simulation status",
        inputs=["model_id", "derivative_expression", "state_variable", "parameters", "initial_value", "time_step", "start_time", "end_time", "units"],
        outputs=["persisted numerical trajectory distinct from observation, calculation and model definition"]), simulate_euler)
