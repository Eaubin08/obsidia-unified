"""Memory boundary sharing the canonical SQLite graph; native adapter is separate."""
from __future__ import annotations
from typing import Protocol
from .contracts import MemoryRequest, MemoryResult, KnowledgeRecord, RelationRecord, RevisionRecord

class MemoryAdapter(Protocol):
    def recall(self, request: MemoryRequest) -> MemoryResult: ...

class UnconfiguredMemoryAdapter:
    """Honest unavailable adapter until a portable native contract is approved."""
    def recall(self, request: MemoryRequest) -> MemoryResult:
        return MemoryResult(status="unavailable",adapter="unconfigured",provenance={"reason":"No native memory bridge is configured; no source repository is imported or modified."})

class GraphMemoryAdapter:
    """Working/episodic/semantic/procedural recall stored in the shared graph."""
    def __init__(self, store): self.store=store
    def remember(self, request: MemoryRequest) -> MemoryResult:
        if request.mode not in {"remember","consolidate"} or not request.content.strip():
            return MemoryResult(status="invalid_request",adapter="graph_memory_v1",provenance={"error":"remember/consolidate mode requires non-empty content"})
        inputs=[]
        if request.mode=="consolidate":
            if not request.record_ids: return MemoryResult(status="invalid_request",adapter="graph_memory_v1",provenance={"error":"consolidation requires source record_ids"})
            for record_id in request.record_ids:
                if self.store.node_kind(record_id)!="memory": return MemoryResult(status="invalid_request",adapter="graph_memory_v1",provenance={"error":f"consolidation source is not an existing memory record: {record_id}"})
                inputs.append(self.store.get_node(record_id))
        record=KnowledgeRecord(label=request.query.strip() or request.content[:80],content=request.content,domain=request.domain,epistemic_status="consolidation_candidate" if request.mode=="consolidate" else "memory_candidate",uncertainty=0.5,provenance_ids=list(dict.fromkeys([*request.provenance_ids,*request.record_ids])),context={**request.context,"memory_layer":request.layer,"memory_backend":"shared_graph","visibility":"active","consolidates":request.record_ids if request.mode=="consolidate" else []})
        self.store.put_node(record,"memory")
        if inputs:
            self.store.put_edge(RelationRecord(subject_id=record.id,object_id=request.record_ids[0],participants=[record.id,*request.record_ids],participant_roles={record.id:"consolidated_candidate",**{rid:"source_memory" for rid in request.record_ids}},predicate="consolidates_candidate",semantic={"domain":request.domain,"context":"candidate memory consolidation"},epistemic_status="candidate",uncertainty=0.8,provenance_ids=list(request.record_ids)))
        self.store.save_event("memory.recorded",{"record_id":record.id,"layer":request.layer,"domain":request.domain,"provenance_ids":request.provenance_ids})
        return MemoryResult(items=[record.model_dump()],adapter="graph_memory_v1",status="consolidation_candidate" if inputs else "stored",provenance={"record_id":record.id,"source_record_ids":request.record_ids,"storage":"canonical_graph_nodes","independent_store":False,"source_records_preserved":True})
    def recall(self, request: MemoryRequest) -> MemoryResult:
        if request.mode!="recall": return MemoryResult(status="invalid_request",adapter="graph_memory_v1",provenance={"error":"recall mode required"})
        hits=self.store.search_memory(request.query,request.layer,request.limit)
        items=[{**hit["record"],"match_score":hit["score"]} for hit in hits if hit["record"].get("context",{}).get("visibility","active")=="active"]
        return MemoryResult(items=items,adapter="graph_memory_v1",status="memory_material" if items else "empty",provenance={"query":request.query,"layer":request.layer,"storage":"canonical_graph_nodes","independent_store":False})
    def forget(self,request:MemoryRequest) -> MemoryResult:
        if request.mode!="forget" or not request.record_ids: return MemoryResult(status="invalid_request",adapter="graph_memory_v1",provenance={"error":"forget mode requires record_ids"})
        revised=[]
        for record_id in request.record_ids:
            old=self.store.get_node(record_id)
            if old is None or self.store.node_kind(record_id)!="memory": continue
            updated=dict(old); updated_context=dict(old.get("context",{})); updated_context.update({"visibility":"forgotten","forget_reason":request.context.get("reason","user_request")}); updated["context"]=updated_context
            self.store.save_revision(RevisionRecord(record_id=record_id,previous=old,revised=updated,reason="soft_forget",actor="user"))
            self.store.put_node(updated,"memory"); revised.append(record_id)
        self.store.save_event("memory.soft_forgotten",{"record_ids":revised,"history_preserved":True})
        return MemoryResult(items=[{"record_id":rid,"visibility":"forgotten"} for rid in revised],adapter="graph_memory_v1",status="forgotten" if revised else "empty",provenance={"historical_records_preserved":True,"hard_delete":False})
