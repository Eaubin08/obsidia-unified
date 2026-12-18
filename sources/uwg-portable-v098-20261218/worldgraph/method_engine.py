"""Allowlisted native method executors; acquired instructions are never evaluated."""
from __future__ import annotations

import ast
import hashlib
import importlib.metadata
import json
import math
from fractions import Fraction
from pathlib import Path
from typing import Any

from .contracts import CapabilityDescriptor, stable_identifier, utc_now


def _evaluate_exact_arithmetic(node: ast.AST, *, max_exponent: int = 16) -> Fraction:
    """Evaluate literal arithmetic only; this deliberately has no names or calls."""
    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise ValueError("Only numeric arithmetic literals are supported")
        value = Fraction(str(node.value)) if isinstance(node.value, float) else Fraction(node.value, 1)
    elif isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
        value = _evaluate_exact_arithmetic(node.operand, max_exponent=max_exponent)
        if isinstance(node.op, ast.USub):
            value = -value
    elif isinstance(node, ast.BinOp):
        left = _evaluate_exact_arithmetic(node.left, max_exponent=max_exponent)
        right = _evaluate_exact_arithmetic(node.right, max_exponent=max_exponent)
        if isinstance(node.op, ast.Add): value = left + right
        elif isinstance(node.op, ast.Sub): value = left - right
        elif isinstance(node.op, ast.Mult): value = left * right
        elif isinstance(node.op, ast.Div):
            if right == 0: raise ValueError("Division by zero")
            value = left / right
        elif isinstance(node.op, ast.FloorDiv):
            if right == 0: raise ValueError("Division by zero")
            value = Fraction(left // right, 1)
        elif isinstance(node.op, ast.Mod):
            if right == 0: raise ValueError("Modulo by zero")
            value = Fraction(left % right, 1)
        elif isinstance(node.op, ast.Pow):
            if right.denominator != 1 or abs(right.numerator) > max_exponent:
                raise ValueError("Exponent must be an integer within the safe bound")
            if left == 0 and right < 0: raise ValueError("Zero cannot have a negative exponent")
            value = left ** right.numerator
        else:
            raise ValueError("Unsupported arithmetic operator")
    else:
        raise ValueError(f"Unsupported arithmetic syntax: {type(node).__name__}")
    if len(str(abs(value.numerator))) > 500 or len(str(value.denominator)) > 500:
        raise ValueError("Exact arithmetic result exceeds the size bound")
    return value


def _fraction_text(value: Fraction) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


class _SafeMath(ast.NodeVisitor):
    def __init__(self):
        import sympy as sp
        self.sp = sp
        self.visited = 0

    def visit_Expression(self, node): return self.visit(node.body)
    def visit_Name(self, node):
        if not node.id.isidentifier(): raise ValueError("Invalid variable name")
        return self.sp.Symbol(node.id)
    def visit_Constant(self, node):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool) and abs(node.value) <= 1e9: return self.sp.sympify(node.value)
        raise ValueError("Only numeric constants are supported")
    def visit_UnaryOp(self, node):
        value=self.visit(node.operand)
        if isinstance(node.op, ast.UAdd): return value
        if isinstance(node.op, ast.USub): return -value
        raise ValueError("Unsupported unary operator")
    def visit_BinOp(self, node):
        a,b=self.visit(node.left),self.visit(node.right)
        if isinstance(node.op, ast.Pow) and b.is_number and abs(float(b)) > 1000: raise ValueError("Exponent exceeds the safe symbolic bound")
        ops={ast.Add:lambda:a+b,ast.Sub:lambda:a-b,ast.Mult:lambda:a*b,ast.Div:lambda:a/b,ast.Pow:lambda:a**b}
        fn=ops.get(type(node.op))
        if fn is None: raise ValueError("Unsupported arithmetic operator")
        return fn()
    def visit_Call(self, node):
        # A small symbolic-function allowlist: no attributes, lambdas, keywords,
        # imports, or arbitrary Python callables are accepted.
        import sympy as sp
        if not isinstance(node.func, ast.Name) or node.keywords or len(node.args)!=1:
            raise ValueError("Only one-argument calls to allowlisted symbolic functions are supported")
        functions={"sin":sp.sin,"cos":sp.cos,"tan":sp.tan,"exp":sp.exp,"log":sp.log,"sqrt":sp.sqrt,"abs":sp.Abs}
        function=functions.get(node.func.id)
        if function is None: raise ValueError("Function is not in the safe symbolic allowlist")
        return function(self.visit(node.args[0]))
    def generic_visit(self, node):
        self.visited += 1
        if self.visited > 100: raise ValueError("Expression exceeds the syntax-node bound")
        raise ValueError(f"Unsupported expression syntax: {type(node).__name__}")


def _expr(text):
    if not text or len(text)>500: raise ValueError("Expression is empty or too long")
    tree=ast.parse(text, mode="eval")
    if sum(1 for _ in ast.walk(tree))>100: raise ValueError("Expression exceeds the syntax-node bound")
    return _SafeMath().visit(tree)


def install_method_engine(engine, registry):
    experience_intents = {
        "HOW_DID_I_SUCCEED": {"success", "executed_and_result_checked"},
        "WHY_DID_I_FAIL": {"failure", "executed_not_verified"},
        "WHAT_DID_I_BELIEVE_BEFORE": {"revision"},
        "WHAT_DOES_THIS_RESEMBLE": {"similarity", "analogy", "structure"},
        "WHICH_METHOD_IS_TRANSFERABLE": {"method", "procedure"},
        "WHAT_CONTRADICTS_MY_EXPERIENCE": {"contradiction", "counterexample", "failure"},
        "WHICH_KNOWLEDGE_IS_VERIFIED": {"verified", "checked"},
    }

    def retrieve_experience_by_intent(ctx, data):
        """Adapt historical intent-directed retrieval to typed UWG experience records.

        It returns extracted candidates and their basis; it never treats a remembered
        outcome as scientific evidence or executes remembered code.
        """
        intent = str(data.get("intent", "")).upper()
        if intent not in experience_intents:
            raise ValueError("intent must be one of the supported historical meaning-query intents")
        objective = str(data.get("objective", data.get("query", ""))).strip()
        tokens = {x.casefold() for x in objective.replace("_", " ").split() if len(x) > 1}
        domain = str(data.get("domain", "unknown")).casefold()
        required_operation = str(data.get("required_operation", ""))
        required_inputs = set(data.get("required_inputs", []))
        limit = max(1, min(int(data.get("limit", 10)), 50))
        rows = []
        kinds = ("method_experience", "explanatory_path_experience", "NativeProcedureBundleV029",
                 "NativeProcedureReplayV029", "experience")
        seen = set()
        for kind in kinds:
            for record in ctx.store.list_nodes(kind, max(1, min(int(data.get("scan_limit", 500)), 2000))):
                rid = record.get("id")
                if not rid or rid in seen: continue
                seen.add(rid)
                payload = record.get("payload", {}) if isinstance(record.get("payload"), dict) else {}
                context = record.get("context", {}) if isinstance(record.get("context"), dict) else {}
                operation = str(payload.get("operation", record.get("operation", "")))
                outcome = str(payload.get("outcome", payload.get("status", record.get("status", ""))))
                verification = str(payload.get("verification", payload.get("verification_status", "")))
                target = " ".join(str(v) for v in (record.get("label", ""), operation,
                            payload.get("result", ""), payload.get("question", ""),
                            payload.get("objective", ""), context.get("domain", "")))
                overlap = sorted(tokens & {x.casefold() for x in target.replace("_", " ").split() if len(x) > 1})
                intent_terms = experience_intents[intent]
                intent_match = (outcome in intent_terms or verification in intent_terms or
                                any(term in target.casefold() for term in intent_terms))
                if intent == "WHICH_METHOD_IS_TRANSFERABLE": intent_match = bool(operation or record.get("operation"))
                if intent == "WHAT_DOES_THIS_RESEMBLE":
                    source_terms = set(str(x).casefold() for x in payload.get("structure_terms", []))
                    intent_match = bool(tokens & source_terms) or bool(overlap)
                input_names = set(record.get("input_names", [])) | set(payload.get("inputs", {}).keys())
                operation_match = not required_operation or operation == required_operation
                inputs_match = required_inputs <= input_names
                observed_domain = str(context.get("domain", record.get("domain", "unknown"))).casefold()
                domain_match = domain == "unknown" or observed_domain in {"unknown", domain}
                compatible = operation_match and inputs_match and domain_match
                if not (intent_match or overlap or (required_operation and operation_match)):
                    continue
                contribution = {
                    "operation": operation or None, "outcome": outcome or None,
                    "result_ref": payload.get("execution_id", record.get("execution_ref")),
                    "procedure_bundle_id": payload.get("procedure_bundle_id") or (rid if kind == "NativeProcedureBundleV029" else None),
                    "conditions": list(payload.get("conditions", record.get("conditions", []))),
                    "verification": verification or None,
                    "objective_type": payload.get("objective_type"),
                    "objective_terms": list(payload.get("objective_terms", [])),
                    "relation_families": list(payload.get("relation_families", [])),
                    "relation_ids": list(payload.get("relation_ids", [])),
                    "epistemic_status": context.get("epistemic_status", record.get("epistemic_status", "experience_guidance_not_evidence")),
                }
                score = len(overlap) + (2 if intent_match else 0) + (3 if operation_match and required_operation else 0)
                rows.append({"record_id": rid, "record_kind": kind, "intent": intent,
                    "score": score, "matched_terms": overlap, "compatible": compatible,
                    "domain_match": domain_match, "operation_match": operation_match,
                    "required_inputs_match": inputs_match, "contribution": contribution,
                    "selection_effect": "CANDIDATE_GUIDANCE_ONLY", "memory_code_executed": False,
                    "provenance_ids": record.get("provenance_ids", context.get("provenance_ids", []))})
        rows.sort(key=lambda x: (not x["compatible"], -x["score"], x["record_id"]))
        selected = rows[:limit]
        return {"status": "INTENT_EXPERIENCE_CANDIDATES" if selected else "NO_MATCHING_EXPERIENCE",
                "intent": intent, "objective": objective, "candidates": selected,
                "compatible_count": sum(bool(x["compatible"]) for x in selected),
                "decision_modified": False, "scientific_validation": "not_established",
                "execution_performed": False, "memory_code_executed": False}

    def triage_experience(ctx, data):
        """Classify one stored experience for review without promoting it to knowledge."""
        record_id = str(data.get("experience_id", ""))
        record = ctx.store.get_node(record_id) if record_id else None
        if record is None or ctx.store.node_kind(record_id) not in {"method_experience", "explanatory_path_experience"}:
            raise ValueError("experience_id must reference a stored method or explanatory-path experience")
        relevant = data.get("relevant_to_intent", True)
        replayed = data.get("replay_confirmed", False)
        if not isinstance(relevant, bool) or not isinstance(replayed, bool):
            raise ValueError("relevant_to_intent and replay_confirmed must be explicit booleans")
        evidence_refs = list(dict.fromkeys(str(x) for x in data.get("independent_evidence_refs", []) if x))
        for ref in evidence_refs:
            if ctx.store.get_node(ref) is None and ctx.store.get_relation(ref) is None:
                raise ValueError(f"Unknown evidence reference: {ref}")
        payload = record.get("payload", {})
        outcome = str(payload.get("outcome", "unknown")).casefold()
        record_type = str(payload.get("record_type", record.get("record_type", ""))).casefold()
        if not relevant:
            action = "OMIT_FROM_CURRENT_SELECTION"
        elif outcome in {"unknown", "partial", "inconclusive"} or record.get("epistemic_status") in {"hypothesis", "candidate"}:
            action = "REVIEW_OR_REACQUIRE"
        elif replayed and evidence_refs:
            action = "CANDIDATE_FOR_GOVERNED_REVIEW"
        else:
            action = "EXPERIENCE_ONLY"
        prior_failed = set(str(x) for x in data.get("previous_failed_bundle_ids", []))
        bundle_id = payload.get("procedure_bundle_id")
        avoid = bool(outcome in {"failure", "executed_not_verified"} and bundle_id and bundle_id in prior_failed)
        return {"status": "TRIAGED_EXPERIENCE", "experience_id": record_id,
            "action": action, "outcome": outcome, "experience_kind": record_type or record.get("record_type"),
            "procedure_bundle_id": bundle_id, "avoid_same_failed_bundle": avoid,
            "evidence_refs_supplied": evidence_refs, "evidence_independence_verified": False,
            "replay_confirmed_by_caller": replayed, "native_memory_write": False,
            "knowledge_promotion": False, "truth_effect": False,
            "limitation": "Triage is a candidate review policy; caller-supplied evidence references are not independently validated here."}

    def operation_fingerprint(operation):
        if operation not in _native_operation_ids():
            raise ValueError("procedure must reference an allowlisted native operation")
        module_path = Path(__file__).resolve()
        module_hash = hashlib.sha256(module_path.read_bytes()).hexdigest()
        contract = _native_operation_contracts()[operation]
        dependency_name = "sympy" if operation.startswith("math.") else "pint" if operation == "units.convert" else None
        dependency = None
        if dependency_name:
            try: dependency = {"name": dependency_name, "version": importlib.metadata.version(dependency_name)}
            except importlib.metadata.PackageNotFoundError: dependency = {"name": dependency_name, "version": "unavailable"}
        return {"capability": "method.execute", "operation": operation,
                "module": "worldgraph.method_engine", "symbol": "install_method_engine.execute",
                "module_sha256": module_hash, "contract_sha256": hashlib.sha256(
                    json.dumps(contract, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest(),
                "dependency": dependency}

    def persist_procedure_bundle(ctx, execution, conditions=None):
        data = execution.get("payload", {})
        operation = str(data.get("operation", ""))
        fingerprint = operation_fingerprint(operation)
        inputs = dict(data.get("inputs", {}))
        bundle_id = stable_identifier("worldgraph.v029.procedure-bundle", operation,
                                      sorted(inputs), data.get("conditions", []), fingerprint)
        existing = ctx.store.get_node(bundle_id)
        if existing:
            return existing
        required = list(_native_operation_contracts()[operation].get("inputs", []))
        item = {"id": bundle_id, "label": f"Replayable native procedure: {operation}",
                "record_type": "native_procedure_bundle_v029", "operation": operation,
                "capability_ref": "method.execute", "module_ref": fingerprint["module"],
                "symbol_ref": fingerprint["symbol"], "code_fingerprint": fingerprint,
                "dependency_versions": [fingerprint["dependency"]] if fingerprint.get("dependency") else [],
                "input_names": required, "input_values": inputs,
                "parameters": {key: inputs[key] for key in required if key in inputs},
                "conditions": list(conditions if conditions is not None else data.get("conditions", [])),
                "execution_ref": execution.get("id"), "verification_status": data.get("status", "unverified"),
                "replay_policy": {"allowlisted_operation_only": True, "memory_code_is_data": True,
                                  "dynamic_import": False, "eval_exec": False,
                                  "requires_fingerprint_match": True},
                "epistemic_status": "observed_procedure_candidate",
                "provenance_ids": [execution["id"]] if execution.get("id") else [],
                "context": {"source_instructions_executed": False,
                            "procedure_reuse_requires_input_and_condition_check": True}}
        ctx.store.put_node(item, "NativeProcedureBundleV029")
        ctx.store.save_event("method.procedure_bundle_recorded", {"bundle_id": bundle_id,
                              "operation": operation, "execution_ref": execution.get("id"),
                              "code_fingerprint": fingerprint["module_sha256"]})
        return item

    def execute(ctx, data):
        op=str(data.get("operation", "")); result: dict[str, Any]; conditions=list(data.get("conditions", []))
        if op=="math.parse_explicit":
            expr=_expr(str(data.get("expression", "")))
            import sympy as sp
            result={"provided_expression":str(data.get("expression","")),"parsed_expression":str(expr),"symbols":sorted(str(x) for x in expr.free_symbols),"functions":sorted(str(x.func) for x in expr.atoms(sp.Function)),"conditions":data.get("conditions",[]),"units":data.get("units"),"domain":data.get("domain"),"interpretation_inferred_from_name":False,"syntax_verified":True,"verification_scope":"restricted_safe_AST_parse","verified":True,"scientific_validation":"not_established"}
        elif op=="math.evaluate_arithmetic":
            source = str(data.get("expression", "")).strip()
            if not source or len(source) > 2048:
                raise ValueError("Arithmetic expression must contain 1 to 2048 characters")
            tree = ast.parse(source, mode="eval")
            exact = _evaluate_exact_arithmetic(tree.body)
            result = {"expression": source, "result": _fraction_text(exact),
                      "numerator": exact.numerator, "denominator": exact.denominator,
                      "verified": True, "verification_scope": "exact_restricted_ast_evaluation",
                      "scientific_validation": "not_established", "arbitrary_code_executed": False}
        elif op in {"math.simplify", "math.differentiate", "math.integrate", "math.substitute", "math.solve"}:
            import sympy as sp
            expr=_expr(str(data.get("expression", "")))
            if op=="math.simplify": result={"expression":str(expr),"result":str(sp.simplify(expr)),"verified":sp.simplify(expr-sp.simplify(expr))==0}
            elif op=="math.differentiate":
                variable=sp.Symbol(str(data.get("variable","x"))); value=sp.diff(expr,variable); result={"expression":str(expr),"variable":str(variable),"result":str(value),"verified":True}
            elif op=="math.integrate":
                variable=sp.Symbol(str(data.get("variable","x"))); value=sp.integrate(expr,variable); result={"expression":str(expr),"variable":str(variable),"result":str(value),"verified":sp.diff(value,variable)==expr}
            elif op=="math.substitute":
                substitutions=data.get("substitutions",{}); value=expr.subs({sp.Symbol(str(k)):_expr(str(v)) for k,v in substitutions.items()}); result={"expression":str(expr),"substitutions":substitutions,"result":str(value),"verified":True}
            else:
                variable=sp.Symbol(str(data.get("variable","x"))); value=sp.solve(expr,variable); result={"expression":str(expr),"variable":str(variable),"solutions":[str(x) for x in value],"verified":all(sp.simplify(expr.subs(variable,x))==0 for x in value)}
        elif op=="units.convert":
            import pint
            registry_units=pint.UnitRegistry(); quantity=registry_units.Quantity(float(data["value"]),str(data["from_unit"])); converted=quantity.to(str(data["to_unit"]))
            result={"value":float(data["value"]),"from_unit":str(data["from_unit"]),"converted_value":float(converted.magnitude),"to_unit":str(data["to_unit"]),"dimensionality":str(quantity.dimensionality),"verified":True}
        elif op=="geometry.distance":
            left,right=list(data["left"]),list(data["right"])
            if len(left)!=len(right) or not left: raise ValueError("Coordinates must have the same nonzero dimension")
            result={"distance":math.dist([float(x) for x in left],[float(x) for x in right]),"dimension":len(left),"metric":"euclidean","verified":True}
        elif op=="statistics.describe":
            values=[float(x) for x in data.get("values", [])]
            if not values or any(not math.isfinite(x) for x in values): raise ValueError("At least one finite numeric value is required")
            ordered=sorted(values); n=len(values); median=(ordered[n//2] if n%2 else (ordered[n//2-1]+ordered[n//2])/2)
            mean=sum(values)/n; result={"count":n,"mean":mean,"median":median,"variance_population":sum((x-mean)**2 for x in values)/n,"min":min(values),"max":max(values),"verified":True}
        else: raise ValueError("Operation is not in the native allowlist")
        execution_id=stable_identifier("worldgraph.v017.method_execution",op,data)
        record={"id":execution_id,"label":f"Executed {op}","record_type":"method_execution","payload":{"operation":op,"inputs":{k:v for k,v in data.items() if k!="operation"},"conditions":conditions,"result":result,"status":"executed_and_result_checked" if result.get("verified") else "executed_not_verified","instructions_from_source_executed":False},"context":{"epistemic_status":"computed","created_at":utc_now()}}
        ctx.store.put_node(record,"method_execution"); ctx.store.save_event("method.execution",record["payload"]|{"execution_id":execution_id})
        procedure = persist_procedure_bundle(ctx, record, conditions)
        record["payload"]["procedure_bundle_id"] = procedure["id"]
        ctx.store.put_node(record, "method_execution")
        experience = record_experience(ctx, {"execution_id": execution_id})
        record["payload"]["experience_id"] = experience["experience"]["id"]
        return {"status":record["payload"]["status"],"execution":record,"result":result}

    # Experience is data in the shared UWG graph. It may rank a native
    # operation for retrieval, but it never changes the allowlist or executes
    # instructions acquired from a document.
    def record_experience(ctx, data):
        execution_id = str(data.get("execution_id", ""))
        execution = ctx.store.get_node(execution_id) if execution_id else None
        if execution_id and not execution:
            raise ValueError("execution_id must reference a persisted execution")
        operation = str(data.get("operation") or (execution or {}).get("payload", {}).get("operation", ""))
        if operation not in _native_operation_ids():
            raise ValueError("experience must reference an allowlisted native operation")
        outcome = str(data.get("outcome") or ((execution or {}).get("payload", {}).get("status", "unknown")))
        if outcome not in {"success", "partial", "failure", "unknown", "executed_and_result_checked", "executed_not_verified"}:
            raise ValueError("unsupported experience outcome")
        inputs = dict(data.get("inputs") or (execution or {}).get("payload", {}).get("inputs", {}))
        context = dict(data.get("context") or {})
        eid = stable_identifier("worldgraph.v018.method_experience", operation, inputs, context, outcome)
        bundle = persist_procedure_bundle(ctx, execution, data.get("conditions")) if execution else None
        item = {"id": eid, "label": f"Method experience: {operation}", "record_type": "method_experience", "payload": {"operation": operation, "inputs": inputs, "execution_id": execution_id, "procedure_bundle_id": bundle.get("id") if bundle else None, "outcome": outcome, "result": (execution or {}).get("payload", {}).get("result"), "conditions": list(data.get("conditions", [])), "verification": (execution or {}).get("payload", {}).get("status", "unverified"), "reusable_as_evidence": False}, "context": {**context, "epistemic_status": "observed_process", "provenance_ids": [execution_id] if execution_id else []}}
        ctx.store.put_node(item, "method_experience")
        ctx.store.save_event("method.experience_recorded", {"experience_id": eid, "operation": operation, "outcome": outcome, "execution_id": execution_id})
        return {"status": "recorded", "experience": item, "truth_effect": False}

    def replay_procedure(ctx, data):
        bundle_id = str(data.get("bundle_id", ""))
        bundle = ctx.store.get_node(bundle_id)
        if not bundle or ctx.store.node_kind(bundle_id) != "NativeProcedureBundleV029":
            raise ValueError("bundle_id must identify a persisted native procedure bundle")
        operation = str(bundle.get("operation", ""))
        if operation not in _native_operation_ids():
            raise ValueError("remembered operation is no longer allowlisted")
        current = operation_fingerprint(operation)
        if current != bundle.get("code_fingerprint"):
            return {"status": "stale_procedure_reference", "bundle_id": bundle_id,
                    "stored_fingerprint": bundle.get("code_fingerprint"), "current_fingerprint": current,
                    "execution_performed": False}
        if data.get("operation") and data["operation"] != operation:
            raise ValueError("replay cannot change the remembered operation")
        replay_inputs = dict(bundle.get("input_values", {}))
        overrides = dict(data.get("inputs", {}))
        replay_inputs.update(overrides)
        missing = [key for key in _native_operation_contracts()[operation].get("inputs", []) if key not in replay_inputs]
        if missing: raise ValueError("replay is missing required inputs: " + ", ".join(missing))
        problem_id = str(data.get("problem_id", ""))
        problem = ctx.store.get_node(problem_id) if problem_id else None
        if problem_id and not problem:
            raise ValueError("problem_id must reference a stored cognitive problem")
        replay_inputs.update({"operation": operation, "conditions": list(bundle.get("conditions", []))})
        result = execute(ctx, replay_inputs)
        replay_id = stable_identifier("worldgraph.v029.procedure-replay", bundle_id,
                                      result["execution"]["id"], overrides)
        receipt = {"id": replay_id, "label": f"Procedure replay: {operation}",
                   "record_type": "native_procedure_replay_v029", "bundle_id": bundle_id,
                   "execution_id": result["execution"]["id"], "operation": operation,
                   "overrides": overrides, "conditions": bundle.get("conditions", []),
                   "status": result["status"], "result": result["result"],
                   "fingerprint_verified": True, "arbitrary_code_executed": False,
                   "epistemic_status": "computed_replay_candidate",
                   "provenance_ids": [bundle_id, result["execution"]["id"]]}
        ctx.store.put_node(receipt, "NativeProcedureReplayV029")
        reintegrated = None
        if problem_id:
            problem.setdefault("method_execution_ids", [])
            problem.setdefault("method_replay_ids", [])
            problem.setdefault("method_results", [])
            problem["method_execution_ids"] = list(dict.fromkeys([*problem["method_execution_ids"], result["execution"]["id"]]))
            problem["method_replay_ids"] = list(dict.fromkeys([*problem["method_replay_ids"], replay_id]))
            problem["method_results"].append({"execution_id": result["execution"]["id"], "operation": operation,
                                               "result": result["result"], "verification_scope": result["result"].get("verification_scope"),
                                               "epistemic_status": "computed_replay_candidate"})
            ctx.store.put_node(problem, ctx.store.node_kind(problem_id) or "cognitive_problem")
            ctx.store.save_event("method.procedure_reintegrated", {"problem_id": problem_id, "bundle_id": bundle_id,
                                  "replay_id": replay_id, "execution_id": result["execution"]["id"]})
            reintegrated = problem_id
        return {"status": "replayed" if result["status"] == "executed_and_result_checked" else "partial",
                "receipt": receipt, "execution": result["execution"], "result": result["result"],
                "procedure_bundle_id": bundle_id, "verified": bool(result["result"].get("verified")),
                "reintegrated_problem_id": reintegrated}

    def retrieve_procedures(ctx, data):
        query = str(data.get("query", "")).casefold().replace("_", " ")
        required = set(data.get("required_inputs", [])); target = dict(data.get("target_context", {}))
        rows = ctx.store.list_nodes("NativeProcedureBundleV029", max(1, min(int(data.get("scan_limit", 500)), 1000)))
        ranked = []
        for row in rows:
            operation = str(row.get("operation", "")); contract = _native_operation_contracts().get(operation)
            if not contract: continue
            names = set(operation.replace(".", " ").replace("_", " ").split()) | set(row.get("input_names", []))
            overlap = len(names & set(query.split())) + len(required & set(contract.get("inputs", [])))
            context_ok = all(target.get(key) == value for key, value in contract.get("required_context", {}).items())
            fingerprint_ok = operation_fingerprint(operation) == row.get("code_fingerprint")
            ranked.append({"bundle_id": row["id"], "operation": operation, "score": overlap,
                           "preconditions": contract.get("preconditions"), "required_inputs": contract.get("inputs", []),
                           "compatible": context_ok and fingerprint_ok,
                           "fingerprint_status": "MATCH" if fingerprint_ok else "STALE",
                           "experience_ref": row.get("execution_ref"), "procedure": row})
        ranked.sort(key=lambda x: (not x["compatible"], -x["score"], x["bundle_id"]))
        return {"status": "procedure_candidates" if ranked else "no_procedure_candidates",
                "candidates": ranked[:max(1, min(int(data.get("limit", 10)), 50))],
                "execution_performed": False, "memory_contains_executable_code": False}

    def select(ctx, data):
        query = str(data.get("query", "")).casefold()
        requested = set(data.get("required_inputs", []))
        target = dict(data.get("target_context") or {})
        intent_result = None
        if data.get("experience_intent"):
            intent_result = retrieve_experience_by_intent(ctx, {
                "intent": data["experience_intent"], "objective": data.get("query", ""),
                "domain": target.get("domain", "unknown"), "required_inputs": list(requested),
                "limit": 20})
        intent_operations = {item.get("contribution", {}).get("operation") for item in (intent_result or {}).get("candidates", [])
                            if item.get("compatible") and item.get("contribution", {}).get("operation")}
        experiences = ctx.store.list_nodes("method_experience", max(1, min(int(data.get("scan_limit", 500)), 1000)))
        bundles = ctx.store.list_nodes("NativeProcedureBundleV029", max(1, min(int(data.get("scan_limit", 500)), 1000)))
        ranked = []
        for operation, preconditions in _native_operation_contracts().items():
            terms = set(operation.replace(".", " ").replace("_", " ").casefold().split())
            for name in preconditions.get("inputs", []):
                terms.update(name.casefold().replace("_", " ").split())
            score = len(terms & set(query.replace("_", " ").split()))
            if requested:
                score += len(requested & set(preconditions.get("inputs", [])))
            compatible = all(target.get(k) == v for k, v in preconditions.get("required_context", {}).items())
            history = [x for x in experiences if x.get("payload", {}).get("operation") == operation]
            successes = sum(x.get("payload", {}).get("outcome") in {"success", "executed_and_result_checked"} for x in history)
            failures = sum(x.get("payload", {}).get("outcome") in {"failure", "executed_not_verified"} for x in history)
            procedure_refs = [x["id"] for x in bundles if x.get("operation") == operation
                              and x.get("code_fingerprint") == operation_fingerprint(operation)]
            if compatible:
                intent_match = operation in intent_operations
                ranked.append({"operation": operation, "score": score + (2 if intent_match else 0), "base_score": score,
                    "experience_intent_match": intent_match, "preconditions": preconditions, "compatible": True,
                    "prior_experiences": len(history), "prior_successes": successes, "prior_failures": failures,
                    "procedure_bundle_ids": procedure_refs, "fingerprint_compatible_procedure_count": len(procedure_refs), "selection_status": "candidate"})
        ranked.sort(key=lambda x: (x["score"], x["fingerprint_compatible_procedure_count"], x["prior_successes"] - x["prior_failures"]), reverse=True)
        return {"status": "candidates" if ranked else "no_compatible_operations", "candidates": ranked[:max(1, min(int(data.get("limit", 5)), 20))], "execution_performed": False, "ranking_is_not_validation": True}

    def compose(ctx, data):
        steps = list(data.get("steps") or [])
        if not steps or len(steps) > 8:
            raise ValueError("a composed method requires 1 to 8 allowlisted steps")
        # Stable topological ordering for typed plans. Legacy linear plans
        # retain their original order and implicit previous-step dependency.
        ids = [str(step.get("step_id") or f"step-{i}") for i, step in enumerate(steps)]
        if len(set(ids)) != len(ids):
            raise ValueError("composed step_id values must be unique")
        by_id = dict(zip(ids, steps))
        declared = {}
        for i, step in enumerate(steps):
            raw_dependencies = step.get("depends_on")
            deps = list(raw_dependencies) if isinstance(raw_dependencies, list) else ([ids[i-1]] if i and raw_dependencies is None else [])
            if any(str(dep) not in by_id for dep in deps) or ids[i] in deps:
                raise ValueError(f"step {ids[i]} has an unknown or self dependency")
            declared[ids[i]] = list(dict.fromkeys(str(dep) for dep in deps))
        ordered_ids = []
        pending = list(ids)
        while pending:
            ready = next((sid for sid in pending if all(dep in ordered_ids for dep in declared[sid])), None)
            if ready is None:
                raise ValueError("composed plan dependencies contain a cycle")
            ordered_ids.append(ready); pending.remove(ready)
        ordered_steps = [(sid, by_id[sid]) for sid in ordered_ids]
        problem_id = str(data.get("problem_id", ""))
        problem = ctx.store.get_node(problem_id) if problem_id else None
        if problem_id and not problem:
            raise ValueError("problem_id must reference a stored cognitive problem")
        results = []
        state = dict(data.get("inputs") or {})
        results_by_step = {}

        def resolve_typed_reference(value, current_step):
            if not (isinstance(value, dict) and isinstance(value.get("$ref"), str)):
                return value
            ref = value["$ref"].split(".")
            if len(ref) < 2 or ref[0] not in results_by_step:
                raise ValueError("typed references must name a completed step and result path")
            if ref[0] not in declared[current_step]:
                raise ValueError("typed result reference must be declared in depends_on")
            item = results_by_step[ref[0]]
            for segment in ref[1:]:
                if segment == "result":
                    item = item.get("result") if isinstance(item, dict) else None
                elif isinstance(item, dict) and segment in item:
                    item = item[segment]
                else:
                    raise ValueError(f"typed result path is unavailable: {value['$ref']}")
            return item

        for index, (step_id, step) in enumerate(ordered_steps):
            operation = str(step.get("operation", ""))
            if operation not in _native_operation_ids():
                raise ValueError(f"step {index} is not allowlisted")
            arguments = dict(state)
            step_inputs = dict(step.get("inputs") or {})
            for key, value in list(step_inputs.items()):
                value = resolve_typed_reference(value, step_id)
                if value == "$previous_result":
                    step_inputs[key] = state.get("result")
                elif isinstance(value, str) and value.startswith("$previous_result."):
                    step_inputs[key] = state.get("result", {}).get(value.split(".", 1)[1])
                else:
                    step_inputs[key] = value
            arguments.update(step_inputs)
            arguments["operation"] = operation
            try:
                result = execute(ctx, arguments)
            except Exception as exc:
                failure = {"step": index, "step_id": step_id, "depends_on": declared[step_id], "operation": operation, "error_type": type(exc).__name__, "message": str(exc)[:300], "status": "failed_precondition_or_execution"}
                results.append(failure)
                break
            step_receipt = {"step": index, "step_id": step_id, "depends_on": declared[step_id], "operation": operation, "status": result["status"], "execution_id": result["execution"]["id"], "result": result["result"]}
            results.append(step_receipt)
            results_by_step[step_id] = step_receipt
            state = {"result": dict(result["result"])}
            if result["status"] != "executed_and_result_checked":
                break
        status = "executed_and_checked" if len(results) == len(steps) and all(x.get("status") == "executed_and_result_checked" for x in results) else "partial_or_failed"
        plan_id = stable_identifier("worldgraph.v018.method_plan", steps, data.get("inputs", {}), data.get("context", {}))
        execution_ids = [str(x.get("execution_id")) for x in results if x.get("execution_id")]
        item = {"id": plan_id, "label": str(data.get("label", "Composed native method")), "record_type": "method_plan_execution", "payload": {"steps": steps, "results": results, "execution_ids": execution_ids, "problem_id": problem_id or None, "status": status, "external_instructions_executed": False}, "context": {"epistemic_status": "computed", **dict(data.get("context") or {})}}
        ctx.store.put_node(item, "method_plan_execution")
        if problem is not None:
            plan_refs = list(problem.get("method_composition_ids", []))
            if plan_id not in plan_refs: plan_refs.append(plan_id)
            prior_execs = list(problem.get("method_execution_ids", []))
            problem["method_composition_ids"] = plan_refs
            problem["method_execution_ids"] = list(dict.fromkeys([*prior_execs, *execution_ids]))
            ctx.store.put_node(problem, ctx.store.node_kind(problem_id) or "cognitive_problem")
        ctx.store.save_event("method.plan_executed", {"plan_id": plan_id, "status": status, "step_count": len(results)})
        return {"status": status, "plan": item, "results": results, "verified": status == "executed_and_checked", "reintegrated_problem_id": problem_id or None}

    def operations(ctx, _):
        operations=_native_operation_contracts()
        operations.update(getattr(engine,"cognitive_method_registry",{}))
        return {"status":"available","operations":operations}
    registry.register(CapabilityDescriptor(name="method.execute",version="0.17",description="Run one allowlisted and input-validated mathematical, unit, geometry or descriptive-statistics operation",inputs=["operation and typed values"],outputs=["persisted method execution record","checked result"]),execute)
    registry.register(CapabilityDescriptor(name="method.registry",version="0.17",description="List allowlisted native operations and preconditions",outputs=["operation contracts"]),operations)
    registry.register(CapabilityDescriptor(name="method.select",version="0.18",description="Rank compatible allowlisted operations using explicit inputs and persisted UWG experience; never execute during selection"),select)
    registry.register(CapabilityDescriptor(name="method.compose",version="0.18",description="Execute a bounded sequence of allowlisted native operations and persist each result and the plan"),compose)
    registry.register(CapabilityDescriptor(name="method.record_experience",version="0.18",description="Persist a provenance-linked method execution experience in the shared graph"),record_experience)
    registry.register(CapabilityDescriptor(name="method.procedure.replay",version="0.29",description="Replay a referenced, fingerprint-checked allowlisted UWG operation from a persisted procedure record",inputs=["bundle_id", "optional typed inputs"],outputs=["checked execution and replay receipt"]),replay_procedure)
    registry.register(CapabilityDescriptor(name="method.procedure.retrieve",version="0.29",description="Retrieve procedure references by required inputs and allowlist compatibility",inputs=["query", "required_inputs"],outputs=["ranked native procedure references"]),retrieve_procedures)
    registry.register(CapabilityDescriptor(name="method.experience.intent_retrieve",version="0.29",description="Retrieve typed procedural and cognitive experience by historical meaning-query intent; returns bounded candidate contributions without execution",inputs=["intent", "objective", "domain", "required_operation", "required_inputs"],outputs=["ranked experience contributions with compatibility and provenance"]),retrieve_experience_by_intent)
    registry.register(CapabilityDescriptor(name="method.experience.triage",version="0.29",description="Triage a persisted experience for reuse or review without promoting outcomes to knowledge",inputs=["experience_id", "relevant_to_intent", "independent_evidence_refs", "replay_confirmed"],outputs=["candidate reuse/review policy and failure avoidance flag"]),triage_experience)


def _native_operation_contracts():
    return {
        "math.evaluate_arithmetic": {"inputs": ["expression"], "required_context": {}, "preconditions": "literal arithmetic AST only; exact rational result; bounded integer exponents"},
        "math.simplify": {"inputs": ["expression"], "required_context": {}, "preconditions": "safe arithmetic AST"},
        "math.differentiate": {"inputs": ["expression", "variable"], "required_context": {}, "preconditions": "symbolic expression and variable"},
        "math.integrate": {"inputs": ["expression", "variable"], "required_context": {}, "preconditions": "supported symbolic integral"},
        "math.substitute": {"inputs": ["expression", "substitutions"], "required_context": {}, "preconditions": "safe symbolic expressions"},
        "math.solve": {"inputs": ["expression", "variable"], "required_context": {}, "preconditions": "single-variable expression equals zero"},
        "math.parse_explicit": {"inputs": ["expression"], "required_context": {}, "preconditions": "expression supplied explicitly; restricted arithmetic and sin/cos/tan/exp/log/sqrt/abs only"},
        "units.convert": {"inputs": ["value", "from_unit", "to_unit"], "required_context": {}, "preconditions": "compatible units"},
        "geometry.distance": {"inputs": ["left", "right"], "required_context": {}, "preconditions": "same-dimensional coordinates"},
        "statistics.describe": {"inputs": ["values"], "required_context": {}, "preconditions": "nonempty finite numeric values"},
    }


def _native_operation_ids():
    return set(_native_operation_contracts())
