from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeEngine,RuntimeContext

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"v0.40"
DB=OUT/"uwg_v040_candidate.sqlite3"

def metrics():
    db=sqlite3.connect(DB)
    try:
        return {"nodes":db.execute("SELECT COUNT(*) FROM nodes").fetchone()[0],"relations":db.execute("SELECT COUNT(*) FROM edges").fetchone()[0],"events":db.execute("SELECT COUNT(*) FROM events").fetchone()[0],"revisions":db.execute("SELECT COUNT(*) FROM revisions").fetchone()[0],"jobs":db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]}
    finally: db.close()

def main():
    before=metrics(); engine=RuntimeEngine(DB); ctx=RuntimeContext(engine.store,"uwg-v040-persisted-exercise")
    try:
        samples={}
        for kind in ("phenomenon","world_event","concept","explanatory_model","method","PathMemoryRecord","source","entity"):
            row=engine.store.db.execute("SELECT id FROM nodes WHERE kind=? ORDER BY id LIMIT 1",(kind,)).fetchone(); samples[kind]=row[0] if row else None
        root=samples["phenomenon"] or samples["world_event"] or samples["concept"]
        concept=samples["concept"] or root; method=samples["method"]; path=samples["PathMemoryRecord"] or samples["path"] if "path" in samples else samples["PathMemoryRecord"]
        ops=[
          ("world.convergence.bundle.build",{"record_id":root,"depth":1,"edge_budget":100,"persist":False}),
          ("phenomenon.g1g2g3.reconstruct",{"phenomenon_id":samples["phenomenon"] or root,"depth":1,"edge_budget":100}),
          ("concept.explanation.reconstruct.graph",{"concept_id":concept,"depth":1,"edge_budget":100}),
          ("method.applicability.resolve.graph",{"method_id":method,"edge_budget":100}),
          ("path.accessible.bundle.resolve",{"path_id":path,"depth":1,"edge_budget":100}),
          ("knowledge.gap.triage.local",{"query":"water","required_forms":["world","conceptual","methodological","paths"],"limit":50}),
          ("knowledge.gap.workflow.start",{"query":"water","required_forms":["world","conceptual","methodological","paths"],"limit":50}),
          ("knowledge.relation.gap.candidates.discover",{"record_id":root,"depth":2,"edge_budget":100}),
          ("knowledge.synthesis.from.structure.native",{"record_id":root,"depth":1,"edge_budget":100,"persist":False}),
          ("representation.forms.project.native",{"record_id":root,"depth":1,"edge_budget":100}),
          ("science.world.chain.resolve",{"record_id":samples["phenomenon"] or root,"depth":1,"edge_budget":100}),
          ("representation.crossform.compare.graph",{"left_id":concept,"right_id":samples["world_event"] or root,"depth":1,"edge_budget":100}),
        ]
        receipts=[]; by_name={}
        for key,payload in ops:
            if any(value is None for value in payload.values() if key not in {"knowledge.gap.triage.local","knowledge.gap.workflow.start"} and not isinstance(value,list)):
                receipts.append({"operation":key,"status":"BLOCKED","reason":"no persisted anchor of required kind"}); continue
            try:
                result=engine.registry.invoke(f"{key}_v040",ctx,payload); by_name[key]=result
                receipts.append({"operation":key,"execution_status":"EXECUTED","business_status":result.get("business_status",result.get("status","STRUCTURED_RESULT")),"result_keys":sorted(result),"missing_parts":result.get("missing_parts",result.get("missing_forms",[])),"truncated":bool(result.get("truncated")),"persisted":result.get("persisted",False)})
            except Exception as exc: receipts.append({"operation":key,"status":"BLOCKED","error":f"{type(exc).__name__}: {exc}"})
        job=by_name.get("knowledge.gap.workflow.start")
        if job and method:
            try:
                resumed=engine.registry.invoke("knowledge.gap.workflow.resume_v040",ctx,{"job_id":job["job_id"],"new_record_ids":[method],"page_size":50})
                receipts.append({"operation":"knowledge.gap.workflow.resume","execution_status":"EXECUTED","business_status":resumed.get("status"),"result_keys":sorted(resumed),"missing_parts":resumed.get("missing_forms",[]),"newly_seen_records":len(resumed.get("newly_seen_records",[])),"network_requested":False})
            except Exception as exc: receipts.append({"operation":"knowledge.gap.workflow.resume","status":"BLOCKED","error":f"{type(exc).__name__}: {exc}"})
    finally: engine.close()
    after=metrics()
    doc={"version":"V0.40","candidate":"artifacts/v0.40/uwg_v040_candidate.sqlite3","source_records_used":samples,"persisted_exercise_receipts":receipts,"invocations_executed":sum(x.get("execution_status")=="EXECUTED" for x in receipts),"business_complete":sum(x.get("business_status")=="BUSINESS_RESULT_COMPLETE" for x in receipts),"partial_or_missing":sum(x.get("business_status") in {"PARTIAL_RESULT","PREREQUISITES_MISSING"} for x in receipts),"blocked":sum(x.get("status")=="BLOCKED" for x in receipts),"candidate_metrics_before":before,"candidate_metrics_after":after,"new_nodes":after["nodes"]-before["nodes"],"new_relations":after["relations"]-before["relations"],"new_history_events":after["events"]-before["events"],"network_requests":0,"source_v038_written":False,"scientific_validation_claimed":False}
    (OUT/"UWG_V0.40_PERSISTED_EXECUTION_RECEIPTS.json").write_text(json.dumps(doc,ensure_ascii=False,indent=2,sort_keys=True),encoding="utf-8")
    print(json.dumps({k:v for k,v in doc.items() if k not in {"persisted_exercise_receipts","source_records_used"}},indent=2))

if __name__=="__main__": main()
