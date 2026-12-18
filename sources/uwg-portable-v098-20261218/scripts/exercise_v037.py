from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from worldgraph.runtime import RuntimeEngine,RuntimeContext
from worldgraph.advanced_expansion_v037 import SPECS

OUT=ROOT/"artifacts"/"v0.37"
DB=OUT/"uwg_v037_candidate.sqlite3"


def seed(ctx):
    for rid,label,kind in (("fx-a","Concept A","concept"),("fx-b","Concept B","concept"),("fx-system","System","system"),("fx-x","Component X","entity"),("fx-y","Component Y","entity"),("fx-event","Event","event"),("fx-method","Method","method"),("fx-law","Model","scientific_model")):
        ctx.store.put_node({"id":rid,"label":label,"domain":"fixture-domain","version":1,"definition":"fixture definition","properties":{"value":2},"objective":"fixture objective","inputs":[],"outputs":["numeric"],"prerequisites":[],"limitations":["synthetic exercise"]},kind)
    for eid,a,pred,b,domain in (("fx-r1","fx-a","HAS_DEFINITION","fixture definition","fixture-domain"),("fx-r2","fx-a","HAS_PROPERTY","mass","fixture-domain"),("fx-r3","fx-a","HAS_PART","fx-x","fixture-domain"),("fx-r4","fx-x","INTERACTS_WITH","fx-y","fixture-domain"),("fx-r5","fx-y","FEEDBACK_TO","fx-x","fixture-domain"),("fx-r6","fx-system","DEPENDS_ON","missing-fixture","fixture-domain"),("fx-r7","fx-event","OCCURRED_IN","period-fixture","history")):
        ctx.store.put_edge({"id":eid,"subject_id":a,"predicate":pred,"object_id":b,"semantic":{"domain":domain},"provenance_ids":["fixture-source"]})


def payload_for(name):
    p={"anchor_ids":["fx-a","fx-b"],"record_ids":["fx-a","fx-system"],"record_id":"fx-a","concept_id":"fx-a","system_id":"fx-system","start_id":"fx-a","goal_id":"fx-x","current_node":"fx-a","entity_id":"fx-a","event_id":"fx-event","event_ids":["fx-event"],"model_id":"fx-law","model_ids":["fx-law"],"method_id":"fx-method","depth":2,"budget":100,"edge_limit":500,"domain":"fixture-domain","left_id":"fx-a","right_id":"fx-b","left_state_id":"fx-a","right_state_id":"fx-b","available_ids":[],"available_values":{},"parameter_names":["k"],"fields":["label","definition"],"required":["mass"],"required_properties":["mass"],"left":{"domain":"fixture-domain","properties":{"x":1,"y":2},"conditions":["c1"]},"right":{"domain":"other-domain","properties":{"x":1,"z":3},"conditions":["c2"]},"record":{"id":"fixture-record","value":2,"extra":"kept"},"schema":{"version":"1","properties":{"value":{"type":"number"}},"relations":["LINKS"]},"mapping":{"value":"measurement.value"},"records":[{"id":"fx-a","x":1,"y":2,"value":1.0,"time":"t1","reference_frame":"local"},{"id":"fx-b","x":1,"z":3,"value":2.0,"time":"t2","reference_frame":"local"}],"values":[{"time":"t1","value":1.0},{"time":"t2","value":2.0}],"left_records":[{"id":"a","x":1}],"right_records":[{"id":"a","x":2}],"left_events":[{"id":"fx-event","start":1,"end":2}],"right_events":[{"id":"fx-event","start":2,"end":3}],"equations":["a*x + 1"],"variables":["a","x"],"declared_variables":["a","b","x"],"expression":"a*x + b","values":{"a":2,"b":1,"x":3},"variable":"x","lower":0,"upper":2,"fixed_values":{"a":2,"b":-2},"parameters":["a"],"predictions":[{"time":"t1","value":1,"unit":"m","condition":"c"}],"observations":[{"id":"obs1","time":"t1","value":2,"unit":"m","condition":"c"}],"left_state":{"x":1},"right_state":{"x":2},"before":{"x":1},"after":{"x":2},"summary":{"label":"fixture","conditions":["c"]},"source_ids":["fx-a"],"references":["fx-a"],"aggregate_ids":["fx-system"],"steps":[],"frontier":[{"node_id":"fx-a","remaining_depth":1}],"routes":[{"nodes":["fx-a","fx-x"],"relation_ids":["fx-r3"]}],"paths":[{"nodes":["fx-a","fx-x"],"relations":[{"id":"fx-r3","provenance_ids":["fixture-source"]}]}],"transitions":[{"id":"t1","time":1,"from_state":"s0","to_state":"s1"},{"id":"t2","time":2,"from_state":"s1","to_state":"s2"}],"conditions":["fixture-condition"],"assumptions":["transfer unverified"],"available_instruments":[],"left_signature":[["part","entity"]],"right_signature":[["part","entity"],["flow","quantity"]],"dimensions":["x"],"units":{"x":"m"},"claims":[{"id":"claim-fx","text":"candidate claim","offsets":[0,15]}],"text":"# Section\nA supported fixture statement.\n# Next\nAnother statement.","steps":[{"id":"s1","depends_on":[]},{"id":"s2","depends_on":["s1"]}],"time_field":"time","value_fields":["value"],"source_id":"fixture-source","provenance_ids":["fixture-source"],"time_scale":"fixture ordinal","left_interval":{"start":0,"end":2,"scale":"fixture"},"right_interval":{"start":1,"end":3,"scale":"fixture"},"target":{"coordinates":{"x":0},"reference_system":"local"},"metric":"euclidean","left_projection":{"dimensions":["x"],"units":{"x":"m"},"reference_system":"local"},"right_projection":{"dimensions":["x"],"units":{"x":"m"},"reference_system":"local"},"requirements":["fx-a","not-present"],"available_ids":["fx-a"],"receipt":{"status":"EXECUTED","outputs":["fx-a"],"steps":1}}
    if name=="representation.transform.chain":
        p["steps"]=[{"capability":"transform.fields.project_v036","payload":{"fields":["label"]}}]
        p["record"]={"id":"fx-a","label":"Concept A","dropped":"recorded loss"}
    elif name=="science.dimension.compatibility":
        p["dimensions"]={"x":"L","y":"L"}; p["equations"]=[{"id":"eq1","terms":[{"variable":"x"},{"variable":"y"}]}]
    elif name=="science.system.rank.assess":
        p["variables"]=["x"]; p["equations"]=["x+1"]
    elif name=="science.series.trend":
        p["values"]=[{"value":1.0},{"value":2.0},{"value":4.0}]
    elif name=="science.series.align":
        p["left"]=[{"time":"t1","value":1},{"time":"t2","value":2}]; p["right"]=[{"time":"t1","value":1.5}]
    elif name=="domain.relations.extend":
        p["relations"]=["HAS_PROPERTY","LINKS_TO"]
    elif name in {"method.operations.compose","composite.method.execute"}:
        steps=[{"capability":"science.equation.substitute_v037","payload":{"expression":"a*x+b","values":{"a":2,"x":3,"b":1}},"result_key":"calculation"},{"capability":"composite.receipt.persist_v037","payload":{},"bindings":{"receipt":"calculation"},"result_key":"saved_receipt"}]
        p["steps"]=steps
        p["bindings"]={}
    return p


def run_on_memory():
    engine=RuntimeEngine(":memory:"); ctx=RuntimeContext(engine.store,"v037-functional-campaign"); seed(ctx); outcomes=[]
    try:
        for family,key,description in SPECS:
            name=f"{key}_v037"
            try:
                result=engine.registry.invoke(name,ctx,payload_for(key))
                status="BLOCKED" if isinstance(result,dict) and str(result.get("status","")).startswith("BLOCKED") else "EXECUTED"
                outcomes.append({"capability":name,"family":family,"status":status,"result_type":type(result).__name__,"result_keys":sorted(result) if isinstance(result,dict) else [],"description":description})
            except Exception as exc:
                outcomes.append({"capability":name,"family":family,"status":"TESTED_FAIL","error_type":type(exc).__name__,"error":str(exc)[:500]})
    finally: engine.close()
    return outcomes


def run_on_persisted():
    engine=RuntimeEngine(DB); ctx=RuntimeContext(engine.store,"v037-persisted-campaign"); outcomes=[]
    try:
        rows=engine.store.list_nodes("concept",5); concepts=[x["id"] for x in rows if x.get("id")]
        kinds={}
        for kind in ("entity","assertion","semantic_knowledge_candidate","explanatory_model","observation","world_event","method"):
            batch=engine.store.list_nodes(kind,5); kinds[kind]=[x["id"] for x in batch if x.get("id")]
        if concepts:
            calls=[("concept.definition.from_graph",{"concept_id":concepts[0]}),("concept.structure.decompose",{"concept_id":concepts[0]}),("graph.relevance.subgraph",{"anchor_ids":concepts[:2],"depth":1,"budget":40}),("graph.dependencies.indirect",{"anchor_ids":concepts[:1],"depth":2,"budget":40}),("graph.representations.relate",{"record_ids":concepts[:2]}),("knowledge.dependencies.reconstruct",{"record_ids":concepts[:2],"depth":1,"budget":40})]
            calls.append(("method.operations.compose",{"steps":[{"capability":"concept.definition.from_graph_v037","payload":{"concept_id":concepts[0]},"result_key":"definition"},{"capability":"concept.structure.decompose_v037","payload":{"concept_id":concepts[0]},"result_key":"structure"}]}))
            calls.append(("composite.concept.explain",{"concept_id":concepts[0]}))
            calls.append(("composite.knowledge.export",{"record_ids":concepts[:2],"depth":1}))
        else: calls=[]
        if kinds.get("world_event"):
            calls.append(("composite.event.context",{"event_id":kinds["world_event"][0],"event_ids":kinds["world_event"]}))
        if kinds.get("explanatory_model"):
            calls.append(("composite.law.calculate",{"model_id":kinds["explanatory_model"][0],"available_values":{}}))
        if kinds.get("observation"):
            calls.append(("science.observation.classify_v036",{"record_id":kinds["observation"][0]}))
        if kinds.get("assertion"):
            calls.append(("knowledge.record.reconstruct",{"record_id":kinds["assertion"][0]}))
        for key,payload in calls:
            try:
                name=key if key.endswith("_v036") else key+"_v037"
                result=engine.registry.invoke(name,ctx,payload)
                outcomes.append({"capability":name,"status":"EXECUTED","result_keys":sorted(result) if isinstance(result,dict) else [],"result_count":sum(len(v) for v in result.values() if isinstance(v,list)) if isinstance(result,dict) else None,"composition_complete":result.get("complete") if isinstance(result,dict) and "complete" in result else None,"composition_steps":[{"capability":x.get("capability"),"status":x.get("status")} for x in result.get("steps",[])] if isinstance(result,dict) else [],"basis":"persisted V0.36 candidate records"})
            except Exception as exc: outcomes.append({"capability":name if "name" in locals() else key,"status":"TESTED_FAIL","error_type":type(exc).__name__,"error":str(exc)[:500]})
        return {"candidate_path":"artifacts/v0.37/uwg_v037_candidate.sqlite3","persisted_record_ids":{"concepts":concepts,"by_kind":kinds},"outcomes":outcomes}
    finally: engine.close()


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    memory=run_on_memory(); persisted=run_on_persisted()
    report={"version":"V0.37","memory_fixture_execution":{"total":len(memory),"executed":sum(x["status"]=="EXECUTED" for x in memory),"blocked":sum(x["status"]=="BLOCKED" for x in memory),"failed":sum(x["status"]=="TESTED_FAIL" for x in memory),"outcomes":memory},"persisted_candidate_execution":persisted,"freeze":"HOLD","release":"HOLD"}
    (OUT/"UWG_V0.37_EXECUTION_RECEIPTS.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"memory":{k:v for k,v in report["memory_fixture_execution"].items() if k!="outcomes"},"persisted":{k:v for k,v in persisted.items() if k!="outcomes"},"persisted_executed":sum(x["status"]=="EXECUTED" for x in persisted["outcomes"])},ensure_ascii=True,indent=2))
    if report["memory_fixture_execution"]["failed"] or any(x["status"]!="EXECUTED" for x in persisted["outcomes"]): raise SystemExit(1)


if __name__=="__main__": main()
