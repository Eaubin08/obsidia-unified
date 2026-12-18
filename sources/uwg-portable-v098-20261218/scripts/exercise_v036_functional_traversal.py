from __future__ import annotations

import hashlib
import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeEngine, RuntimeContext
from worldgraph.universal_traversal_v036 import SPECS

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"v0.36"
DB=OUT/"uwg_v036_candidate.sqlite3"


def sha(value): return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,default=str).encode()).hexdigest()


def first_record(engine,kinds):
    for kind in kinds:
        row=engine.store.db.execute("SELECT id,payload FROM nodes WHERE kind=? ORDER BY updated_at DESC LIMIT 1",(kind,)).fetchone()
        if row: return json.loads(row[1]) or {}
    return {}


def payload_for(name,concept,method,entity,territory,assertion,receipt_id=None,edge_endpoints=None):
    rid=concept.get("id") or "fixture-concept"
    mid=method.get("id") or "fixture-method"
    eid=entity.get("id") or rid
    tid=territory.get("id") or rid
    aid=assertion.get("id") or rid
    base={"records":[{"id":"r1","a":1,"b":2,"domain":"fixture","measurement":3,"value":3,"unit":"m","time":1,"coordinates":[0,0],"reference_system":"local"}],"record":{"id":rid,"a":1,"label":concept.get("label","fixture concept"),"domain":concept.get("domain","fixture"),"properties":{"a":1}},"schema":{"version":"1","properties":{"a":{"type":"integer"}},"required":["a"],"relations":["RELATED_TO"]},"left":{"version":"1","properties":{"a":{"type":"integer"}},"relations":["RELATED_TO"],"definition":"concept one","domain":"fixture","time_interval":{"start":0,"end":2,"scale":"year"},"conditions":[]},"right":{"version":"2","properties":{"a":{"type":"number"},"b":{"type":"string"}},"relations":["RELATED_TO","PART_OF"],"definition":"concept two","domain":"fixture","time_interval":{"start":1,"end":3,"scale":"year"},"conditions":[]},"left_records":[{"id":"r1","value":1}],"right_records":[{"id":"r1","value":2},{"id":"r2"}],"cached_records":[{"id":"r1","value":1}],"current_records":[{"id":"r1","value":2}],"mapping":{"a":"value"},"required_target_fields":["value"],"extension":{"version":"2","properties":{"b":{"type":"string"}}},"new_version":"2","constraints":[{"path":"a","operator":"min","value":0}],"available_ids":[rid],"requirements":[rid],"domain":"fixture","relations":[],"text":"# Intro\n\nWater can change state. DOI 10.1234/abc.","sections":[{"id":"s1","text":"See Smith 2020"},{"id":"s2","text":"Smith 2020 reports data"}],"concept_id":rid,"knowledge_id":rid,"record_id":rid,"other_id":rid,"phenomenon_id":concept.get("id") or rid,"entity_id":entity.get("id") or rid,"territory_id":territory.get("id") or rid,"method_id":mid,"observation_id":entity.get("id") or rid,"prediction_id":entity.get("id") or rid,"node_id":rid,"start_id":rid,"goal_id":rid,"target_id":rid,"depth":2,"max_depth":3,"max_paths":3,"limit":20,"page_size":100,"max_expansions":500,"direction":"both","record_ids":[rid,mid,eid,tid],"required_ids":[rid,"not-present"],"references":[{"id":rid}],"available":{"a":1,"instrument":"available"},"available_instruments":[],"method":{"id":mid,"objective":"measure property","steps":[{"id":"s1","operation":"measure","outputs":["value"]}],"prerequisites":[],"conditions":[],"input_types":{"value":"int"},"output_types":{"result":"float"}},"methods":[{"id":mid,"objective":"measure property","inputs":["value"],"provides":["result"],"prerequisites":[],"conditions":[]}],"problem":{"objective":"measure property","inputs":["value"]},"steps":[{"id":"s1","operation":"measure","outputs":["value"]}],"input":{"id":"r1","a":1,"b":2},"group_by":["domain"],"metric":"value","statistic":"mean","fields":["a","value"],"requested_fields":["a","missing"],"representations":[{"a":1,"b":2},{"a":1,"b":3}],"coarse":{"a":1,"b":2},"fine":{"a":1,"b":3},"left_members":["a","b"],"right_members":["b","c"],"left_level":"coarse","right_level":"fine","dimensions":["a"],"units":{"a":"m"},"points":[{"id":"p1","coordinates":{"a":1},"reference_system":"grid"},{"id":"p2","coordinates":{"a":2},"reference_system":"grid"}],"target":{"coordinates":{"a":1},"reference_system":"grid"},"observations":[{"id":"o1","observed_at":"t1","time":1,"value":1,"unit":"m","coordinates":[0,0],"reference_system":"local","measurements":{"a":1}},{"id":"o2","observed_at":"t2","time":2,"value":2,"unit":"m","coordinates":[1,1],"reference_system":"local","measurements":{"a":2}}],"events":[{"id":"e1","territory_id":tid,"time_scale":"year","time_interval":{"start":0,"end":2,"scale":"year"}}],"left_events":[{"id":"e1","time_interval":{"start":0,"end":2,"scale":"year"}}],"right_events":[{"id":"e2","time_interval":{"start":1,"end":3,"scale":"year"}}],"point":{"coordinates":[1,2],"reference_system":"local","unit":"m"},"left_interval":{"start":0,"end":2,"scale":"year"},"right_interval":{"start":1,"end":3,"scale":"year"},"measurements":[{"id":"m1","value":1,"unit":"m"},{"id":"m2","value":2,"unit":"m"}],"target_unit":"m","model":{"variables":["x"],"parameters":["k"],"equation":"y=k*x","conditions":[]},"values":{"x":2},"base_values":{"x":2},"variable":"x","expression":"x*x","step":0.001,"left_interval_values":[1,2],"right_interval_values":[3,4],"operator":"mul","equation":{"output_dimension":"L","term_dimensions":["L"]},"variables":{"x":{"dimension":"L"}},"standard_uncertainties":[0.1],"derivatives":[1],"nominal_value":2,"search_result":{"found":False,"complete":False},"paths":[{"relations":[]}],"summary":{"source_ids":[rid]},"fields":["label","definition"],"source_unit":"m","target_unit":"cm","factor":100,"record_ids":[rid],"available_inputs":["start/goal identifiers","graph IDs"],"family":"", "time_field":"time","coordinate_field":"coordinates","reference_system":"local","source_reference":"local","target_reference":"local-grid","matrix":[[1,0],[0,1]],"offset":[0,0],"source_reference_system":"local","regions":{"min":[0,0],"max":[2,2],"reference_system":"local","unit":"m"},"property":"value","tree_id":"tree-1","frontier":[{"node":rid}],"remaining_depth":2,"budget":10,"composition_rules":[["PART_OF","RELATED_TO"]],"persist":False}
    base.update({"left_id":rid,"right_id":eid,"entity_ids":[rid,eid],"source_ids":[aid],"start_id":(edge_endpoints or (rid,rid))[0],"goal_id":(edge_endpoints or (rid,rid))[1],"method_id":mid,"concept_id":rid,"knowledge_id":rid,"record_id":rid,"node_id":rid,"phenomenon_id":concept.get("id") or rid,"entity_id":eid,"territory_id":tid,"observation_id":entity.get("id") or rid,"prediction_id":entity.get("id") or rid,"record_ids":[rid,mid,eid,tid]})
    if name=="source.schema.compare_v036": base["left_schema"]=base["left"]; base["right_schema"]=base["right"]
    if name=="transform.representations.compare_v036": base["left"]=base["records"][0]; base["right"]={"a":1,"reference_system":"local"}
    if name=="transform.reference.change_v036": base["records"]=[{"id":"point","coordinates":[1,2]}]
    if name=="observation.match.sequence_v036": base["left"]=base["observations"]; base["right"]=list(base["observations"])
    if name=="cloud.neighbors.search_v036": base["metric"]="euclidean"
    if name=="space.coordinates.validate_v036": base["dimensions"]=2
    if name=="space.regions.relate_v036": base["left"]={"min":[0,0],"max":[2,2],"reference_system":"local","unit":"m"}; base["right"]={"min":[1,1],"max":[3,3],"reference_system":"local","unit":"m"}
    if name=="cloud.neighbors.search_v036": base["target"]={"coordinates":{"a":1},"reference_system":"grid"}
    if name=="science.residuals.persisted_v036": base["observation_id"]=eid; base["prediction_id"]=eid
    if name=="science.uncertainty.interval_v036": base["left"]=[1,2]; base["right"]=[3,4]
    if name=="timeline.intervals.compare_v036": base["left"]={"start":0,"end":2,"scale":"year","uncertainty":{"plus_minus":1}}; base["right"]={"start":1,"end":3,"scale":"year"}
    if name=="api.composition.resume_v036": base["receipt_id"]=receipt_id or "missing-receipt"
    if name=="api.composition.execute_v036":
        base["values"]={"records":[{"id":"r1","a":1,"b":2}]}
        base["steps"]=[{"capability":"transform.fields.project_v036","bindings":{"records":"records"},"parameters":{"fields":["a"]},"save_as":"projection"}]
    return base


def main():
    if not DB.exists(): raise SystemExit(f"V0.36 candidate missing: {DB}")
    engine=RuntimeEngine(str(DB)); ctx=RuntimeContext(engine.store,"v036-functional-pass")
    concepts=first_record(engine,["concept"]); methods=first_record(engine,["method"]); entity=first_record(engine,["entity"]); territory=first_record(engine,["geographic_region"]); assertion=first_record(engine,["assertion"])
    first_edge=engine.store.db.execute("SELECT source,target FROM edges ORDER BY id LIMIT 1").fetchone()
    endpoints=(first_edge[0],first_edge[1]) if first_edge else (concepts.get("id") or "fixture",concepts.get("id") or "fixture")
    outcomes=[]; receipt_id=None; compositions=[]
    try:
        for family,key,description in SPECS:
            name=f"{key}_v036"; payload=payload_for(name,concepts,methods,entity,territory,assertion,receipt_id,endpoints)
            if name=="path.indexed.inverse_v036": payload["start_id"],payload["goal_id"]=endpoints[1],endpoints[0]
            try:
                result=engine.registry.invoke(name,ctx,payload)
                if key=="api.composition.execute": receipt_id=result.get("receipt_id")
                outcomes.append({"capability":name,"family":family,"status":"EXECUTED","output_sha256":sha(result),"output_keys":sorted(result) if isinstance(result,dict) else [],"output_item_count":sum(len(v) for v in result.values() if isinstance(v,list)) if isinstance(result,dict) else 0,"basis":"persisted candidate plus bounded synthetic probe"})
            except Exception as exc:
                outcomes.append({"capability":name,"family":family,"status":"TESTED_FAIL","error_type":type(exc).__name__,"error":str(exc)[:500]})
        plans=[
            {"id":"persisted-knowledge-subgraph-to-schema","values":{"seed_ids":[concepts.get("id") or "fixture-concept"]},"steps":[
                {"capability":"knowledge.subgraph.build_v036","bindings":{"record_ids":"seed_ids"},"parameters":{"depth":1},"save_as":"subgraph"},
                {"capability":"transform.fields.project_v036","bindings":{"records":"subgraph.nodes"},"parameters":{"fields":["id","label","domain"]},"save_as":"projection"},
                {"capability":"source.schema.infer_v036","bindings":{"records":"projection.records"},"save_as":"inferred_schema"}]},
            {"id":"document-segmentation-to-section-relations","values":{"source_text":"# Hydrology\nWater cycles through reservoirs.\n## Evaporation\nEnergy changes liquid water to vapour."},"steps":[
                {"capability":"document.segment.hierarchy_v036","bindings":{"text":"source_text"},"parameters":{"max_chars":2000},"save_as":"segmentation"},
                {"capability":"document.sections.link_v036","bindings":{"sections":"segmentation.segments"},"save_as":"section_links"}]},
            {"id":"candidate-projection-to-schema-inference","values":{"records":[{"id":"candidate-row","label":"persisted concept","domain":"hydrology"}]},"steps":[
                {"capability":"transform.fields.project_v036","bindings":{"records":"records"},"parameters":{"fields":["id","label","domain"]},"save_as":"projection"},
                {"capability":"source.schema.infer_v036","bindings":{"records":"projection.records"},"save_as":"schema"}]}
        ]
        for plan in plans:
            try:
                result=engine.registry.invoke("api.composition.execute_v036",ctx,{"values":plan["values"],"steps":plan["steps"]})
                compositions.append({"id":plan["id"],"status":result.get("status"),"trace":result.get("trace"),"receipt_id":result.get("receipt_id"),"result_hash":sha(result.get("values",{}))})
            except Exception as exc: compositions.append({"id":plan["id"],"status":"TESTED_FAIL","error_type":type(exc).__name__,"error":str(exc)[:500]})
        summary={"version":"V0.36","candidate_path":str(DB.relative_to(ROOT)),"registered_v036":len(SPECS),"executed":sum(x["status"]=="EXECUTED" for x in outcomes),"failed":sum(x["status"]!="EXECUTED" for x in outcomes),"persisted_record_ids":{"concept":concepts.get("id"),"method":methods.get("id"),"entity":entity.get("id"),"geographic_region":territory.get("id"),"assertion":assertion.get("id")},"outcomes":outcomes,"compositions":compositions,"freeze":"HOLD","release":"HOLD"}
        if receipt_id:
            persisted={"id":"uwg-v036-functional-pass","kind":"functional_pass_receipt","version":"V0.36","registered_capabilities":len(SPECS),"executed":summary["executed"],"failed":summary["failed"],"source_version":"V0.35","created_at":"2026-12-08"}
            engine.store.put_node(persisted,"functional_pass_receipt")
            summary["persisted_receipt_id"]=persisted["id"]
        OUT.joinpath("UWG_V0.36_EXECUTION_RECEIPTS.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding="utf-8")
    finally: engine.close()
    print(json.dumps({k:v for k,v in summary.items() if k!="outcomes"},ensure_ascii=False,indent=2))
    if summary["failed"] or any(c["status"]!="EXECUTED" for c in summary["compositions"]): raise SystemExit(1)


if __name__=="__main__": main()
