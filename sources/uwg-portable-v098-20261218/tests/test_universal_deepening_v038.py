from __future__ import annotations

import pytest

from worldgraph.runtime import RuntimeEngine, RuntimeContext
from worldgraph.universal_deepening_v038 import SPECS


@pytest.fixture
def runtime():
    engine=RuntimeEngine(":memory:")
    yield engine,RuntimeContext(engine.store,"v038-test")
    engine.close()


def call(rt,name,payload):
    return rt[0].registry.invoke(name+"_v038",rt[1],payload)


def edge(store,eid,source,predicate,target,**extra):
    store.put_edge({"id":eid,"subject_id":source,"predicate":predicate,"object_id":target,**extra})


def test_v038_registers_120_distinct_operations_after_preserving_796(runtime):
    descriptors={x["name"]:x for x in runtime[0].registry.descriptors()}
    names=set(descriptors)
    assert len(SPECS)==120 and len({x[1] for x in SPECS})==120
    assert all(f"{key}_v038" in names for _,key,_ in SPECS)
    assert len(names)>=1076 and sum(x.endswith("_v040") for x in names)==14 and sum(x.endswith("_v041") for x in names)==6
    assert "left_unit" in descriptors["science.units.verify.strict_v038"]["inputs"]
    assert "values with numeric value and unit" in descriptors["composite.law.calculate_v037"]["inputs"]
    assert "compatible only when both units parse" in descriptors["science.units.verify.strict_v038"]["outputs"]


def test_local_source_acquisition_resumes_by_cursor_and_batch(runtime):
    st=runtime[0].store
    st.put_node({"id":"src","allowed":True,"access_conditions":{"reuse_allowed":True}},"source")
    staged=call(runtime,"source.acquisition.stage",{"source_id":"src","authorized_local_processing":True,"batch_size":2,"records":[{"kind":"concept","record":{"id":"a","label":"A"}},{"kind":"concept","record":{"id":"b","label":"B"}},{"kind":"concept","record":{"id":"c","label":"C"}}]})
    first=call(runtime,"source.acquisition.resume.execute",{"job_id":staged["job_id"]})
    second=call(runtime,"source.acquisition.resume.execute",{"job_id":staged["job_id"]})
    assert first["cursor_before"]==0 and first["cursor_after"]==2 and not first["complete"]
    assert second["cursor_before"]==2 and second["cursor_after"]==3 and second["complete"]
    assert st.get_node("c")["source_ids"]==["src"]
    blocked=call(runtime,"source.acquisition.stage",{"source_id":"src","records":[]})
    assert blocked["status"]=="BLOCKED" and blocked["network_access"] is False


def test_path_pages_reach_late_neighbor_and_bound_absence_is_scoped(runtime):
    st=runtime[0].store
    for i in range(510): edge(st,f"n-{i:04}","anchor","NOISE",f"x{i}")
    edge(st,"z-last","anchor","LINKS","target")
    out=call(runtime,"path.route.alternatives.deep",{"start_id":"anchor","goal_id":"target","max_depth":1,"page_size":40,"edge_page_budget":40})
    assert out["paths"] and out["paths"][0]["nodes"]==["anchor","target"]
    absent=call(runtime,"path.route.alternatives.deep",{"start_id":"anchor","goal_id":"missing","max_depth":1,"page_size":40,"edge_page_budget":40})
    assert absent["absolute_absence_proven"] is False
    assert absent["search_status"] in {"NO_PATH_WITHIN_DECLARED_SCOPE","NOT_FOUND_WITHIN_BUDGET"}


def test_law_composite_calculates_only_with_model_expression_and_units(runtime):
    st=runtime[0].store
    st.put_node({"id":"src","allowed":True,"status":"retrieved"},"source")
    st.put_node({"id":"expr","source_id":"src","expression":"m*x","context":{"output_unit":"m"}},"mathematical_expression")
    st.put_node({"id":"law","label":"linear law","variables":["x"],"parameters":["m"],"conditions":[],"expression_id":"expr"},"scientific_model")
    result=runtime[0].registry.invoke("composite.law.calculate_v037",runtime[1],{"model_id":"law","values":{"x":{"value":3,"unit":"m"},"m":{"value":2,"unit":"dimensionless"}},"capitalize_result":True})
    assert result["execution_status"]=="EXECUTED"
    assert result["business_status"]=="BUSINESS_RESULT_COMPLETE"
    assert result["calculation"]["value"]==6
    assert result["empirical_validation"] is False
    missing=runtime[0].registry.invoke("composite.law.calculate_v037",runtime[1],{"model_id":"law","values":{}})
    assert missing["business_status"]=="PREREQUISITES_MISSING"
    assert missing["calculation"] is None


def test_concept_and_phenomenon_composites_report_missing_business_parts(runtime):
    st=runtime[0].store
    st.put_node({"id":"c","label":"water phase transition","definition":"transition between states"},"concept")
    edge(st,"def","c","HAS_DEFINITION","phase transition")
    explanation=runtime[0].registry.invoke("composite.concept.explain_v037",runtime[1],{"concept_id":"c"})
    assert explanation["definitions"] and explanation["parts_present"]["definitions"]
    assert explanation["missing_parts"]
    st.put_node({"id":"ph","label":"evaporation"},"phenomenon")
    edge(st,"part","ph","HAS_PART","water")
    reconstruction=runtime[0].registry.invoke("composite.phenomenon.reconstruct_v037",runtime[1],{"phenomenon_id":"ph"})
    assert reconstruction["parts_present"]["constituents"]
    assert "observations" in reconstruction["missing_parts"]
    assert reconstruction["business_status"]=="PARTIAL_RESULT"


def test_event_context_keeps_uncertainty_and_does_not_infer_causality(runtime):
    st=runtime[0].store
    st.put_node({"id":"ev","label":"event","temporal":{"start":"100","end":"110","uncertainty":"approximate"}},"world_event")
    st.put_node({"id":"period","label":"period"},"world_period")
    edge(st,"period-link","ev","DURING","period")
    result=runtime[0].registry.invoke("composite.event.context_v037",runtime[1],{"event_id":"ev"})
    assert result["uncertainty_preserved"] and not result["causality_inferred"]
    assert result["periods"][0]["id"]=="period"
    assert result["business_status"]=="PARTIAL_RESULT"


def test_strict_unit_operation_does_not_equate_unknown_units(runtime):
    result=call(runtime,"science.units.verify.strict",{"left_unit":"unit-that-does-not-exist","right_unit":"other-unit"})
    assert result["compatible"] is False
    assert result["status"]=="PREREQUISITES_MISSING"
