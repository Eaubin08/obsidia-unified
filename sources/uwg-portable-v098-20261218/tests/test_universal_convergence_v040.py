from __future__ import annotations

import json

import pytest

from worldgraph.candidate_persistence_v040 import coherent_backup_new, restore_to_new_path
from worldgraph.runtime import RuntimeEngine, RuntimeContext
from worldgraph.universal_convergence_v040 import SPECS


@pytest.fixture
def runtime():
    engine=RuntimeEngine(":memory:")
    yield engine,RuntimeContext(engine.store,"v040-test")
    engine.close()


def call(rt,name,payload):
    return rt[0].registry.invoke(name+"_v040",rt[1],payload)


def edge(store,eid,source,predicate,target,**extra):
    store.put_edge({"id":eid,"subject_id":source,"predicate":predicate,"object_id":target,**extra})


def test_v040_registers_substantive_convergence_operators(runtime):
    names={x["name"] for x in runtime[0].registry.descriptors()}
    assert len(SPECS)==14 and len({key for _,key,_ in SPECS})==14
    assert len(names)>=1076
    assert all(f"{key}_v040" in names for _,key,_ in SPECS)
    descriptors={x["name"]:x for x in runtime[0].registry.descriptors()}
    assert all(any("field:" in field for field in descriptors[f"{key}_v040"]["inputs"]) for _,key,_ in SPECS)


def test_four_form_bundle_is_reconstructed_and_persisted_as_a_view(runtime):
    store=runtime[0].store
    for rid,kind in (("event","world_event"),("concept","concept"),("method","method"),("source","source"),("knowledge","knowledge")):
        store.put_node({"id":rid,"label":rid,"provenance_ids":["source"] if rid!="source" else []},kind)
    edge(store,"r-c","event","EXPLAINED_BY","concept",epistemic_status="sourced")
    edge(store,"r-m","event","STUDIED_BY","method",epistemic_status="sourced")
    edge(store,"r-s","event","DOCUMENTED_BY","source",epistemic_status="sourced")
    edge(store,"s-k","source","SUPPORTS","knowledge",epistemic_status="sourced")
    result=call(runtime,"world.convergence.bundle.build",{"record_id":"event","depth":2,"persist":True})
    assert not result["missing_forms"] and result["business_status"]=="BUSINESS_RESULT_COMPLETE"
    assert result["persisted"] and result["bundle_id"]
    bundle=store.get_node(result["bundle_id"])
    assert bundle["asserted_facts_added"] is False
    assert store.node_kind(result["bundle_id"])=="knowledge_convergence_bundle_v040"


def test_g1_g2_g3_reconstruction_reports_missing_levels_without_inference(runtime):
    store=runtime[0].store
    for rid,kind in (("p","phenomenon"),("a","assertion"),("c","concept"),("o","observation")):
        store.put_node({"id":rid,"label":rid,"epistemic_status":"observed" if rid=="o" else "sourced"},kind)
    for eid,pred,target in (("e1","DESCRIBED_BY","a"),("e2","HAS_CONCEPT","c"),("e3","OBSERVED_AS","o")):
        edge(store,eid,"p",pred,target)
    result=call(runtime,"phenomenon.g1g2g3.reconstruct",{"phenomenon_id":"p"})
    assert result["G1"]["records"] and result["G2"]["records"] and result["G3"]["records"]
    assert result["business_status"]=="BUSINESS_RESULT_COMPLETE"
    assert result["representation_equated"] is False


def test_gap_workflow_resumes_after_new_persisted_method_record(runtime):
    store=runtime[0].store
    store.put_node({"id":"concept-gravity","label":"gravity concept","definition":"gravity"},"concept")
    started=call(runtime,"knowledge.gap.workflow.start",{"query":"gravity","required_forms":["conceptual","methodological"],"limit":20})
    assert started["resume_available"] and "methodological" in started["missing_forms"]
    store.put_node({"id":"method-gravity","label":"gravity method"},"method")
    resumed=call(runtime,"knowledge.gap.workflow.resume",{"job_id":started["job_id"],"new_record_ids":["method-gravity"]})
    assert "method-gravity" in resumed["newly_seen_records"]
    assert "methodological" not in resumed["missing_forms"]
    assert resumed["network_requested"] is False


def test_relation_gap_candidates_are_existing_paths_and_review_requires_provenance(runtime):
    store=runtime[0].store
    for rid,kind in (("root","phenomenon"),("bridge","concept"),("method","method"),("ev","evidence"),("src","source")):
        store.put_node({"id":rid,"label":rid},kind)
    edge(store,"direct","root","HAS_CONCEPT","bridge")
    edge(store,"indirect","bridge","STUDIED_BY","method")
    found=call(runtime,"knowledge.relation.gap.candidates.discover",{"record_id":"root","required_forms":["methodological"],"depth":2})
    assert any(x["existing_relation"]["id"]=="indirect" for x in found["candidate_connections"])
    assert found["relation_asserted"] is False
    bad=call(runtime,"knowledge.relation.reviewed.integrate",{"candidate":{"subject_id":"root","object_id":"method","predicate":"STUDIED_BY","epistemic_status":"candidate","evidence_ids":["missing"]},"review_status":"accepted","reviewer_id":"human"})
    assert not bad["persisted"] and "missing" in bad["missing_parts"]
    good=call(runtime,"knowledge.relation.reviewed.integrate",{"candidate":{"subject_id":"root","object_id":"method","predicate":"STUDIED_BY","epistemic_status":"candidate","evidence_ids":["ev"],"provenance_ids":["src"]},"review_status":"accepted","reviewer_id":"human"})
    assert good["persisted"] and good["epistemic_status"]=="reviewed_candidate"
    assert good["kx108_authority_changed"] is False


def test_science_chain_never_fabricates_missing_observations(runtime):
    store=runtime[0].store
    store.put_node({"id":"heat","label":"heat phenomenon"},"phenomenon")
    store.put_node({"id":"model","equation":"a*x+b","assumptions":["bounded test"]},"explanatory_model")
    edge(store,"model-link","heat","MODELED_BY","model")
    result=call(runtime,"science.world.chain.resolve",{"record_id":"heat","calculate":True,"context":{"values":{"a":2,"x":3,"b":1}}})
    assert result["calculation"]["execution_kind"]=="calculation"
    assert result["calculation"]["unit_propagation_performed"] is False
    assert "compatible_observation" in result["missing_parts"]
    assert result["scientific_validation_established"] is False


def test_native_structural_synthesis_and_projection_keep_loss_boundaries(runtime):
    store=runtime[0].store
    store.put_node({"id":"e","label":"event"},"world_event")
    store.put_node({"id":"c","label":"writing","definition":"recorded language"},"concept")
    edge(store,"e-c","e","HAS_CONCEPT","c")
    synthesis=call(runtime,"knowledge.synthesis.from.structure.native",{"record_id":"e","persist":True})
    assert synthesis["persisted"] and synthesis["synthesis"]["passage_concatenation"] is False
    projection=call(runtime,"representation.forms.project.native",{"record_id":"e","requested_views":["graph","four_forms","chronology","hierarchy"]})
    assert projection["identity_map"]["e"]=="e"
    assert projection["missing_views"]==["hierarchy"]
    compare=call(runtime,"representation.crossform.compare.graph",{"left_id":"e","right_id":"c"})
    assert compare["equivalence_claimed"] is False


def test_versioned_backup_and_restore_use_new_paths_and_verify_hashes(tmp_path):
    source=tmp_path/"active.sqlite3"
    engine=RuntimeEngine(source)
    engine.store.put_node({"id":"n","label":"test"},"concept")
    engine.close()
    root=tmp_path/"checkpoints"
    checkpoint=root/"v040.sqlite3"
    manifest=coherent_backup_new(source,checkpoint,allowed_root=root)
    assert manifest["checkpoint_metrics"]["integrity"]=="ok"
    restore=restore_to_new_path(checkpoint,root/"restored.sqlite3",allowed_root=root)
    assert restore["active_candidate_overwritten"] is False
    assert restore["restored_metrics"]["nodes"]>=1
    with pytest.raises(FileExistsError): coherent_backup_new(source,checkpoint,allowed_root=root)
