from __future__ import annotations

import json

import pytest

from worldgraph.runtime import RuntimeEngine, RuntimeContext
from worldgraph.universal_closure_v039 import SPECS
from worldgraph.universal_deepening_v038 import SPECS as SPECS_V038


@pytest.fixture
def runtime():
    engine=RuntimeEngine(":memory:")
    yield engine,RuntimeContext(engine.store,"v039-test")
    engine.close()


def call(rt,name,payload):
    return rt[0].registry.invoke(name+"_v039",rt[1],payload)


def edge(store,eid,source,predicate,target,**extra):
    store.put_edge({"id":eid,"subject_id":source,"predicate":predicate,"object_id":target,**extra})


def test_v039_adds_84_new_operations_and_preserves_v038_baseline(runtime):
    descriptors={x["name"]:x for x in runtime[0].registry.descriptors()}; names=set(descriptors)
    assert len(SPECS)==84 and len({x[1] for x in SPECS})==84
    assert len(SPECS_V038)==120
    assert all(f"{key}_v039" in names for _,key,_ in SPECS)
    assert sum(x.endswith("_v038") for x in names)==120
    assert len(names)>=1076 and sum(x.endswith("_v040") for x in names)==14 and sum(x.endswith("_v041") for x in names)==6
    assert "recognized field: record_id" in descriptors["knowledge.world.concept.bridge_v039"]["inputs"]
    assert any("business_status" in x for x in descriptors["composite.world.to.method_v039"]["outputs"])


def test_four_forms_of_knowledge_are_reconstructed_from_links(runtime):
    st=runtime[0].store
    records=[("world","phenomenon"),("concept","concept"),("method","method"),("source","source"),("knowledge","knowledge")]
    for rid,kind in records: st.put_node({"id":rid,"label":rid,"domain":"hydrology"},kind)
    edge(st,"c-link","world","EXPLAINED_BY","concept")
    edge(st,"m-link","world","STUDIED_BY","method")
    edge(st,"s-link","world","EVIDENCE_FOR","source")
    edge(st,"k-link","source","SOURCE_FOR","knowledge")
    bridge=call(runtime,"knowledge.world.concept.bridge",{"record_id":"world"})
    assert bridge["forms"]["conceptual_knowledge"]
    assert bridge["forms"]["methodological_knowledge"]
    assert bridge["forms"]["knowledge_paths"]
    composite=call(runtime,"composite.world.to.method",{"record_id":"world"})
    assert composite["methods"] and composite["concepts"] and composite["business_status"]=="BUSINESS_RESULT_COMPLETE"


def test_relation_candidates_require_resolvable_provenance_and_review(runtime):
    st=runtime[0].store
    for rid,kind in (("a","concept"),("b","concept"),("ev","evidence"),("src","source")):
        st.put_node({"id":rid,"label":rid},kind)
    blocked=call(runtime,"relation.candidate.construct.evidence",{"subject_id":"a","object_id":"b","predicate":"RELATED_TO","evidence_ids":["absent"]})
    assert blocked["business_status"]=="PREREQUISITES_MISSING" and not blocked["persisted"]
    candidate=call(runtime,"relation.candidate.construct.evidence",{"subject_id":"a","object_id":"b","predicate":"RELATED_TO","evidence_ids":["ev"],"source_ids":["src"],"persist_candidate":True})
    assert candidate["epistemic_status"]=="candidate" and candidate["persisted"]
    not_reviewed=call(runtime,"relation.candidate.reintegrate.reviewed",{"candidate":candidate["candidate"],"review_status":"accepted"})
    assert not_reviewed["status"]=="PREREQUISITES_MISSING" and not_reviewed["original_candidate_preserved"]
    reviewed=call(runtime,"relation.candidate.reintegrate.reviewed",{"candidate":candidate["candidate"],"review_status":"accepted","reviewer_id":"reviewer-local"})
    assert reviewed["persisted"] and reviewed["epistemic_status"]=="reviewed_candidate"


def test_graph_search_resume_consumes_successive_keyset_pages(runtime):
    st=runtime[0].store
    st.put_node({"id":"start"},"concept"); st.put_node({"id":"goal"},"concept")
    for i in range(13): edge(st,f"e-{i:02d}","start","NOISE",f"noise-{i}")
    edge(st,"z-target","start","LINKS","goal")
    staged=call(runtime,"path.exploration.stage.persisted",{"start_id":"start","goal_id":"goal","page_size":2,"max_depth":1})
    first=call(runtime,"path.exploration.resume.persisted",{"job_id":staged["job_id"],"batch_pages":1})
    assert first["resumable"] and first["cursor"]
    resumed=first
    for _ in range(20):
        if not resumed.get("resumable"): break
        resumed=call(runtime,"path.exploration.resume.persisted",{"job_id":staged["job_id"],"batch_pages":1})
    assert resumed["status"]=="FOUND"
    assert resumed["paths"][0]["nodes"]==["start","goal"]
    assert resumed["absolute_absence_proven"] is False
    saved=json.loads(st.db.execute("select payload from jobs where id=?",(staged["job_id"],)).fetchone()[0])
    assert saved["cursor"] is None and saved["found"] is True


def test_document_chain_and_domain_extension_preserve_unknowns(runtime):
    st=runtime[0].store; st.put_node({"id":"doc-source","uri":"local:doc","status":"consulted"},"source")
    staged=call(runtime,"composite.document.lifecycle",{"text":"# Water\nWater evaporates. No measurement was reported.","source_id":"doc-source"})
    assert len(staged["claims"]["claims"])==2 and staged["claims"]["claims"][1]["negation_candidate"]
    candidate=call(runtime,"document.claim.graph.candidates",{"claims":staged["claims"]["claims"],"source_id":"doc-source"})
    assert len(candidate["claim_ids"])==2 and not candidate["promoted_to_assertion"]
    rows=call(runtime,"domain.records.classify.dynamic",{"schema":{"properties":{"value":{"type":"number"}},"required":["value"]},"records":[{"id":"r","value":2,"new_field":"preserve"}]})
    assert rows["items"][0]["unknown_fields"]==["id","new_field"]


def test_typed_science_and_representation_operations_report_limits(runtime):
    out=call(runtime,"science.symbolic.system.solve.bounded",{"equations":["x+y-3","x-y-1"],"symbols":["x","y"]})
    assert out["solutions"]==[{"x":"2","y":"1"}]
    dist=call(runtime,"cloud.dimension.distance.strict",{"left":{"coordinates":{"x":1},"units":{"x":"m"},"reference_system":"local"},"right":{"coordinates":{"x":2},"units":{"x":"m"},"reference_system":"local"},"dimensions":["x"]})
    assert dist["distance"]==1
    unknown=call(runtime,"cloud.dimension.distance.strict",{"left":{"coordinates":{"x":1},"units":{},"reference_system":"local"},"right":{"coordinates":{"x":2},"units":{},"reference_system":"local"},"dimensions":["x"]})
    assert unknown["distance"] is None and unknown["distance_status"]=="PREREQUISITES_MISSING"


def test_fourform_gap_reports_missing_links_without_inventing_them(runtime):
    st=runtime[0].store; st.put_node({"id":"event","label":"event"},"world_event")
    result=call(runtime,"knowledge.relation.gaps.identify.forms",{"record_id":"event","required_forms":["conceptual_knowledge","methodological_knowledge","knowledge_paths"]})
    assert result["missing_forms"]==["conceptual_knowledge","methodological_knowledge","knowledge_paths"]
    plan=call(runtime,"knowledge.relation.gap.plan.sources",{"record_id":"event","missing_relation_types":["STUDIED_BY"]})
    assert plan["relation_asserted"] is False and plan["network_requested"] is False


def test_document_and_interface_composites_are_not_complete_without_inputs(runtime):
    doc=call(runtime,"composite.document.lifecycle",{"text":"A partial document."})
    assert doc["business_status"]=="PARTIAL_RESULT"
    compat=call(runtime,"interface.contract.compatibility.typed",{"source_contract":{"outputs":["record_id"]},"target_contract":{"inputs":["record_id","source_id"]}})
    assert not compat["compatible"] and compat["missing_inputs"]==["source_id"]


def test_transitive_provenance_trace_uses_bounded_walk_and_preserves_lineage(runtime):
    st=runtime[0].store
    st.put_node({"id":"src-a","origin_id":"origin-a"},"source")
    st.put_node({"id":"claim-a"},"knowledge")
    edge(st,"lineage-a","claim-a","DERIVED_FROM","src-a")
    result=call(runtime,"knowledge.provenance.trace.transitive",{"record_ids":["claim-a"],"depth":2,"budget":50})
    assert result["records"]
    assert result["lineage_relations"][0]["predicate"]=="DERIVED_FROM"
    assert result["origin_independence_inferred"] is False
