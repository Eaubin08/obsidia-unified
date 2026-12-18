"""Logical, non-destructive classification of records in UWG's shared graph."""
from __future__ import annotations

from .contracts import CapabilityDescriptor

_KINDS={
    "world":{"entity","observation","phenomenon","event","process","system","structure","measurement"},
    "conceptual":{"concept","knowledge","assertion","semantic_proposition","mathematical_expression","math_expression_segment","semantic_knowledge_candidate","concept_characterization_candidate","knowledge_composition","knowledge_summary","scientific_law","definition","point_cloud","multidimensional_point","scientific_variable","scientific_parameter","scientific_condition","explanatory_model"},
    "methodological":{"method","scientific_method","method_composition","dynamic_method_composition"},
    "experiential":{"cognitive_method_experience","method_experience","learned_structure","cognitive_reconstruction_problem","exploration_path","exploration_step","method_trajectory"},
    "epistemic_support":{"evidence","provenance","assertion_evidence","source_interpretation"},
    "documentary_source":{"source","bibliographic_record","citation"},
    "representation":{"canonical_structure","phenomenon_structure_candidate","structure_transformation","fractal_structure","fractal_memory","multiscale_representation","symbolic_representation","ars_representation","ard_state","continuum_transition","MemoryRepresentation","PointCloudRecord","ARSRepresentation","ARDState","scientific_calculation","scientific_simulation"},
    "operational":{"native_explanation_candidate","cognitive_method_step_execution","method_composition_execution","dynamic_path_candidate","memory_activation_record","scientific_acquisition_job","scientific_acquisition_campaign","event_log","performance_metric","diagnostic"},
}

def category_for_kind(kind: str) -> str:
    matches=[name for name,kinds in _KINDS.items() if kind in kinds]
    if len(matches)==1: return matches[0]
    return "unclassified" if not matches else "overlapping_classification"

def install_patrimony_capabilities(engine, registry):
    def classify(ctx,payload):
        node_id=str(payload.get("node_id","")); kind=ctx.store.node_kind(node_id)
        if not kind: return {"status":"NOT_FOUND","node_id":node_id,"category":"unclassified"}
        return {"status":"CLASSIFIED","node_id":node_id,"kind":kind,"category":category_for_kind(kind),"identity_preserved":True,"classification_mutates_record":False}

    def metrics(ctx,payload):
        rows=ctx.store.db.execute("SELECT kind,COUNT(*),SUM(LENGTH(payload)) FROM nodes GROUP BY kind").fetchall()
        totals={name:{"node_count":0,"serialized_payload_bytes":0,"kinds":{}} for name in (*_KINDS,"unclassified")}
        for kind,count,size in rows:
            category=category_for_kind(kind)
            row=totals.setdefault(category,{"node_count":0,"serialized_payload_bytes":0,"kinds":{}})
            row["node_count"]+=int(count); row["serialized_payload_bytes"]+=int(size or 0); row["kinds"][kind]=int(count)
        return {"categories":totals,"edge_count":ctx.store.db.execute("SELECT COUNT(*) FROM edges").fetchone()[0],"events_are_operational":True,"classification":"logical by current node kind; historical record payloads are not rewritten"}

    registry.register(CapabilityDescriptor(name="patrimony.classify",version="0.24",description="Classify a shared-graph node as world, conceptual, methodological, experiential or operational without rewriting it",inputs=["node_id"],outputs=["logical heritage category"]),classify)
    registry.register(CapabilityDescriptor(name="patrimony.metrics",version="0.24",description="Aggregate node counts and payload sizes by logical heritage category",inputs=[],outputs=["category counts and payload bytes"]),metrics)
