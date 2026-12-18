"""Typed, versioned records for native-memory representations.

These records are stored in the canonical graph; they do not create a second
memory backend. Historical inspiration and operational implementation are
tracked separately in the provenance report.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, ClassVar
from .contracts import Contract, ContractError, identifier, utc_now

@dataclass
class NativeMemoryRecord(Contract):
    id: str = field(default_factory=identifier)
    representation_type: str = "memory_representation"
    label: str = ""
    referenced_ids: list[str] = field(default_factory=list)
    context: dict[str, Any] = field(default_factory=dict)
    provenance_ids: list[str] = field(default_factory=list)
    epistemic_status: str = "candidate"
    valid_time: dict[str, Any] = field(default_factory=dict)
    revision_of: str = ""
    created_at: str = field(default_factory=utc_now)
    payload: dict[str, Any] = field(default_factory=dict)
    contract_name: ClassVar[str] = "NativeMemoryRecord"
    def __post_init__(self):
        super().__post_init__()
        if not self.id.strip() or not self.representation_type.strip(): raise ContractError("native memory id and representation_type are required")
        if not isinstance(self.payload, dict) or not isinstance(self.context, dict): raise ContractError("native memory payload and context must be objects")
        if self.epistemic_status in {"verified", "corroborated"} and not self.provenance_ids: raise ContractError("validated native memory requires provenance")

def _record_type(name: str):
    return type(name, (NativeMemoryRecord,), {"contract_name": name, "__module__": __name__})

DimensionDefinition = _record_type("DimensionDefinition")
MemoryRepresentation = _record_type("MemoryRepresentation")
FractalStructure = _record_type("FractalStructure")
FractalLevel = _record_type("FractalLevel")
PointCloudRecord = _record_type("PointCloudRecord")
PointCloudProjection = _record_type("PointCloudProjection")
SymbolRecord = _record_type("SymbolRecord")
SymbolInterpretation = _record_type("SymbolInterpretation")
ARSRepresentation = _record_type("ARSRepresentation")
ARDState = _record_type("ARDState")
ContinuumContext = _record_type("ContinuumContext")
ContinuumTransition = _record_type("ContinuumTransition")
CognitiveBranch = _record_type("CognitiveBranch")
MethodMemoryRecord = _record_type("MethodMemoryRecord")
PathMemoryRecord = _record_type("PathMemoryRecord")
CollectiveSignal = _record_type("CollectiveSignal")
MemoryRevision = _record_type("MemoryRevision")
MemoryRetentionDecision = _record_type("MemoryRetentionDecision")
NativeMemoryActivationRecord = _record_type("NativeMemoryActivationRecord")

@dataclass
class MemoryActivationRequest(Contract):
    question: str = ""
    objective: str = ""
    domain: str = "unknown"
    context: dict[str, Any] = field(default_factory=dict)
    constraints: dict[str, Any] = field(default_factory=dict)
    concept_ids: list[str] = field(default_factory=list)
    start_record_ids: list[str] = field(default_factory=list)
    known_relation_ids: list[str] = field(default_factory=list)
    prior_exploration_ids: list[str] = field(default_factory=list)
    preferred_representations: list[str] = field(default_factory=list)
    precision: str = "standard"
    synthesis_level: str = "S2"
    retrieval_limit: int = 50
    graph_depth: int = 2
    persist: bool = True
    contract_name: ClassVar[str] = "MemoryActivationRequest"
    def __post_init__(self):
        super().__post_init__()
        if not self.question.strip(): raise ContractError("memory activation question is required")
        if self.precision not in {"overview", "standard", "deep"}: raise ContractError("precision must be overview, standard or deep")
        if self.synthesis_level not in {"S1", "S2", "S3"}: raise ContractError("synthesis_level must be S1, S2 or S3")
        if not 1 <= self.retrieval_limit <= 200: raise ContractError("retrieval_limit must be between 1 and 200")
        if not 0 <= self.graph_depth <= 5: raise ContractError("graph_depth must be between 0 and 5")
        for field_name in ("context", "constraints"):
            if not isinstance(getattr(self, field_name), dict): raise ContractError(f"{field_name} must be an object")
        for field_name in ("concept_ids", "start_record_ids", "known_relation_ids", "prior_exploration_ids", "preferred_representations"):
            value=getattr(self,field_name)
            if not isinstance(value,list) or any(not isinstance(item,str) for item in value): raise ContractError(f"{field_name} must be a list of strings")

@dataclass
class MemoryActivationTrace(Contract):
    id: str = field(default_factory=identifier)
    request_id: str = ""
    question: str = ""
    selected_memory_kinds: list[str] = field(default_factory=list)
    activated_record_ids: list[str] = field(default_factory=list)
    relation_ids: list[str] = field(default_factory=list)
    provenance_ids: list[str] = field(default_factory=list)
    exploration_id: str = ""
    metrics: dict[str, Any] = field(default_factory=dict)
    synthesis_level: str = "S2"
    created_at: str = field(default_factory=utc_now)
    contract_name: ClassVar[str] = "MemoryActivationTrace"
