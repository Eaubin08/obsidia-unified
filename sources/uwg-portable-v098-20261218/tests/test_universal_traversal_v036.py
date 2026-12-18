from __future__ import annotations

import json
import pytest

from worldgraph.runtime import RuntimeEngine, RuntimeContext
from worldgraph.universal_exploitation_v035 import SPECS as SPECS_V035
from worldgraph.universal_representation_v034 import SPECS as SPECS_V034
from worldgraph.universal_traversal_v036 import SPECS as SPECS_V036
from worldgraph.advanced_expansion_v037 import SPECS as SPECS_V037
from worldgraph.universal_deepening_v038 import SPECS as SPECS_V038


@pytest.fixture
def runtime():
    engine=RuntimeEngine(":memory:")
    yield engine,RuntimeContext(engine.store,"v036-test")
    engine.close()


def call(runtime,name,payload):
    return runtime[0].registry.invoke(name+"_v036",runtime[1],payload)


def add_edge(store,eid,source,predicate,target,**extra):
    row={"id":eid,"subject_id":source,"predicate":predicate,"object_id":target,**extra}
    store.put_edge(row)


def test_v036_adds_122_unique_operations_and_preserves_previous_contracts(runtime):
    names={x["name"] for x in runtime[0].registry.descriptors()}
    assert len(SPECS_V036)==122 and len({x[1] for x in SPECS_V036})==122
    assert all(f"{key}_v036" in names for _,key,_ in SPECS_V036)
    assert all(f"{key}_v034" in names for _,key,*_ in SPECS_V034)
    assert all(f"{key}_v035" in names for _,key,_,_ in SPECS_V035)
    assert len(SPECS_V037)==120 and all(f"{key}_v037" in names for _,key,_ in SPECS_V037)
    assert len(SPECS_V038)==120 and all(f"{key}_v038" in names for _,key,_ in SPECS_V038)
    assert len(names)>=1076 and sum(x.endswith("_v040") for x in names)==14 and sum(x.endswith("_v041") for x in names)==6


def test_schema_inference_mapping_and_version_diff_are_operational(runtime):
    rows=[{"id":"a","measure":{"value":2,"unit":"m"}},{"id":"b","measure":{"value":3,"unit":"m"}}]
    inferred=call(runtime,"source.schema.infer",{"records":rows})
    assert inferred["schema"]["measure.value"]["observed_types"]==["int"]
    mapped=call(runtime,"source.schema.map",{"records":rows,"mapping":{"measure.value":"value","measure.unit":"unit"}})
    assert mapped["records"]==[{"value":2,"unit":"m"},{"value":3,"unit":"m"}]
    diff=call(runtime,"source.version.diff",{"left_records":[{"id":"a","x":1}],"right_records":[{"id":"a","x":2},{"id":"b"}]})
    assert diff["added"]==["b"] and diff["changed"][0]["fields"]==["x"]


def test_indexed_path_search_reaches_relation_older_than_20000_edge_prefix(runtime):
    store=runtime[0].store
    add_edge(store,"path-1","start","LINKS","middle")
    add_edge(store,"path-2","middle","LINKS","goal")
    payloads=[]
    for i in range(20001):
        row={"id":f"noise-{i:05d}","subject_id":f"noise-s-{i}","predicate":"UNRELATED","object_id":f"noise-o-{i}"}
        payloads.append((row["id"],row["subject_id"],row["predicate"],row["object_id"],"{}",json.dumps(row),None,None,None,None,None,"candidate"))
    store.db.executemany("INSERT INTO edges(id,source,predicate,target,dimensions,payload,spatial_frame,temporal_start,temporal_end,semantic_domain,symbolic_system,representation_status) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",payloads)
    store.db.commit()
    out=call(runtime,"path.indexed.search",{"start_id":"start","goal_id":"goal","max_depth":3})
    assert out["found"] is True
    assert out["paths"][0]["nodes"]==["start","middle","goal"]
    assert out["network_access_performed"] is False
    previous=runtime[0].registry.invoke("path.indirect.search_v035",runtime[1],{"start_id":"start","goal_id":"goal","max_depth":3})
    assert previous["nodes"]==["start","middle","goal"]


def test_keyset_relation_pages_and_incomplete_search_are_distinguished(runtime):
    store=runtime[0].store
    for i in range(5): add_edge(store,f"e{i}","n","P","x"+str(i))
    first=call(runtime,"graph.neighbors.page",{"node_id":"n","direction":"out","limit":2})
    second=call(runtime,"graph.neighbors.page",{"node_id":"n","direction":"out","limit":2,"cursor":first["next_cursor"]})
    third=call(runtime,"graph.neighbors.page",{"node_id":"n","direction":"out","limit":2,"cursor":second["next_cursor"]})
    ids=[e["id"] for page in (first,second,third) for e in page["items"]]
    assert len(ids)==len(set(ids))==5 and first["has_more"] and not third["has_more"]
    limited=call(runtime,"path.indexed.search",{"start_id":"n","goal_id":"absent","page_size":1,"max_depth":2})
    assert limited["search_status"]=="NO_PATH_WITHIN_DECLARED_SCOPE"
    assert limited["within_scope_exhausted"] and not limited["absolute_absence_proven"]
    assert limited["absence_proven"] is False


def test_persisted_concept_and_phenomenon_operators_reconstruct_available_links(runtime):
    store=runtime[0].store
    store.put_node({"id":"water","label":"Water cycle","domain":"hydrology"},"phenomenon")
    store.put_node({"id":"evap","label":"Evaporation"},"concept")
    add_edge(store,"r1","water","HAS_PART","evap")
    add_edge(store,"r2","water","UNDER_CONDITION","heat")
    out=call(runtime,"phenomenon.decompose.persisted",{"phenomenon_id":"water"})
    assert [x["object_id"] for x in out["components"]]==["evap"]
    definition=call(runtime,"concept.definition.reconstruct",{"concept_id":"water"})
    assert definition["definition_complete"] is False and "definition" in definition["missing_aspects"]


def test_transformations_have_loss_receipts_and_reconstruct_only_available_fields(runtime):
    projected=call(runtime,"transform.fields.project",{"records":[{"id":"x","a":2,"b":3}],"fields":["a"]})
    assert projected["records"]==[{"a":2}] and projected["losses"]==[["b","id"]]
    recon=call(runtime,"transform.reconstruct.available",{"representation":projected["records"][0],"requested_fields":["a","b"]})
    assert recon["record"]=={"a":2} and recon["snapshot_fallback_used"] is False


def test_multiscale_tree_and_science_keep_contextual_limits(runtime):
    store=runtime[0].store
    add_edge(store,"tree","tree-root","PARENT_OF","leaf",provenance_ids=["source-1"])
    assert call(runtime,"multiscale.parents.navigate",{"node_id":"leaf"})["parents"]==["tree-root"]
    cloud=call(runtime,"cloud.neighbors.search",{"target":{"coordinates":{"x":0},"reference_system":"grid"},"points":[{"id":"p","coordinates":{"x":3},"reference_system":"grid"}],"dimensions":["x"]})
    assert cloud["neighbors"][0]["distance"]==3
    classified=call(runtime,"science.observation.classify",{"observations":[{"id":"o","value":4,"unit":"m"},{"id":"meta","acquired_at":"t"}]})
    assert [x["classification"] for x in classified["items"]]==["quantitative_measurement","observation_record"]


def test_composition_calls_runtime_capabilities_and_persists_receipt(runtime):
    result=call(runtime,"api.composition.execute",{"values":{"records":[{"id":"x","a":1,"b":2}]},"steps":[
        {"capability":"transform.fields.project_v036","bindings":{"records":"records"},"parameters":{"fields":["a"]},"save_as":"projection"},
        {"capability":"cloud.project.dimensions_v036","bindings":{"records":"projection.records"},"parameters":{"dimensions":["a"]},"save_as":"cloud"}]})
    assert result["status"]=="EXECUTED" and len(result["trace"])==2
    assert runtime[0].store.get_node(result["receipt_id"])["kind"]=="composition_receipt"
    assert result["values"]["cloud"]["points"][0]["coordinates"]=={"a":1}


def test_domain_and_revision_operations_do_not_overwrite_or_resolve(runtime):
    ext=call(runtime,"domain.schema.extend",{"base_schema":{"version":"1","properties":{"a":{"type":"string"}}},"extension":{"version":"2","properties":{"b":{"type":"number"}}},"new_version":"2"})
    assert set(ext["extended_schema"]["properties"])=={"a","b"}
    diff=call(runtime,"revision.context.differentiate",{"left":{"domain":"a","object_value":1},"right":{"domain":"b","object_value":1}})
    assert diff["conflict_status"]=="contextual_difference" and diff["automatic_resolution"] is False

