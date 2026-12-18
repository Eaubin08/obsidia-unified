from __future__ import annotations

import pytest

from worldgraph.runtime import RuntimeEngine, RuntimeContext
from worldgraph.advanced_expansion_v037 import SPECS
from worldgraph.universal_deepening_v038 import SPECS as SPECS_V038


@pytest.fixture
def runtime():
    engine=RuntimeEngine(":memory:")
    yield engine,RuntimeContext(engine.store,"v037-test")
    engine.close()


def call(rt,name,payload):
    return rt[0].registry.invoke(name+"_v037",rt[1],payload)


def edge(store,eid,source,predicate,target,**extra):
    store.put_edge({"id":eid,"subject_id":source,"predicate":predicate,"object_id":target,**extra})


def test_v037_adds_120_unique_registered_operations_and_preserves_total(runtime):
    names={x["name"] for x in runtime[0].registry.descriptors()}
    assert len(SPECS)==120 and len({x[1] for x in SPECS})==120
    assert all(f"{key}_v037" in names for _,key,_ in SPECS)
    assert len(SPECS_V038)==120 and all(f"{key}_v038" in names for _,key,_ in SPECS_V038)
    assert len(names)>=1076 and sum(x.endswith("_v040") for x in names)==14 and sum(x.endswith("_v041") for x in names)==6


def test_indexed_graph_subgraph_and_multi_anchor_intersection(runtime):
    store=runtime[0].store
    store.put_node({"id":"a","label":"A"},"concept")
    store.put_node({"id":"b","label":"B"},"concept")
    store.put_node({"id":"shared","label":"Shared"},"concept")
    edge(store,"r1","a","RELATED_TO","shared")
    edge(store,"r2","b","RELATED_TO","shared")
    out=call(runtime,"graph.anchors.search",{"anchor_ids":["a","b"],"radius":1})
    assert out["shared_nodes"]==["shared"] and out["intersection_is_exhaustive"]
    sub=call(runtime,"graph.relevance.subgraph",{"anchor_ids":["a"],"depth":1})
    assert "shared" in sub["node_ids"] and sub["relations"][0]["id"]=="r1"


def test_concept_definition_and_gaps_reconstruct_graph_facts(runtime):
    st=runtime[0].store
    st.put_node({"id":"c","label":"Condensation","domain":"hydrology"},"concept")
    edge(st,"d","c","HAS_DEFINITION","phase change")
    edge(st,"p","c","HAS_PROPERTY","latent heat")
    result=call(runtime,"concept.definition.from_graph",{"concept_id":"c"})
    assert result["definitions"][0]["object_id"]=="phase change"
    gaps=call(runtime,"concept.knowledge.gaps",{"concept_id":"c"})
    assert "mechanisms" in gaps["unrepresented_aspects"] and gaps["absence_proven"]


def test_system_feedback_and_missing_dependencies_are_explicit(runtime):
    st=runtime[0].store
    for node in ("s","x","y"): st.put_node({"id":node},"system")
    edge(st,"e1","s","INTERACTS_WITH","x")
    edge(st,"e2","x","FEEDBACK_TO","y")
    edge(st,"e3","y","FEEDBACK_TO","x")
    edge(st,"e4","s","DEPENDS_ON","absent")
    feedback=call(runtime,"system.feedback.detect",{"system_id":"s"})
    assert feedback["explicit_cycles"]
    missing=call(runtime,"system.dependencies.resolve",{"system_id":"s"})
    assert missing["missing_endpoints"]==["absent"]


def test_cross_domain_comparison_does_not_promote_analogy(runtime):
    out=call(runtime,"domain.analogy.conditional",{"left":{"domain":"biology","structure":{"parts":[1,2]},"conditions":["ambient"]},"right":{"domain":"engineering","structure":{"parts":[1,2]},"conditions":["load"]},"conditions":["candidate comparison"]})
    assert out["analogy_is_equivalence"] is False
    assert out["shared_structure"]==["parts"]


def test_representation_conversions_keep_offsets_and_losses(runtime):
    parsed=call(runtime,"representation.text.to.claims",{"text":"A claim.\n\nAnother claim."})
    assert len(parsed["claims"])==2 and parsed["claims"][1]["start"]==10
    losses=call(runtime,"representation.losses.compare",{"before":{"x":1,"y":2},"after":{"x":1,"y":3,"z":4}})
    assert losses["changed"]=={"y":[2,3]} and losses["added"]==["z"]


def test_safe_science_calculation_and_bounded_root(runtime):
    value=call(runtime,"science.equation.substitute",{"expression":"a*x + b","values":{"a":3,"x":4,"b":2}})
    assert value["value"]==14 and value["type"]=="calculation"
    root=call(runtime,"science.numeric.solve.bracket",{"expression":"x*x-2","variable":"x","lower":1,"upper":2,"tolerance":1e-8})
    assert abs(root["root"]-2**0.5)<1e-7
    with pytest.raises(ValueError):
        call(runtime,"science.equation.substitute",{"expression":"__import__('os').system('x')","values":{}})


def test_science_model_observation_comparison_requires_matching_context(runtime):
    result=call(runtime,"science.model.observation.compare",{"predictions":[{"time":"t1","value":4,"unit":"m","condition":"wet"}],"observations":[{"id":"obs","time":"t1","value":5,"unit":"m","condition":"wet"}]})
    assert result["comparisons"][0]["residual"]==1
    assert result["comparisons"][0]["compatible"] and not result["agreement_is_validation"]


def test_partial_method_order_and_runtime_composition_execute_real_ops(runtime):
    order=call(runtime,"method.steps.partial.order",{"steps":[{"id":"b","depends_on":["a"]},{"id":"a","depends_on":[]}]})
    assert order["ordered_steps"]==["a","b"]
    composed=call(runtime,"method.operations.compose",{"steps":[{"capability":"concept.definition.reconstruct_v036","payload":{"concept_id":"missing"},"result_key":"definition"}]})
    assert composed["complete"] and composed["bindings"]["definition"]["concept_id"]=="missing"


def test_capability_composite_executes_registered_runtime_steps(runtime):
    runtime[0].store.put_node({"id":"concept-x","label":"Example"},"concept")
    result=call(runtime,"composite.concept.explain",{"concept_id":"concept-x"})
    assert result["execution_status"]=="EXECUTED"
    assert result["business_status"]=="PARTIAL_RESULT"
    assert "definitions" in result["missing_parts"]


def test_domain_extension_and_unknown_fields_preserve_original_record(runtime):
    record={"id":"r","value":4,"new_metric":9}
    result=call(runtime,"domain.record.validate",{"record":record,"schema":{"properties":{"value":{"type":"integer"}},"required":["value"]}})
    assert result["valid"] and result["unknown_fields_preserved"]==["id","new_metric"]
    assert record["new_metric"]==9


def test_knowledge_reconstruction_uses_canonical_graph(runtime):
    runtime[0].store.put_node({"id":"k","label":"Claim","version":2},"knowledge")
    out=call(runtime,"knowledge.record.reconstruct",{"record_id":"k"})
    assert out["record"]["label"]=="Claim" and out["kind"]=="knowledge"
    missing=call(runtime,"knowledge.restart.verify",{"record_ids":["k","absent"],"new_runtime":False})
    assert [x["exists"] for x in missing["checks"]]==[True,False]


def test_indexed_multidomain_route_reports_search_completeness(runtime):
    edge(runtime[0].store,"ab","a","LINKS","b",semantic={"domain":"physics"})
    edge(runtime[0].store,"bc","b","LINKS","c",semantic={"domain":"geology"})
    result=call(runtime,"graph.domains.navigate",{"start_id":"a","goal_id":"c","max_depth":3})
    assert result["found"] and result["domain_sequence"]==["physics","geology"]


def test_persisted_composition_receipt_is_reusable(runtime):
    saved=call(runtime,"composite.receipt.persist",{"receipt":{"status":"PARTIAL","outputs":["k1"],"steps":2}})
    assert saved["persisted"]
    restored=call(runtime,"knowledge.record.reconstruct",{"record_id":saved["receipt_id"]})
    assert restored["record"]["status"]=="PARTIAL"
