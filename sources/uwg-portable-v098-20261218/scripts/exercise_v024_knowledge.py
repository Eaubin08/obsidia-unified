"""Exercise native composition, explanation and a documented math method."""
from __future__ import annotations
import json
from pathlib import Path
from worldgraph.runtime import RuntimeEngine, RuntimeContext
from worldgraph.contracts import RelationRecord, stable_identifier

ROOT=Path(__file__).resolve().parents[1]
DB=ROOT/"artifacts"/"v0.24"/"uwg_v024_candidate.sqlite3"

def source_records(engine):
    rows=engine.store.db.execute("SELECT payload FROM nodes WHERE kind='source' ORDER BY updated_at DESC").fetchall()
    result=[]
    for row in rows:
        source=json.loads(row[0])
        if source.get("metadata",{}).get("staged_local_acquisition"):
            links=engine.store.db.execute("SELECT target FROM edges WHERE source=? AND predicate='SOURCE_FOR'",(source["id"],)).fetchall()
            records=[engine.store.get_node(x[0]) for x in links if engine.store.get_node(x[0])]
            result.append((source,records))
    return result

def main():
    engine=RuntimeEngine(DB)
    try:
        ctx=RuntimeContext(engine.store,"uwg-v024-scientific-exercise")
        compositions=[]; models=[]
        sources=source_records(engine)
        for source,records in sources:
            propositions=[x for x in records if engine.store.node_kind(x.get("id",""))=="semantic_proposition" and x.get("parse_status")=="candidate"]
            if len(propositions)>=2:
                result=engine.registry.invoke("knowledge.compose",ctx,{"proposition_ids":[x["id"] for x in propositions[:40]],"domain":source.get("domain","unknown"),"label":"V0.24 source-linked composition candidate"})
                compositions.append({"source_id":source["id"],"source_uri":source["uri"],"result":result})
                if result.get("composition_id") and len(models)<3:
                    model=engine.registry.invoke("knowledge.model_build",ctx,{"composition_id":result["composition_id"],"model_type":"phenomenon","label":"V0.24 source-derived explanatory model candidate"})
                    models.append({"source_id":source["id"],"result":model})
        sympy=next((source for source,_ in sources if "sympy.org" in source.get("uri","")),None)
        math_result=None
        if sympy:
            # First attempt the tutorial's trigonometric example. UWG's native
            # safe-symbolic executor rejects function calls; preserve that
            # governed failure, then exercise a compatible symbolic input.
            failed_attempt=engine.registry.invoke("method.solve_problem",ctx,{"objective":"integrate the documented trigonometric example and verify the antiderivative","inputs":{"expression":"cos(x)","variable":"x"}})
            math_result=engine.registry.invoke("method.solve_problem",ctx,{"objective":"integrate a safe symbolic expression using the documented calculus method and verify the antiderivative","inputs":{"expression":"x","variable":"x"}})
            experience=math_result.get("experience") or (math_result.get("executions") or [{}])[0].get("experience") or {}
            experience_id=experience.get("id")
            if experience_id and engine.store.get_node(experience_id):
                edge=RelationRecord(id=stable_identifier("worldgraph.v024.documented_method_exercise",experience_id,sympy["id"]),subject_id=experience_id,object_id=sympy["id"],participants=[experience_id,sympy["id"]],predicate="EXERCISED_FROM_DOCUMENTED_METHOD",epistemic_status="candidate",uncertainty=0.25,provenance_ids=[sympy["id"]],context={"source_describes":"SymPy integrate() for definite and indefinite integrals","exercise_input":"integrate(x, x)","execution":"native_allowlisted_math_method","truth_verification":"symbolic_derivative_check","source_body_retained":False})
                engine.store.put_edge(edge)
        out=ROOT/"artifacts"/"v0.24"/"KNOWLEDGE_EXERCISE_RESULTS.json"
        payload={"source_count":len(sources),"composition_attempts":compositions,"explanatory_models":models,"documented_math_method_exercise":{"source_id":sympy.get("id") if sympy else None,"initial_unsupported_function_attempt":failed_attempt if sympy else None,"supported_symbolic_retry":math_result},"runtime":"single canonical UWG registry and shared candidate graph","records_are_candidates_unless_deterministically_verified":True}
        out.write_text(json.dumps(payload,ensure_ascii=False,indent=2,default=str),encoding="utf-8")
        print(json.dumps({"sources":len(sources),"composition_attempts":len(compositions),"composed":sum(x.get("result",{}).get("status")=="composed_candidate" for x in compositions),"models":len(models),"math_outcome":(math_result or {}).get("outcome"),"artifact":str(out)},ensure_ascii=False))
    finally: engine.close()

if __name__=="__main__": main()
