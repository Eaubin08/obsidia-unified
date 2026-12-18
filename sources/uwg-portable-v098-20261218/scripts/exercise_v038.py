from __future__ import annotations

import json
from pathlib import Path

from worldgraph.runtime import RuntimeEngine, RuntimeContext
from worldgraph.universal_deepening_v038 import SPECS


ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"v0.38"
DB=OUT/"uwg_v038_candidate.sqlite3"


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    receipts=[]
    # Dispatch inventory is kept separate from business execution evidence.
    engine=RuntimeEngine(":memory:")
    ctx=RuntimeContext(engine.store,"v038-dispatch-inventory")
    for family,key,description in SPECS:
        receipts.append({"capability":f"{key}_v038","family":family,"phase":"runtime_dispatch","dispatched":f"{key}_v038" in {d["name"] for d in engine.registry.descriptors()},"business_result_claimed":False})
    engine.close()

    # Exercise integrated composites against the cloned, persisted V0.37 graph.
    # Calls in this section are retrieval/reconstruction only; no fixture rows
    # are inserted into the candidate graph.
    real=[]
    engine=RuntimeEngine(DB)
    ctx=RuntimeContext(engine.store,"v038-persisted-candidate-exercise")
    for kind,store_kind,call_name,payload in [
        ("concept","concept","composite.concept.explain_v037",None),
        ("phenomenon","phenomenon","composite.phenomenon.reconstruct_v037",None),
        ("event","world_event","composite.event.context_v037",None),
        ("concept","concept","concept.definition.deepen.persisted_v038",None),
        ("phenomenon","phenomenon","phenomenon.reconstruct.knowledge_v038",None),
        ("concept","concept","knowledge.inverse.search_v036",None),
    ]:
        row=engine.store.db.execute("SELECT id FROM nodes WHERE kind=? ORDER BY id LIMIT 1",(store_kind,)).fetchone()
        if not row:
            real.append({"operation":call_name,"dataset_kind":kind,"status":"BLOCKED","reason":"no persisted record of this kind"})
            continue
        rid=row[0]
        if payload: arg=payload
        elif kind=="concept": arg={"concept_id":rid,"record_id":rid,"limit":100}
        elif kind=="event": arg={"event_id":rid,"event_ids":[rid],"record_ids":[rid],"edge_limit":1500}
        else: arg={"phenomenon_id":rid,"concept_id":rid,"record_id":rid,"depth":2,"budget":1000,"edge_limit":1500}
        try:
            result=engine.registry.invoke(call_name,ctx,arg)
            real.append({"operation":call_name,"dataset_kind":kind,"record_id":rid,"execution_status":result.get("execution_status","EXECUTED"),"business_status":result.get("business_status",result.get("status","PARTIAL_RESULT")),"result_keys":sorted(result) if isinstance(result,dict) else [],"missing_parts":result.get("missing_parts",[]),"scope_limited":bool(result.get("truncated") or result.get("search_truncated")),"causality_inferred":result.get("causality_inferred",False)})
        except Exception as exc:
            real.append({"operation":call_name,"dataset_kind":kind,"record_id":rid,"status":"BLOCKED","error":f"{type(exc).__name__}: {exc}"})
    engine.close()
    result={"version":"V0.38","dispatch_inventory_count":len(receipts),"dispatch_receipts":receipts,"persisted_candidate_exercises":real,"persisted_exercise_count":sum(x.get("execution_status")=="EXECUTED" for x in real),"persisted_business_complete_count":sum(x.get("business_status")=="BUSINESS_RESULT_COMPLETE" for x in real),"persisted_partial_count":sum(x.get("business_status")=="PARTIAL_RESULT" for x in real),"persisted_blocked_count":sum(x.get("status")=="BLOCKED" for x in real),"synthetic_behavioral_tests":"recorded separately in pytest-final.xml","candidate_database":str(DB.relative_to(ROOT))}
    (OUT/"UWG_V0.38_EXECUTION_RECEIPTS.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k not in {"dispatch_receipts","persisted_candidate_exercises"}},ensure_ascii=False,indent=2))


if __name__=="__main__": main()
