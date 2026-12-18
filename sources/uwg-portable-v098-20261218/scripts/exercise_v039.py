from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from worldgraph.runtime import RuntimeEngine, RuntimeContext
from worldgraph.universal_closure_v039 import SPECS

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"artifacts"/"v0.39"
SOURCE=ROOT/"artifacts"/"v0.38"/"uwg_v038_candidate.sqlite3"


class ReadOnlyCandidateStore:
    """Minimal GraphStore read API backed by a mode=ro SQLite connection."""
    def __init__(self,path):
        self.db=sqlite3.connect(f"file:{path.resolve().as_posix()}?mode=ro",uri=True,timeout=60)
        self.db.row_factory=sqlite3.Row
    def close(self): self.db.close()
    def get_node(self,rid):
        if not rid: return None
        row=self.db.execute("SELECT payload FROM nodes WHERE id=?",(str(rid),)).fetchone()
        return json.loads(row[0]) if row else None
    def node_kind(self,rid):
        if not rid: return None
        row=self.db.execute("SELECT kind FROM nodes WHERE id=?",(str(rid),)).fetchone()
        return row[0] if row else None
    def edge_page(self,*,cursor=None,limit=100,source_id=None,target_id=None,direction=None,predicate=None,semantic_domain=None,participant_id=None):
        clauses=[]; values=[]
        if source_id is not None: clauses.append("source=?"); values.append(str(source_id))
        if target_id is not None: clauses.append("target=?"); values.append(str(target_id))
        if direction is not None:
            if not participant_id: raise ValueError("participant_id is required with direction")
            if direction=="out": clauses.append("source=?"); values.append(str(participant_id))
            elif direction=="in": clauses.append("target=?"); values.append(str(participant_id))
            elif direction=="both": clauses.append("(source=? OR target=?)"); values.extend([str(participant_id)]*2)
            else: raise ValueError("direction must be out, in or both")
        if predicate is not None: clauses.append("predicate=?"); values.append(str(predicate))
        if semantic_domain is not None: clauses.append("semantic_domain=?"); values.append(str(semantic_domain))
        if cursor is not None: clauses.append("id>? "); values.append(str(cursor))
        lim=max(1,min(int(limit),5000)); rows=self.db.execute("SELECT id,payload FROM edges"+(" WHERE "+" AND ".join(clauses) if clauses else "")+" ORDER BY id LIMIT ?",(*values,lim+1)).fetchall()
        more=len(rows)>lim; rows=rows[:lim]
        return {"items":[json.loads(r["payload"]) for r in rows],"next_cursor":rows[-1]["id"] if more and rows else None,"has_more":more,"page_size":lim,"filter_applied":bool(clauses)}
    def search(self,*args,**kwargs):
        raise RuntimeError("global text search is disabled on this read-only exercise adapter; use IDs and indexed graph pages")


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    engine=RuntimeEngine(":memory:")
    store=ReadOnlyCandidateStore(SOURCE)
    ctx=RuntimeContext(store,"v039-persisted-read-only")
    receipts=[]
    try:
        sample={kind:store.db.execute("SELECT id FROM nodes WHERE kind=? ORDER BY id LIMIT 1",(kind,)).fetchone() for kind in ("concept","phenomenon","world_event","explanatory_model","source","method","PathMemoryRecord")}
        exercises=[
          ("knowledge.world.concept.bridge",{"record_id":sample["world_event"][0]} if sample["world_event"] else None),
          ("phenomenon.fourform.reconstruct",{"phenomenon_id":sample["phenomenon"][0],"edge_limit":1200} if sample["phenomenon"] else None),
          ("knowledge.relation.gaps.identify.forms",{"record_id":sample["world_event"][0]} if sample["world_event"] else None),
          ("knowledge.canonical.subgraph.rebuild.paged",{"record_ids":[sample["concept"][0]],"depth":1,"max_nodes":200,"page_size":100,"edge_page_budget":500} if sample["concept"] else None),
          ("timeline.entity.state.reconstruct",{"entity_id":sample["world_event"][0],"edge_limit":1000} if sample["world_event"] else None),
          ("model.structure.inspect.persisted",{"model_id":sample["explanatory_model"][0]} if sample["explanatory_model"] else None),
          ("path.knowledge.accessible.resolve",{"path_id":sample["PathMemoryRecord"][0],"edge_limit":1000} if sample["PathMemoryRecord"] else None),
          ("method.preconditions.resolve.graph",{"method_id":sample["method"][0],"edge_limit":1000} if sample["method"] else None),
          ("knowledge.provenance.trace.transitive",{"record_ids":[sample["source"][0]],"depth":2,"budget":300} if sample["source"] else None),
        ]
        for key,payload in exercises:
            if payload is None:
                receipts.append({"capability":f"{key}_v039","status":"BLOCKED","reason":"no persisted record of required kind"}); continue
            try:
                result=engine.registry.invoke(f"{key}_v039",ctx,payload)
                receipts.append({"capability":f"{key}_v039","record_id":next(iter(payload.values())) if len(payload)==1 else None,"execution_status":result.get("execution_status","EXECUTED"),"business_status":result.get("business_status",result.get("status","STRUCTURED_RESULT")),"result_keys":sorted(result),"missing_parts":result.get("missing_parts",[]),"truncated":bool(result.get("truncated"))})
            except Exception as exc:
                receipts.append({"capability":f"{key}_v039","status":"BLOCKED","error":f"{type(exc).__name__}: {exc}"})
    finally:
        store.close(); engine.close()
    result={"version":"V0.39","registered_new_operations":len(SPECS),"persisted_source":"artifacts/v0.38/uwg_v038_candidate.sqlite3","persisted_source_mode":"read-only SQLite adapter; no clone due available disk capacity","persisted_candidate_exercises":receipts,"persisted_exercise_count":sum(x.get("execution_status")=="EXECUTED" for x in receipts),"persisted_business_complete_count":sum(x.get("business_status")=="BUSINESS_RESULT_COMPLETE" for x in receipts),"persisted_partial_count":sum(x.get("business_status")=="PARTIAL_RESULT" for x in receipts),"persisted_blocked_count":sum(x.get("status")=="BLOCKED" for x in receipts),"database_mutations":0,"external_network_requests":0}
    (OUT/"UWG_V0.39_EXECUTION_RECEIPTS.json").write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in result.items() if k!="persisted_candidate_exercises"},ensure_ascii=True,indent=2))

if __name__=="__main__": main()
