"""Dynamic method selection, composition and governed execution for UWG V0.23.

Plans are assembled from typed operation contracts, then executed only through
registered UWG capabilities or small native verifiers. Acquired text is never
interpreted as executable code.
"""
from __future__ import annotations

import re
from typing import Any

from .contracts import CapabilityDescriptor, RelationRecord, identifier, stable_identifier, utc_now


def _words(text: Any) -> list[str]:
    return [x.casefold() for x in re.findall(r"[\w\u00c0-\u024f]+", str(text))]


def install_cognitive_method_engine_v022(engine, registry) -> None:
    specs: dict[str, dict[str, Any]] = {
        "problem.classify": {"inputs": [["problem_id"]], "outputs": ["problem_context"], "goal_terms": [], "family": "cognitive", "description": "Load and classify a persisted problem record"},
        "problem.decompose": {"inputs": [["problem_context"]], "outputs": ["problem_decomposition"], "goal_terms": [], "family": "cognitive", "description": "Identify typed missing dependencies and bounded subproblems"},
        "memory.retrieve_for_problem": {"inputs": [["problem_context"]], "outputs": ["memory_context"], "goal_terms": [], "family": "memory", "description": "Retrieve relevant UWG graph memory from a classified problem"},
        "memory.fractal_context": {"inputs": [["problem_context"]], "outputs": ["memory_context"], "goal_terms": ["fractal", "scale", "granularity", "multiscale", "broader", "expand"], "family": "memory", "description": "Traverse UWG fractal memory for a scale or context expansion"},
        "memory.context_expand": {"inputs": [["problem_context"], ["problem_decomposition"]], "outputs": ["memory_context"], "goal_terms": ["context", "expand", "broader", "section"], "family": "memory", "description": "Expand retrieval across increasing graph depths and retain scale-specific deltas"},
        "memory.symbolic_context": {"inputs": [["problem_context"]], "outputs": ["memory_context"], "goal_terms": ["symbol", "notation", "meaning", "etymology"], "family": "symbolic", "description": "Retrieve typed ARS/ARD and symbol records when representation cues apply"},
        "memory.multidimensional_context": {"inputs": [["problem_context"]], "outputs": ["memory_context"], "goal_terms": ["quantity", "dimension", "unit", "pointcloud", "measurement"], "family": "multidimensional", "description": "Retrieve compatible declared spaces, points, units and quantitative records"},
        "memory.group_occurrences": {"inputs": [["memory_context"]], "outputs": ["identity_groups"], "goal_terms": [], "family": "memory", "description": "Group occurrences only by stable identity and preserve contextual variants"},
        "experience.retrieve": {"inputs": [["problem_context"], ["problem_decomposition"]], "outputs": ["experience_context"], "goal_terms": [], "family": "learning", "description": "Retrieve prior method experiences by problem structure and preconditions"},
        "experience.compare": {"inputs": [["experience_context"]], "outputs": ["experience_comparison"], "goal_terms": [], "family": "learning", "description": "Compare compatible and incompatible prior procedure traces"},
        "problem.reconstruct": {"inputs": [["problem_context"], ["memory_context"]], "outputs": ["reconstruction"], "goal_terms": [], "family": "cognitive", "description": "Reconstruct a persisted cognitive problem using activated graph memory"},
        "semantics.reconstruct_from_memory": {"inputs": [["problem_context"], ["memory_context"], ["identity_groups"], ["experience_comparison"]], "outputs": ["reconstruction"], "goal_terms": [], "family": "semantic", "description": "Resolve a source-local reference with structured memory anchors and prior attempts"},
        "language.reconstruct_arguments": {"inputs": [["problem_context"], ["memory_context"], ["experience_comparison"]], "outputs": ["reconstruction"], "goal_terms": [], "family": "linguistic", "description": "Recover explicitly represented predicate roles and preserve absent arguments"},
        "semantics.compose_propositions": {"inputs": [["problem_context"], ["memory_context"], ["experience_comparison"]], "outputs": ["reconstruction"], "goal_terms": [], "family": "semantic", "description": "Compose linked source propositions while preserving scope and conditions"},
        "language.reformulate_proposition": {"inputs": [["problem_context"], ["experience_comparison"]], "outputs": ["reconstruction"], "goal_terms": [], "family": "linguistic", "description": "Realize a persisted proposition through the existing trusted realizer"},
        "problem.verify": {"inputs": [["problem_context"], ["reconstruction"]], "outputs": ["verification"], "goal_terms": [], "family": "verification", "description": "Check source identity, antecedent scope and safe abstention; not scientific truth"},
        "math.simplify": {"inputs": [["expression"]], "outputs": ["simplified_expression"], "goal_terms": ["simplify", "simplification", "simplified"], "family": "mathematics", "description": "Simplify a safe symbolic expression using the native method executor"},
        "math.differentiate": {"inputs": [["simplified_expression", "expression"], ["variable"]], "outputs": ["derivative"], "goal_terms": ["differentiate", "derivative", "differentiate"], "family": "mathematics", "description": "Differentiate a safe symbolic expression using the native method executor"},
        "math.integrate": {"inputs": [["expression"], ["variable"]], "outputs": ["integral"], "goal_terms": ["integrate", "integral", "antiderivative"], "family": "mathematics", "description": "Integrate a safe symbolic expression using the native method executor"},
        "math.substitute": {"inputs": [["expression"], ["substitutions"]], "outputs": ["substituted_expression"], "goal_terms": ["substitute", "substitution", "evaluate_at"], "family": "mathematics", "description": "Substitute safe symbolic values in a supported expression"},
        "math.solve": {"inputs": [["expression"], ["variable"]], "outputs": ["solutions"], "goal_terms": ["solve", "solution", "solve_for"], "family": "mathematics", "description": "Solve a single-variable symbolic expression interpreted as equal to zero"},
        "math.verify_derivative": {"inputs": [["simplified_expression", "expression"], ["variable"], ["derivative"]], "outputs": ["verification"], "goal_terms": [], "family": "verification", "description": "Independently compare a candidate derivative against SymPy differentiation"},
        "math.verify_integral": {"inputs": [["expression"], ["variable"], ["integral"]], "outputs": ["verification"], "goal_terms": [], "family": "verification", "description": "Verify a candidate antiderivative by differentiating it"},
        "units.convert": {"inputs": [["value"], ["from_unit"], ["to_unit"]], "outputs": ["converted_quantity"], "goal_terms": ["convert", "conversion", "unit", "units"], "family": "physical", "description": "Convert compatible units with the existing Pint-backed executor"},
        "geometry.distance": {"inputs": [["left"], ["right"]], "outputs": ["distance"], "goal_terms": ["distance", "geometry", "geometric"], "family": "geometry", "description": "Compute Euclidean distance for compatible coordinate vectors"},
        "statistics.describe": {"inputs": [["values"]], "outputs": ["statistics"], "goal_terms": ["statistics", "describe", "mean", "median", "variance"], "family": "statistics", "description": "Describe a finite numeric sample using the existing native executor"},
    }
    engine.cognitive_method_registry = {name: {"inputs": [alt[0] if len(alt) == 1 else "|".join(alt) for alt in item["inputs"]], "outputs": item["outputs"], "preconditions": item["description"], "family": item["family"], "execution": "registered_v0.23_adapter"} for name, item in specs.items()}

    def problem_record(ctx, problem_id: str) -> dict:
        item = ctx.store.get_node(problem_id)
        if not item or ctx.store.node_kind(problem_id) != "cognitive_reconstruction_problem":
            raise ValueError("problem_id must identify a persisted cognitive reconstruction problem")
        return item

    def experiences(ctx, family: str | None = None) -> list[dict]:
        rows = ctx.store.list_nodes("cognitive_method_experience", 1000)
        return [r for r in rows if family is None or r.get("payload", {}).get("family") == family]

    def _math_targets(objective: str, inputs: dict) -> list[str]:
        words = _words(objective)
        found=[]
        for name, spec in specs.items():
            if spec["family"] not in {"mathematics", "physical", "geometry", "statistics"}:
                continue
            indexes=[i for i,w in enumerate(words) if w in spec["goal_terms"]]
            if indexes:
                found.append((min(indexes),name))
        targets=list(dict.fromkeys(name for _,name in sorted(found)))
        if "math.differentiate" in targets and "math.verify_derivative" not in targets:
            targets.append("math.verify_derivative")
        if "math.integrate" in targets and "math.verify_integral" not in targets:
            targets.append("math.verify_integral")
        if any(name in targets for name in ("math.differentiate", "math.integrate", "math.solve")):
            inputs.setdefault("variable", "x")
        if not targets and all(k in inputs for k in ("value","from_unit","to_unit")):
            targets=["units.convert"]
        if not targets and "values" in inputs and any(w in words for w in ("statistics","describe","mean","median")):
            targets=["statistics.describe"]
        return targets

    def _profile(ctx, target_ops: list[str], problem_type: str, strategy: str) -> list[dict]:
        desired=tuple(target_ops)
        rows=experiences(ctx)
        matched=[]
        for row in rows:
            p=row.get("payload",{})
            if p.get("problem_type")==problem_type and tuple(p.get("target_operations",[]))==desired:
                matched.append(row)
        matched.sort(key=lambda r:r.get("created_at",r.get("payload",{}).get("created_at","")),reverse=True)
        return matched

    def _problem_targets(problem:dict, strategy:str) -> list[str]:
        kind=str(problem.get("problem_type","unknown"))
        base=["problem.decompose"]
        memory_op={"lexical":"memory.retrieve_for_problem","fractal":"memory.fractal_context","progressive_context":"memory.context_expand","symbolic":"memory.symbolic_context","multidimensional":"memory.multidimensional_context"}.get(strategy,"memory.retrieve_for_problem")
        if kind=="reference":
            base += [memory_op,
                     "memory.group_occurrences","experience.retrieve","experience.compare","semantics.reconstruct_from_memory","problem.verify"]
        elif kind=="grammatical":
            base += [memory_op,"experience.retrieve","experience.compare","language.reconstruct_arguments","problem.verify"]
        elif kind=="semantic_composition":
            base += [memory_op,"experience.retrieve","experience.compare","semantics.compose_propositions","problem.verify"]
        elif kind=="reformulation":
            base += ["experience.retrieve","experience.compare","language.reformulate_proposition","problem.verify"]
        else:
            base += ["memory.retrieve_for_problem","experience.retrieve","problem.reconstruct","problem.verify"]
        return base

    def _construct(ctx, payload: dict) -> dict:
        objective=str(payload.get("objective","")).strip()
        inputs=dict(payload.get("inputs") or {})
        problem_id=str(payload.get("problem_id","")).strip()
        problem=problem_record(ctx,problem_id) if problem_id else None
        if problem:
            problem_type=str(problem.get("problem_type","unknown"))
            objective=objective or str(problem.get("defect",problem.get("label","resolve cognitive problem")))
            targets=[]
            family="cognitive"
            memory_strategy=str(payload.get("memory_strategy","lexical"))
            inputs.setdefault("problem_id",problem_id)
            prior_type=[x for x in experiences(ctx) if x.get("payload",{}).get("problem_id")==problem_id]
            tried={x.get("payload",{}).get("memory_strategy") for x in prior_type if x.get("payload",{}).get("outcome") in {"partial","failure"}}
            if not payload.get("memory_strategy") and "lexical" in tried and "fractal" in tried:
                memory_strategy="progressive_context"
            targets=_problem_targets(problem,memory_strategy)
        else:
            if not objective: raise ValueError("method selection requires an objective or problem_id")
            targets=_math_targets(objective,inputs)
            if not targets:
                return {"status":"no_compatible_method", "objective":objective,"candidate_methods":[],"reason":"No registered operation matches the requested objective and available inputs."}
            family="scientific"
            problem_type="mathematical" if any(specs[t]["family"]=="mathematics" for t in targets) else specs[targets[-1]]["family"]
            memory_strategy="not_applicable"
        history=_profile(ctx,targets,problem_type,memory_strategy)
        compatible_history=[x for x in history if x.get("payload",{}).get("outcome") in {"success","verified_in_scope"}]
        failed_history=[x for x in history if x.get("payload",{}).get("outcome") in {"partial","failure"}]
        if problem and not payload.get("memory_strategy") and failed_history:
            previous_strategies=[x.get("payload",{}).get("memory_strategy") for x in failed_history]
            if previous_strategies and all(x=="lexical" for x in previous_strategies):
                memory_strategy="fractal"
        initial=set(inputs)
        steps=[]; available=set(initial); visiting=set()

        def produce(field: str) -> None:
            if field in available: return
            providers=[n for n,s in specs.items() if field in s["outputs"]]
            if field=="memory_context":
                preferred={"lexical":"memory.retrieve_for_problem","fractal":"memory.fractal_context","progressive_context":"memory.context_expand","symbolic":"memory.symbolic_context","multidimensional":"memory.multidimensional_context"}.get(memory_strategy,"memory.retrieve_for_problem")
                providers.sort(key=lambda n: (n!=preferred,n))
            if not providers: raise ValueError(f"No registered operation can produce required input {field!r}")
            chosen=providers[0]
            if chosen in visiting: raise ValueError(f"Cyclic method dependency while producing {field!r}")
            visiting.add(chosen); ensure_operation(chosen); visiting.remove(chosen)

        def ensure_operation(name: str) -> None:
            if any(x["operation"]==name for x in steps):
                return
            spec=specs[name]
            chosen_bindings={}
            for group in spec["inputs"]:
                available_options=[f for f in group if f in available]
                if available_options:
                    chosen_bindings[group[0] if len(group)==1 else name+"::"+"|".join(group)]=available_options[0]
                    continue
                possible=[]
                for field in group:
                    candidate=[provider for provider,s in specs.items() if field in s["outputs"] and provider!=name]
                    possible.extend((field,provider) for provider in candidate)
                if not possible:
                    raise ValueError(f"Preconditions for {name} are missing: one of {group}")
                if len(group)>1:
                    possible.sort(key=lambda pair:(0 if pair[0]==group[0] else 1, pair[1]))
                field,provider=possible[0]
                produce(field)
                if field not in available: raise ValueError(f"Producer {provider} did not provide {field}")
                chosen_bindings[group[0] if len(group)==1 else name+"::"+"|".join(group)]=field
            steps.append({"operation":name,"inputs":chosen_bindings,"outputs":list(spec["outputs"]),"family":spec["family"],"preconditions":spec["description"]})
            available.update(spec["outputs"])

        try:
            for target in targets:
                ensure_operation(target)
        except ValueError as exc:
            return {"status":"preconditions_missing","objective":objective,"problem_id":problem_id or None,"target_operations":targets,"reason":str(exc),"missing_inputs":[str(exc)]}
        # A compatible successful experience is used as a validated plan seed.
        # Its steps are rechecked against current contracts and inputs before use.
        reused=None
        if compatible_history:
            prior=compatible_history[0]
            prior_ops=prior.get("payload",{}).get("operations",[])
            planned=[x["operation"] for x in steps]
            if prior_ops==planned and all(op in specs for op in prior_ops):
                reused=prior
        plan_id=stable_identifier("worldgraph.v023.method_plan",problem_id or "",objective,inputs,[x["operation"] for x in steps],memory_strategy)
        plan={"id":plan_id,"label":f"Dynamic method plan: {objective[:100]}","record_type":"dynamic_method_composition",
              "objective":objective,"problem_id":problem_id or None,"problem_type":problem_type,"family":family,
              "target_operations":targets,"steps":steps,"initial_inputs":inputs,"memory_strategy":memory_strategy,
              "preconditions_satisfied_at_planning":True,"epistemic_status":"candidate_plan","execution_status":"not_executed",
              "experience":{"compatible_count":len(compatible_history),"failed_count":len(failed_history),"reused_experience_id":reused.get("id") if reused else None,"influenced_plan":bool(reused)},
              "provenance_ids":([problem.get("original_proposition",{}).get("source_id")] if problem and problem.get("original_proposition",{}).get("source_id") else list(inputs.get("provenance_ids",[]))),
              "created_at":utc_now(),"context":{"planner":"contract_dependency_graph_v023","arbitrary_source_instructions_executed":False}}
        return {"status":"method_selected","plan":plan,"candidate_methods":targets,"reused_experience":reused,"prior_failed_experiences":failed_history[:5],"selection_basis":{"objective_terms":_words(objective),"problem_type":problem_type,"contracts_checked":True,"required_inputs":sorted(initial),"produced_fields":sorted(available)}}

    def select(ctx,payload):
        selected=_construct(ctx,payload)
        if selected.get("plan"):
            ctx.store.put_node(selected["plan"],"dynamic_method_composition")
            ctx.store.save_event("method.v022.selected",{"plan_id":selected["plan"]["id"],"problem_id":selected["plan"].get("problem_id"),"operations":[x["operation"] for x in selected["plan"]["steps"]],"experience_id":(selected.get("reused_experience") or {}).get("id")})
        return selected

    def _resolve_binding(step, group_key, state):
        source=step["inputs"].get(group_key)
        if source not in state:
            raise ValueError(f"Required method input {source!r} is unavailable at execution")
        if "::" in group_key:
            return source
        return source

    def _memory_rows(ctx, problem, depth=2, preferred=()):
        original=problem.get("original_proposition",{})
        terms=" ".join(str(original.get(k,"")) for k in ("subject","predicate","object_value","conditions","domain"))
        request={"question":terms or str(problem.get("defect","cognitive problem")),"objective":str(problem.get("defect","reconstruct problem")),
                 "domain":str(original.get("domain","unknown")),"start_record_ids":[x for x in (original.get("id"),problem.get("original_proposition_id")) if x],
                 "precision":"deep","retrieval_limit":60,"graph_depth":depth,"persist":False,"preferred_representations":list(preferred)}
        return registry.invoke("memory.cross_retrieve",ctx,request)

    def _memory_view(retrieved, strategy, scale_results=None):
        rows=retrieved.get("records",[]) if isinstance(retrieved,dict) else []
        return {"strategy":strategy,"activation_id":retrieved.get("activation_id") if isinstance(retrieved,dict) else None,
                "record_ids":list(dict.fromkeys(str(r.get("id")) for r in rows if r.get("id"))),
                # Preserve record, relation, provenance and context evidence; downstream methods consume these fields.
                "records":rows,"relations":retrieved.get("relations",[]) if isinstance(retrieved,dict) else [],
                "sources":retrieved.get("sources",[]) if isinstance(retrieved,dict) else [],"retrieval_status":retrieved.get("status") if isinstance(retrieved,dict) else "unknown",
                "representations":sorted({str(r.get("memory")) for r in rows}),"scale_results":scale_results or [],
                "activation_effect":{"structured_rows":len(rows),"relation_rows":len(retrieved.get("relations",[])) if isinstance(retrieved,dict) else 0}}

    def _problem_decomposition(problem):
        original=problem.get("original_proposition",{})
        defect=str(problem.get("defect", "unspecified"))
        refs=any(w in defect.casefold() for w in ("reference","pronoun","anaphor","antecedent")) or bool(re.search(r"\b(it|they|them|which|that|this|these|those|il|elle|qui|dont|ce dernier|le reste)\b",str(original.get("subject",""))+" "+str(original.get("object_value","")),re.I))
        kind=problem.get("problem_type","unknown")
        missing=list(problem.get("missing_dependencies",[]))
        if refs and not missing: missing=[{"kind":"referent_identity","field":"subject" if str(original.get("subject","")).casefold() in {"it","they","il","elle"} else "object_value","status":"missing_or_ambiguous"}]
        if kind in {"grammatical","reformulation"} and not missing: missing=[{"kind":"grammatical_argument_or_realization","status":"not_represented"}]
        if kind=="semantic_composition" and not missing: missing=[{"kind":"proposition_dependency","status":"not_represented"}]
        subproblems=[{"id":stable_identifier("worldgraph.v023.subproblem",problem.get("id"),i,x),"parent_problem_id":problem.get("id"),"type":x.get("kind","dependency"),"target":x.get("field"),"status":"DETECTED"} for i,x in enumerate(missing)]
        return {"problem_id":problem.get("id"),"problem_type":kind,"objective":defect,"subproblems":subproblems,"missing_dependencies":missing,
                "available_information":{"original_proposition_id":original.get("id"),"source_id":original.get("source_id"),"source_locator":original.get("source_locator"),"conditions":original.get("conditions",[]),"language":original.get("language")},
                "intermediate_objectives":[x["type"] for x in subproblems],"candidate_method_families":_problem_targets(problem,"lexical"),"decomposition_basis":"typed problem record, source proposition fields, explicit defect and existing missing dependencies"}

    def _execute_step(ctx, plan, step, state):
        name=step["operation"]
        spec=specs[name]
        args={}
        for group in spec["inputs"]:
            key=group[0] if len(group)==1 else name+"::"+"|".join(group)
            chosen=step["inputs"].get(key)
            if not chosen or chosen not in state:
                raise ValueError(f"Operation {name} lacks bound input for {group}")
            value=state[chosen]
            if name in {"math.simplify","math.differentiate","math.integrate","math.substitute","math.solve","math.verify_derivative","math.verify_integral"}:
                if chosen in {"expression","simplified_expression"}: args["expression"]=value
                elif chosen=="derivative": args["derivative"]=value
                else: args[chosen]=value
            else:
                args[chosen]=value
        if name=="problem.classify":
            p=problem_record(ctx,str(args["problem_id"]))
            original=p.get("original_proposition",{})
            output={"problem_context":{"problem_id":p["id"],"problem_type":p.get("problem_type"),"state":p.get("state"),"defect":p.get("defect"),"original_proposition":original,"source_id":original.get("source_id"),"source_locator":original.get("source_locator"),"conditions":original.get("conditions",[]),"epistemic_status":p.get("epistemic_status"),"provenance_ids":p.get("provenance_ids",[])}}
            result={"status":"classified","output":output,"verification":"problem record exists in canonical graph"}
        elif name=="problem.decompose":
            decomposition=_problem_decomposition(args["problem_context"])
            result={"status":"decomposed","output":{"problem_decomposition":decomposition},"decomposition_trace":{"subproblem_count":len(decomposition["subproblems"]),"missing_dependency_count":len(decomposition["missing_dependencies"])}}
        elif name in {"memory.retrieve_for_problem","memory.fractal_context","memory.context_expand","memory.symbolic_context","memory.multidimensional_context"}:
            p=args["problem_context"]
            if name=="memory.context_expand":
                scales=[]; aggregate={}; aggregate_relations={}; aggregate_sources={}; prior=set()
                for depth,label in ((1,"local"),(2,"paragraph_or_linked_context"),(4,"document_or_domain_context")):
                    retrieved=_memory_rows(ctx,p,depth)
                    rows=retrieved.get("records",[]); ids={str(x.get("id")) for x in rows if x.get("id")}
                    delta=ids-prior; prior |= ids
                    scales.append({"scale":label,"graph_depth":depth,"record_ids":sorted(delta),"record_count":len(delta),"retrieval_status":retrieved.get("status")})
                    for row in rows: aggregate.setdefault(row.get("id"),row)
                    for row in retrieved.get("relations",[]): aggregate_relations.setdefault(row.get("id"),row)
                    for row in retrieved.get("sources",[]): aggregate_sources.setdefault(row.get("id"),row)
                retrieved={"records":list(aggregate.values()),"relations":list(aggregate_relations.values()),"status":"expanded","activation_id":None,"sources":list(aggregate_sources.values())}
                memory=_memory_view(retrieved,"progressive_context",scales)
            else:
                preferred=("symbolic","ars","ard") if name=="memory.symbolic_context" else ()
                if name=="memory.multidimensional_context": preferred=("pointcloud","multidimensional","geometric")
                if name=="memory.fractal_context":
                    fractal=registry.invoke("memory.fractal_traverse",ctx,{"question":str(p.get("defect","context expansion")),"objective":str(p.get("defect","context expansion")),"domain":str(p.get("original_proposition",{}).get("domain","unknown")),"start_record_ids":[p.get("original_proposition",{}).get("id")] if p.get("original_proposition",{}).get("id") else [],"precision":"deep","retrieval_limit":60,"graph_depth":4,"persist":False})
                    # Preserve the structured traversal result; it can include scale links absent from lexical retrieval.
                    retrieved=fractal if isinstance(fractal,dict) and "records" in fractal else _memory_rows(ctx,p,4)
                else: retrieved=_memory_rows(ctx,p,3,preferred)
                memory=_memory_view(retrieved,name.removeprefix("memory."))
            output={"memory_context":memory}
            result={"status":"memory_activated" if memory["records"] else "no_matching_memory","output":output,"retrieval_trace":{"operation":name,"record_count":len(memory["records"]),"record_ids":memory["record_ids"],"representations":memory["representations"],"scales":memory["scale_results"],"retrieval_status":memory["retrieval_status"]}}
        elif name=="memory.group_occurrences":
            memory=args["memory_context"]; groups={}
            for row in memory.get("records",[]):
                record=row.get("record",row); identity=record.get("canonical_id") or record.get("concept_id") or record.get("entity_id") or record.get("id")
                key=str(identity); group=groups.setdefault(key,{"identity_id":key,"occurrences":[],"representations":set(),"provenance_ids":set(),"contexts":[]})
                group["occurrences"].append(record.get("id")); group["representations"].add(str(row.get("memory","unknown")))
                group["provenance_ids"].update(x for x in (record.get("provenance_ids",[])+([record.get("source_id")] if record.get("source_id") else [])) if isinstance(x,str))
                group["contexts"].append(record.get("context",{}))
            normalized=[{**g,"occurrences":list(dict.fromkeys(g["occurrences"])),"representations":sorted(g["representations"]),"provenance_ids":sorted(g["provenance_ids"]),"contexts":g["contexts"]} for g in groups.values()]
            result={"status":"occurrences_grouped","output":{"identity_groups":normalized},"grouping_trace":{"occurrences":sum(len(x["occurrences"]) for x in normalized),"identities":len(normalized),"identity_merge_policy":"stable explicit identity only; no lexical-only fusion"}}
        elif name=="experience.retrieve":
            p=args["problem_context"]; decomp=args["problem_decomposition"]
            rows=experiences(ctx); scored=[]
            for row in rows:
                data=row.get("payload",{}); score=0; reasons=[]
                if data.get("problem_type")==p.get("problem_type"): score+=3; reasons.append("same_problem_type")
                if data.get("family")=="cognitive": score+=1; reasons.append("cognitive_family")
                ops=set(data.get("operations",[])); target=set(_problem_targets(p,"lexical"))
                overlap=ops & target
                if overlap: score+=len(overlap)*.4; reasons.append("operation_overlap:"+",".join(sorted(overlap)))
                if data.get("outcome") in {"failure","partial"}: reasons.append("prior_failure_context")
                if score: scored.append({"experience_id":row.get("id"),"score":round(score,3),"reasons":reasons,"experience":row})
            scored.sort(key=lambda x:(-x["score"],x["experience_id"]))
            result={"status":"experiences_retrieved","output":{"experience_context":{"experiences":scored[:30],"problem_type":p.get("problem_type"),"missing_dependencies":decomp.get("missing_dependencies",[])}},"retrieval_trace":{"candidate_count":len(scored),"returned_count":min(30,len(scored))}}
        elif name=="experience.compare":
            exp=args["experience_context"].get("experiences",[]); success=[x for x in exp if x.get("experience",{}).get("payload",{}).get("outcome") in {"success","verified_in_scope"}]
            failures=[x for x in exp if x.get("experience",{}).get("payload",{}).get("outcome") in {"partial","failure"}]
            operations=[set(x.get("experience",{}).get("payload",{}).get("operations",[])) for x in success]
            common=sorted(set.intersection(*operations)) if operations else []
            comparison={"compatible_successes":len(success),"related_failures":len(failures),"shared_operations":common,"successful_experience_ids":[x["experience_id"] for x in success],"failure_experience_ids":[x["experience_id"] for x in failures],"reusable_path_candidate":bool(len(success)>1 and common),"status":"GENERALIZED_CANDIDATE" if len(success)>1 and common else "EXPERIENCE_CONTEXT_ONLY","scientific_truth_inferred":False}
            result={"status":"experience_comparison_complete","output":{"experience_comparison":comparison},"comparison_trace":comparison}
        elif name=="problem.reconstruct":
            p=args["problem_context"]; memory=args["memory_context"]
            reconstruction=registry.invoke("cognitive.reconstruct",ctx,{"problem_id":p["problem_id"],"active_memory_ids":memory.get("record_ids",[]),"active_memory_records":memory.get("records",[])})
            result={"status":reconstruction.get("status"),"output":{"reconstruction":reconstruction},"reconstruction_trace":{"problem_id":p["problem_id"],"memory_ids_consumed":memory.get("record_ids",[]),"structured_memory_records_consumed":reconstruction.get("memory_effects",{}).get("structured_records_consumed",0),"candidate_count":len(reconstruction.get("candidates",[])),"candidate_reconstruction":bool(reconstruction.get("reconstructed_proposition"))}}
        elif name=="semantics.reconstruct_from_memory":
            p=args["problem_context"]; memory=args["memory_context"]; groups=args["identity_groups"]; experience=args["experience_comparison"]
            reconstruction=registry.invoke("cognitive.reconstruct",ctx,{"problem_id":p["problem_id"],"active_memory_ids":memory.get("record_ids",[]),"active_memory_records":memory.get("records",[]),"active_identity_groups":groups})
            reconstruction["identity_group_count"]=len(groups); reconstruction["experience_context"]={"compatible_successes":experience.get("compatible_successes",0),"related_failures":experience.get("related_failures",0),"shared_operations":experience.get("shared_operations",[])}
            result={"status":reconstruction.get("status"),"output":{"reconstruction":reconstruction},"reconstruction_trace":{"problem_id":p["problem_id"],"memory_ids_consumed":memory.get("record_ids",[]),"memory_records_consumed":reconstruction.get("memory_effects",{}).get("structured_records_consumed",0),"identity_groups":len(groups),"experience_comparison":reconstruction["experience_context"],"candidate_count":len(reconstruction.get("candidates",[]))}}
        elif name=="language.reconstruct_arguments":
            p=args["problem_context"]; original=p.get("original_proposition",{}); memory=args["memory_context"]
            source_records=[r.get("record",r) for r in memory.get("records",[])]
            role_data=original.get("arguments") or original.get("predicate_arguments") or original.get("context",{}).get("arguments")
            candidate=None; basis="no_explicit_argument_structure"
            if isinstance(role_data,(dict,list)) and role_data:
                candidate=dict(original); candidate["context"]=dict(original.get("context",{}))|{"argument_roles_preserved":True,"reconstruction_basis":"persisted_explicit_argument_structure"}; candidate["epistemic_status"]="reconstructed_candidate"; candidate["source_original_preserved"]=True
                candidate["id"]=stable_identifier("worldgraph.v023.argument_reconstruction",original.get("id"),role_data); basis="persisted_argument_roles"
                ctx.store.put_node(candidate,"semantic_proposition")
            reconstruction={"status":"CANDIDATE_RECONSTRUCTION" if candidate else "UNRESOLVED","problem_id":p["problem_id"],"reconstructed_proposition":candidate,"arguments":role_data,"available_memory_records":len(source_records),"basis":basis,"agent_inferred":False,"source_preserved":True}
            result={"status":reconstruction["status"],"output":{"reconstruction":reconstruction},"reconstruction_trace":{"basis":basis,"candidate_created":bool(candidate),"memory_records_examined":len(source_records)}}
        elif name=="semantics.compose_propositions":
            p=args["problem_context"]; original=p.get("original_proposition",{}); memory=args["memory_context"]; comparison=args["experience_comparison"]
            ids=[original.get("id")]
            for row in memory.get("records",[]):
                record=row.get("record",row)
                if row.get("graph_kind")=="semantic_proposition" or record.get("record_type")=="semantic_proposition": ids.append(record.get("id"))
            ids=list(dict.fromkeys(x for x in ids if x and ctx.store.node_kind(x)=="semantic_proposition"))
            composition=registry.invoke("knowledge.compose",ctx,{"proposition_ids":ids}) if len(ids)>1 else {"status":"insufficient_linked_propositions","composition_id":"","proposition_ids":ids}
            record=ctx.store.get_node(composition.get("composition_id")) if composition.get("composition_id") else None
            reconstruction={"status":"CANDIDATE_COMPOSITION" if record else "UNRESOLVED","problem_id":p["problem_id"],"composition":record,"proposition_ids":ids,"experience_context":{"compatible_successes":comparison.get("compatible_successes",0)},"scientific_truth_verified":False}
            result={"status":reconstruction["status"],"output":{"reconstruction":reconstruction},"composition_trace":{"proposition_ids":ids,"composition_status":composition.get("status"),"composition_id":(record or {}).get("id")}}
        elif name=="language.reformulate_proposition":
            p=args["problem_context"]; original=p.get("original_proposition",{}); comparison=args["experience_comparison"]
            realized=registry.invoke("knowledge.transform",ctx,{"record_id":original.get("id"),"operation":"realize"}) if original.get("id") and ctx.store.node_kind(original.get("id"))=="semantic_proposition" else {"status":"missing_proposition"}
            candidate=realized.get("result") if realized.get("status")=="transformed" else None
            reconstruction={"status":"CANDIDATE_REFORMULATION" if candidate else "UNRESOLVED","problem_id":p["problem_id"],"reconstructed_proposition":None,"natural_language_view":candidate,"experience_context":{"compatible_successes":comparison.get("compatible_successes",0)},"source_identity_preserved":bool(candidate and candidate.get("proposition_id")==original.get("id")),"added_claims":False}
            result={"status":reconstruction["status"],"output":{"reconstruction":reconstruction},"reformulation_trace":{"transformation_id":(realized.get("transformation") or {}).get("id"),"proposition_id":original.get("id"),"candidate_created":bool(candidate)}}
        elif name=="problem.verify":
            p=args["problem_context"]; reconstruction=args["reconstruction"]
            original=p.get("original_proposition",{}); candidate=reconstruction.get("reconstructed_proposition")
            checks={"original_persisted":bool(ctx.store.get_node(original.get("id",""))),"candidate_not_overwriting_source":not candidate or candidate.get("id")!=original.get("id"),"source_identity_preserved":not candidate or candidate.get("source_id")==original.get("source_id"),"antecedent_same_source":True,"candidate_provenance_present":not candidate or bool(candidate.get("source_id"))}
            if candidate:
                ant_id=candidate.get("context",{}).get("antecedent_proposition_id"); ant=ctx.store.get_node(ant_id) if ant_id else None
                checks["antecedent_same_source"]=True if not ant_id else bool(ant and ant.get("source_id")==candidate.get("source_id"))
            composition=reconstruction.get("composition")
            if composition:
                checks["composition_persisted"]=bool(ctx.store.get_node(composition.get("id","")))
                checks["composition_uses_source_proposition"]=original.get("id") in reconstruction.get("proposition_ids",[])
            view=reconstruction.get("natural_language_view")
            if view:
                checks["realized_from_original_identity"]=view.get("proposition_id")==original.get("id")
                checks["no_claim_added_by_realizer"]=not reconstruction.get("added_claims",False)
            abstained=not candidate and not composition and reconstruction.get("status") in {"AMBIGUOUS","UNRESOLVED"}
            passed=all(checks.values()) and (bool(candidate) or abstained)
            passed=passed or (all(checks.values()) and bool(composition)) or (all(checks.values()) and bool(view))
            verification={"status":"VERIFIED_IN_SCOPE" if passed else "FAIL","checks":checks,"safe_abstention":abstained,"scientific_truth_verified":False,"epistemic_scope":"structural provenance and abstention behavior only"}
            result={"status":"verified_in_scope" if passed else "verification_failed","output":{"verification":verification},"verification":verification}
        elif name in {"math.simplify","math.differentiate","math.integrate","math.substitute","math.solve","units.convert","geometry.distance","statistics.describe"}:
            operation=name
            if name=="math.differentiate": args.setdefault("variable",state.get("variable","x"))
            args["operation"]=operation
            native=registry.invoke("method.execute",ctx,args)
            native_result=native.get("result",{})
            if name=="math.simplify":
                output={"simplified_expression":str(native_result.get("result",""))}
            elif name=="math.differentiate":
                output={"derivative":str(native_result.get("result",""))}
            elif name=="math.integrate":
                output={"integral":str(native_result.get("result",""))}
            elif name=="math.substitute":
                output={"substituted_expression":str(native_result.get("result",""))}
            elif name=="math.solve":
                output={"solutions":native_result.get("solutions",[])}
            elif name=="units.convert": output={"converted_quantity":native_result}
            elif name=="geometry.distance": output={"distance":native_result.get("distance")}
            else: output={"statistics":native_result}
            result={"status":native.get("status"),"output":output,"native_execution_id":native.get("execution",{}).get("id"),"native_result":native_result}
        elif name=="math.verify_derivative":
            import sympy as sp
            from .method_engine import _expr
            expression=_expr(str(args["expression"])); variable=sp.Symbol(str(args.get("variable","x"))); derivative=_expr(str(args["derivative"]))
            expected=sp.diff(expression,variable); verified=sp.simplify(expected-derivative)==0
            output={"verification":{"verified":bool(verified),"expected_derivative":str(expected),"candidate_derivative":str(derivative),"verification_method":"symbolic_difference_equals_zero","assumptions":[]}}
            result={"status":"verified_in_scope" if verified else "verification_failed","output":output,"verification":output["verification"]}
        elif name=="math.verify_integral":
            import sympy as sp
            from .method_engine import _expr
            expression=_expr(str(args["expression"])); variable=sp.Symbol(str(args.get("variable","x"))); integral=_expr(str(args["integral"]))
            verified=sp.simplify(sp.diff(integral,variable)-expression)==0
            output={"verification":{"verified":bool(verified),"expected_integrand":str(expression),"candidate_integral":str(integral),"verification_method":"differentiate_candidate_and_compare","assumptions":[]}}
            result={"status":"verified_in_scope" if verified else "verification_failed","output":output,"verification":output["verification"]}
        else:
            raise ValueError(f"No governed executor is registered for {name}")
        outputs=dict(result.get("output",{}))
        if result.get("verification") and "verification" not in outputs:
            outputs["verification"]=result["verification"]
        for out_field in step["outputs"]:
            if out_field not in outputs:
                raise ValueError(f"Operation {name} failed to produce declared output {out_field}")
        execution={"id":identifier(),"label":f"V0.23 method step: {name}","record_type":"cognitive_method_step_execution","operation":name,"plan_id":plan["id"],"inputs":args,"outputs":outputs,"status":result.get("status","unknown"),"verification":result.get("verification",{}),"native_execution_id":result.get("native_execution_id"),"created_at":utc_now(),"epistemic_status":"observed_process","context":{"external_instructions_executed":False}}
        ctx.store.put_node(execution,"cognitive_method_step_execution")
        return {"step_execution":execution,"state_updates":outputs,"details":{k:v for k,v in result.items() if k not in {"output"}}}

    def compose(ctx,payload):
        selected=_construct(ctx,payload)
        if not selected.get("plan"):
            return selected
        plan=selected["plan"]
        ctx.store.put_node(plan,"dynamic_method_composition")
        ctx.store.save_event("method.v022.composition_built",{"plan_id":plan["id"],"steps":[x["operation"] for x in plan["steps"]],"problem_id":plan.get("problem_id")})
        return selected

    def execute_plan(ctx,payload):
        plan_id=str(payload.get("plan_id",""))
        plan=ctx.store.get_node(plan_id) if plan_id else payload.get("plan")
        if not isinstance(plan,dict) or plan.get("record_type")!="dynamic_method_composition":
            raise ValueError("provide a persisted dynamic_method_composition plan_id or plan")
        state=dict(plan.get("initial_inputs",{})); steps=[]; failed=False
        for step in plan.get("steps",[]):
            try:
                outcome=_execute_step(ctx,plan,step,state)
                state.update(outcome["state_updates"])
                steps.append({"operation":step["operation"],"status":outcome["step_execution"]["status"],"execution_id":outcome["step_execution"]["id"],"native_execution_id":outcome["step_execution"].get("native_execution_id"),"input_bindings":step["inputs"],"outputs":outcome["state_updates"],"details":outcome["details"]})
                if outcome["step_execution"]["status"] in {"FAIL","verification_failed","error"}:
                    failed=True; break
            except Exception as exc:
                failed=True; steps.append({"operation":step["operation"],"status":"failed_precondition_or_execution","error_type":type(exc).__name__,"message":str(exc)[:300]}); break
        status="executed" if len(steps)==len(plan.get("steps",[])) and not failed else "partial_or_failed"
        target_outcome="success" if status=="executed" else "failure"
        if state.get("verification",{}).get("verified") is False:
            target_outcome="failure"
        if plan.get("problem_id"):
            verification=state.get("verification",{})
            if verification.get("status")=="VERIFIED_IN_SCOPE" and not verification.get("safe_abstention"):
                target_outcome="verified_in_scope"
            elif verification.get("safe_abstention"):
                target_outcome="partial"
        execution_id=identifier()
        trajectory={"id":stable_identifier("worldgraph.v023.method_trajectory",execution_id),"label":f"Method trajectory: {plan.get('objective','')[:100]}","record_type":"method_trajectory","plan_id":plan["id"],"problem_id":plan.get("problem_id"),"steps":steps,"state":"completed" if status=="executed" else "interrupted","final_state":{k:v for k,v in state.items() if k not in {"problem_context","memory_context"}},"outcome":target_outcome,"created_at":utc_now(),"epistemic_status":"observed_process","context":{"resumable":status!="executed","source_instructions_executed":False,"memory_strategy":plan.get("memory_strategy")}}
        ctx.store.put_node(trajectory,"method_trajectory")
        experience={"id":stable_identifier("worldgraph.v023.method_experience",execution_id,plan["id"],target_outcome),"label":f"Cognitive method experience: {plan.get('problem_type')}","record_type":"cognitive_method_experience","payload":{"family":plan.get("family"),"problem_type":plan.get("problem_type"),"target_operations":plan.get("target_operations",[]),"operations":[x["operation"] for x in plan.get("steps",[])],"memory_strategy":plan.get("memory_strategy"),"outcome":target_outcome,"verified":any(isinstance(x.get("details",{}).get("verification"),dict) and x["details"]["verification"].get("verified") for x in steps),"task_result":state.get("verification",state.get("derivative",state.get("converted_quantity",state.get("statistics")))) ,"step_count":len(steps),"execution_id":execution_id,"trajectory_id":trajectory["id"],"problem_id":plan.get("problem_id"),"reusable_as_evidence":False},"created_at":utc_now(),"epistemic_status":"observed_process","provenance_ids":plan.get("provenance_ids",[]),"context":{"objective_signature":plan.get("objective"),"external_code_execution":False}}
        experience["payload"].update({"conditions":state.get("problem_context",{}).get("conditions",[]),"preconditions":[x.get("preconditions") for x in plan.get("steps",[])],"consumed_memory_ids":state.get("memory_context",{}).get("record_ids",[]),"memory_representations":state.get("memory_context",{}).get("representations",[]),"failure_modes":[x.get("message") for x in steps if x.get("status")=="failed_precondition_or_execution"],"verification_scope":"structural provenance and abstention only" if target_outcome=="verified_in_scope" else "native mathematical verifier" if experience["payload"].get("verified") else "unverified process","step_statuses":[x.get("status") for x in steps],"strategy_basis":plan.get("experience",{}),"cost":{"step_count":len(steps),"elapsed_ms":None}})
        ctx.store.put_node(experience,"cognitive_method_experience")
        if plan.get("problem_id"):
            ctx.store.put_edge(RelationRecord(id=stable_identifier("worldgraph.v022.trajectory_for_problem",trajectory["id"],plan["problem_id"]),subject_id=trajectory["id"],object_id=plan["problem_id"],participants=[trajectory["id"],plan["problem_id"]],predicate="METHOD_TRAJECTORY_FOR_PROBLEM",epistemic_status="observed",uncertainty=.15,context={"outcome":target_outcome}))
        composition={"id":execution_id,"label":plan.get("label","Executed method composition"),"record_type":"method_composition_execution","plan_id":plan["id"],"trajectory_id":trajectory["id"],"experience_id":experience["id"],"status":status,"outcome":target_outcome,"steps":steps,"final_state":{k:v for k,v in state.items() if k not in {"problem_context","memory_context"}},"created_at":utc_now(),"epistemic_status":"computed","context":{"all_steps_contract_checked":True,"arbitrary_code_executed":False}}
        ctx.store.put_node(composition,"method_composition_execution")
        plan["execution_status"]=status; plan["last_execution_id"]=execution_id; ctx.store.put_node(plan,"dynamic_method_composition")
        ctx.store.save_event("method.v023.executed",{"execution_id":execution_id,"plan_id":plan["id"],"trajectory_id":trajectory["id"],"experience_id":experience["id"],"status":status,"outcome":target_outcome,"steps":[x["operation"] for x in steps]})
        return {"status":status,"outcome":target_outcome,"plan":plan,"execution":composition,"trajectory":trajectory,"experience":experience,"steps":steps,"final_state":composition["final_state"]}

    def solve(ctx,payload):
        chosen=compose(ctx,payload)
        if not chosen.get("plan"):
            return chosen
        first=execute_plan(ctx,{"plan_id":chosen["plan"]["id"]})
        results=[first]; reorientation=None
        if payload.get("allow_reorientation",True) and chosen["plan"].get("problem_id") and first.get("outcome") in {"partial","failure"}:
            # Select an alternative from the problem family and prior attempts. A
            # strategy is only useful if it changes the operation path or inputs.
            problem=problem_record(ctx,chosen["plan"]["problem_id"]); ptype=problem.get("problem_type")
            tried={x.get("payload",{}).get("memory_strategy") for x in experiences(ctx) if x.get("payload",{}).get("problem_id")==problem["id"]}
            if ptype=="reference": alternatives=["progressive_context","symbolic","multidimensional","fractal"]
            elif ptype in {"grammatical","reformulation"}: alternatives=["progressive_context","symbolic","lexical"]
            else: alternatives=["progressive_context","multidimensional","symbolic"]
            alternative=next((x for x in alternatives if x not in tried and x!=chosen["plan"].get("memory_strategy")),None)
            alternate=compose(ctx,{"problem_id":chosen["plan"]["problem_id"],"memory_strategy":alternative}) if alternative else {}
            if alternate.get("plan"):
                second=execute_plan(ctx,{"plan_id":alternate["plan"]["id"]}); results.append(second)
                first_recon=next((x.get("outputs",{}).get("reconstruction") for x in first.get("steps",[]) if "reconstruction" in x.get("outputs",{})),{}) or {}
                second_recon=next((x.get("outputs",{}).get("reconstruction") for x in second.get("steps",[]) if "reconstruction" in x.get("outputs",{})),{}) or {}
                before=(first_recon.get("status"),tuple(sorted(c.get("entity_id","") for c in first_recon.get("candidates",[]))))
                after=(second_recon.get("status"),tuple(sorted(c.get("entity_id","") for c in second_recon.get("candidates",[]))))
                first_ops=[x["operation"] for x in chosen["plan"].get("steps",[])]; second_ops=[x["operation"] for x in alternate["plan"].get("steps",[])]
                changed=before!=after or first_ops!=second_ops or first.get("final_state",{}).get("memory_context",{}).get("record_ids")!=second.get("final_state",{}).get("memory_context",{}).get("record_ids")
                reorientation={"status":"reoriented_and_executed","from_strategy":chosen["plan"].get("memory_strategy"),"to_strategy":alternative,"first_outcome":first.get("outcome"),"second_outcome":second.get("outcome"),"state_changed":changed,"anti_ouroboros_stagnation":not changed,"first_operations":first_ops,"second_operations":second_ops,"alternative_plan_id":alternate["plan"]["id"],"trajectory_id":second.get("trajectory",{}).get("id"),"selection_basis":"problem family and previously attempted strategy set"}
                ctx.store.save_event("method.v022.reoriented",reorientation)
        return {"status":"solved_or_abstained","selection":chosen,"executions":results,"reorientation":reorientation,"outcome":results[-1].get("outcome")}

    def retrieve_experiences(ctx,payload):
        rows=experiences(ctx,payload.get("family")); limit=max(1,min(int(payload.get("limit",100)),500))
        problem_type=payload.get("problem_type")
        if problem_type: rows=[r for r in rows if r.get("payload",{}).get("problem_type")==problem_type]
        return {"status":"ok","count":len(rows[:limit]),"experiences":rows[:limit]}

    def compare_experiences(ctx,payload):
        ids=list(dict.fromkeys(str(x) for x in payload.get("experience_ids",[]) if x))
        rows=[ctx.store.get_node(x) for x in ids]
        if len(rows)<2 or any(not x or ctx.store.node_kind(x["id"])!="cognitive_method_experience" for x in rows):
            raise ValueError("experience comparison requires at least two persisted cognitive_method_experience records")
        payloads=[x.get("payload",{}) for x in rows]
        op_sets=[set(x.get("operations",[])) for x in payloads]
        shared=sorted(set.intersection(*op_sets)) if op_sets else []
        families={x.get("family") for x in payloads}; types={x.get("problem_type") for x in payloads}
        success=[x for x in payloads if x.get("outcome") in {"success","verified_in_scope"}]
        common_preconditions=sorted(set.intersection(*(set(map(str,x.get("preconditions",[]))) for x in success))) if success else []
        result={"status":"compared","experience_ids":ids,"shared_operations":shared,"families":sorted(str(x) for x in families),"problem_types":sorted(str(x) for x in types),"successful_count":len(success),"common_preconditions":common_preconditions,"comparable":len(families)==1 and len(types)==1 and len(success)>=2,"generalization_is_candidate_only":True}
        return {"status":"compared","comparison":result}

    def generalize_experiences(ctx,payload):
        compared=compare_experiences(ctx,payload)["comparison"]
        if not compared["comparable"] or not compared["shared_operations"]:
            return {"status":"insufficient_compatible_experience","comparison":compared,"generalization":None}
        rows=[ctx.store.get_node(x) for x in compared["experience_ids"]]
        successes=[x for x in rows if x.get("payload",{}).get("outcome") in {"success","verified_in_scope"}]
        # A structural candidate stores the common path and applicability evidence,
        # not executable code and not a universal rule.
        common_inputs=sorted(set.intersection(*(set(x.get("payload",{}).get("input_types",[])) for x in successes))) if successes else []
        candidate={"id":stable_identifier("worldgraph.v023.experience_generalization",*compared["experience_ids"]),"label":"Candidate generalization from compatible method experiences","record_type":"method_procedure_generalization","status":"GENERALIZED_CANDIDATE","epistemic_status":"candidate","family":compared["families"][0],"problem_type":compared["problem_types"][0],"shared_operations":compared["shared_operations"],"common_preconditions":compared["common_preconditions"],"common_input_types":common_inputs,"source_experience_ids":[x["id"] for x in successes],"counterexample_ids":[x["id"] for x in rows if x not in successes],"conditions_preserved":True,"automatic_code_generation":False,"reusable":False,"provenance_ids":sorted({p for x in successes for p in x.get("provenance_ids",[])})}
        ctx.store.put_node(candidate,"method_procedure_generalization")
        ctx.store.save_event("method.experience.generalized_candidate",{"generalization_id":candidate["id"],"source_experience_ids":candidate["source_experience_ids"],"shared_operations":candidate["shared_operations"]})
        return {"status":"generalized_candidate","comparison":compared,"generalization":candidate}

    def capability_registry(ctx,payload):
        return {"status":"available","operations":dict(engine.cognitive_method_registry),"native_operations":registry.invoke("method.registry",ctx,{})["operations"]}

    registry.register(CapabilityDescriptor(name="method.select_problem",version="0.23",description="Select a method or contract-compatible operation path from a problem, objective and available inputs"),select)
    registry.register(CapabilityDescriptor(name="method.compose_dynamic",version="0.23",description="Construct and persist a method composition by resolving declared input/output dependencies"),compose)
    registry.register(CapabilityDescriptor(name="method.execute_dynamic",version="0.23",description="Execute a persisted dynamic method plan through governed UWG capability adapters"),execute_plan)
    registry.register(CapabilityDescriptor(name="method.solve_problem",version="0.23",description="Select, compose, execute, verify, learn from and when needed reorient a method for a problem"),solve)
    registry.register(CapabilityDescriptor(name="method.experience.retrieve",version="0.23",description="Retrieve persisted method-composition experiences for reuse"),retrieve_experiences)
    registry.register(CapabilityDescriptor(name="method.experience.compare",version="0.23",description="Compare multiple persisted experiences for shared paths and conditions"),compare_experiences)
    registry.register(CapabilityDescriptor(name="method.experience.generalize",version="0.23",description="Persist a governed candidate procedure from multiple compatible successes"),generalize_experiences)
    registry.register(CapabilityDescriptor(name="method.registry.v022",version="0.23",description="Backward-compatible alias for the cognitive operation registry"),capability_registry)
    registry.register(CapabilityDescriptor(name="method.registry.v023",version="0.23",description="List V0.23 cognitive operation contracts alongside the existing native method registry"),capability_registry)

