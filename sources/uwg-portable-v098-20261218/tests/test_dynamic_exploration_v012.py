"""V0.12 dynamic exploration integration tests use synthetic graph data unless noted."""
import json, threading, urllib.request
import pytest
from worldgraph.contracts import DynamicExplorationRequest, EntityRecord, KnowledgeRecord, RelationRecord, WorldGraphRequest
from worldgraph.runtime import RuntimeEngine

def open_engine(path): return RuntimeEngine(path)

def test_source_profiles_are_scoped_and_do_not_expand_general_allowlist(tmp_path):
    e=open_engine(tmp_path/"sources.sqlite3")
    try:
        profiles=e.store.list_nodes("source_capability",100)
        assert len(profiles)>=10
        assert all(not e.source_registry.permits(x["payload"]["host"]) for x in profiles)
        assert not any("api_key=" in x.get("payload",{}).get("endpoint","") for x in profiles)
        assert not e.source_registry.permits("api.gbif.org") and not e.source_registry.permits("api.europeana.eu")
    finally: e.close()

def test_discovery_identifies_gaps_dimensions_methods_and_source_paths(tmp_path):
    e=open_engine(tmp_path/"discover.sqlite3")
    try:
        result=e.public_api.dynamic_exploration("discover","How does temperature and pressure affect water phase changes?",domain="physics").journey["dynamic_exploration"]
        assert result["status"]=="planned" and result["gaps"]
        names={x["name"] for x in result["dimensions"]}
        assert {"Objectif","Informations","Vérification","Échelle","Lois et structures"}<=names
        assert result["source_candidates"] and result["exploration_id"]
        assert all("query_url" in x and x["selection_score"]>0 for x in result["source_candidates"])
    finally: e.close()

def test_dynamic_run_does_not_acquire_without_explicit_opt_in(tmp_path):
    e=open_engine(tmp_path/"no-network.sqlite3")
    try:
        response=e.public_api.dynamic_exploration("run","water phase changes pressure",domain="physics",allow_acquisition=False)
        result=response.journey["dynamic_exploration"]
        assert result["acquisition"]["performed"] is False
        assert result["progress"]["sources_attempted"]==0
        assert result["progress"]["quality_not_assessed"] is True
    finally: e.close()

def test_dynamic_source_preference_selects_only_curated_provider_without_fetch(tmp_path):
    e=open_engine(tmp_path/"preferred-source.sqlite3")
    try:
        result=e.public_api.dynamic_exploration("discover","Ada Lovelace person history",domain="history",preferred_source_ids=["wikidata_entities"],source_limit=1)
        plan=result.journey["dynamic_exploration"]
        assert plan["source_candidates"][0]["provider"]=="Wikidata"
        assert plan["source_candidates"][0]["requested_preference"] is True
        assert plan["acquisition_performed"] is False
        assert not e.source_registry.permits("www.wikidata.org")
    finally: e.close()

def test_dynamic_path_discovery_composes_explicit_edges_without_asserting_composite_fact(tmp_path):
    e=open_engine(tmp_path/"composition.sqlite3")
    try:
        a=KnowledgeRecord(label="river source node",content="node A",domain="geography")
        b=KnowledgeRecord(label="river middle node",content="node B",domain="geography")
        c=KnowledgeRecord(label="river outlet node",content="node C",domain="geography")
        for item in (a,b,c): e.store.put_node(item,"knowledge")
        e.store.put_edge(RelationRecord(subject_id=a.id,object_id=b.id,predicate="FLOWS_TO",participants=[a.id,b.id],epistemic_status="candidate"))
        e.store.put_edge(RelationRecord(subject_id=b.id,object_id=c.id,predicate="LOCATED_IN",participants=[b.id,c.id],epistemic_status="candidate"))
        result=e.public_api.dynamic_exploration("discover","river source node network",domain="geography",start_record_ids=[a.id],max_depth=3).journey["dynamic_exploration"]
        path=next(x for x in result["composed_relation_paths"] if x["node_ids"][0]==a.id and x["node_ids"][-1]==c.id)
        assert len(path["relation_ids"])==2 and path["asserted_composite_relation"] is False
        assert result["composition_metrics"]["semantic_composition_asserted"] is False
    finally: e.close()

def test_perspective_projection_requires_explicit_mapping_and_preserves_original(tmp_path):
    e=open_engine(tmp_path/"perspective.sqlite3")
    try:
        source=EntityRecord(label="water sample",entity_type="sample",domain="physics",context={"temperature_c":20,"pressure_kpa":101.3})
        e.store.put_node(source,"entity")
        denied=e.public_api.dynamic_exploration("perspective","Create a thermodynamic view",source_record_id=source.id,target_representation="thermodynamic").answer
        assert "INSUFFICIENT_EVIDENCE" in denied
        result=e.public_api.dynamic_exploration("perspective","Create a thermodynamic view",source_record_id=source.id,target_representation="thermodynamic",field_mapping={"context.temperature_c":"temperature_c","context.pressure_kpa":"pressure_kpa"}).journey["dynamic_exploration"]
        assert result["status"]=="candidate_projection_created"
        assert result["source_preserved"] and not result["automatic_identity"]
        assert result["target_record"]["payload"]["projection"]=={"temperature_c":20,"pressure_kpa":101.3}
    finally: e.close()

def test_human_reorientation_and_restart_resume_same_exploration(tmp_path):
    path=tmp_path/"resume.sqlite3"
    e=open_engine(path)
    first=e.public_api.dynamic_exploration("discover","water phase pressure",domain="physics")
    exp_id=first.journey["dynamic_exploration"]["exploration_id"]
    review=e.public_api.dynamic_exploration("reorient","",exploration_id=exp_id,options=["change_method","seek_independent_source"]).journey["dynamic_exploration"]["request"]["review_request"]["id"]
    e.public_api.respond_review(review,"change_method","Use an alternate measurement method")
    e.close()
    e=open_engine(path)
    try:
        resumed=e.public_api.dynamic_exploration("resume","",exploration_id=exp_id,review_id=review,decision="change_method",allow_acquisition=False)
        assert resumed.journey["dynamic_exploration"]["resumed_from_exploration_id"]==exp_id
        assert e.store.get_node(exp_id)["status"]=="active"
    finally: e.close()

def test_anti_ouroboros_reroute_persists_comparison_and_prior_trajectory(tmp_path):
    e=open_engine(tmp_path/"reroute.sqlite3")
    try:
        anchor=KnowledgeRecord(label="water phase anchor",content="persisted synthetic reroute anchor",domain="physics")
        e.store.put_node(anchor,"knowledge")
        first=e.public_api.dynamic_exploration("discover","water phase pressure",domain="physics",start_record_ids=[anchor.id])
        exp_id=first.journey["dynamic_exploration"]["exploration_id"]
        ctx=e.public_api._context("anti-ouroboros-reroute-test")
        step={"exploration_id":exp_id,"operation":"inspect_relation","direction":"forward","query":"water phase pressure","from_ids":[anchor.id],"context":{"test_fixture":True}}
        e.registry.invoke("ouroboros.step",ctx,step)
        e.registry.invoke("ouroboros.step",ctx,step)
        options=e.registry.invoke("anti_ouroboros.reorient",ctx,{"exploration_id":exp_id})["recommendations"]
        selected=next(item for item in options if item["action"]=="change_angle")
        before={item["id"] for item in e.store.list_nodes("exploration_step",1000) if item.get("exploration_id")==exp_id}
        response=e.public_api.dynamic_exploration("resume","",exploration_id=exp_id,selected_alternative=selected,allow_acquisition=False)
        result=response.journey["dynamic_exploration"]
        assert "anti_ouroboros_reroute" in result, result
        receipt=result["anti_ouroboros_reroute"]
        assert receipt["record_type"]=="anti_ouroboros_reroute"
        assert set(receipt["previous_step_ids"])==before
        assert receipt["history_preserved"] and not receipt["epistemic_circularity_inferred"]
        assert e.store.get_node(receipt["id"])["selected_alternative"]==selected
        assert e.store.get_node(exp_id)["path_ids"]
    finally: e.close()

@pytest.mark.parametrize("action",["change_dimension","change_scale","change_granularity","change_method","change_reference_frame"])
def test_brody_policy_runs_first_admissible_registered_reroute_executor(tmp_path,action):
    e=open_engine(tmp_path/f"reroute-{action}.sqlite3")
    try:
        anchor=KnowledgeRecord(label="water phase anchor",content="persisted reroute fixture",domain="physics")
        e.store.put_node(anchor,"knowledge")
        options={"start_record_ids":[anchor.id]}
        if action in {"change_scale","change_granularity"}:
            fractal=e.public_api.native_memory("record",category="fractal",label="explicit hierarchy",referenced_ids=[anchor.id])
            options.update({"fractal_root_id":fractal["id"],"target_depth":0})
        elif action=="change_dimension":
            options.update({"dimension":"Objectif"})
        elif action=="change_method":
            options.update({"operation_id":"math.simplify","operation_inputs":{"expression":"x + 0"}})
        elif action=="change_reference_frame":
            point=e.public_api.native_memory("record",category="point",label="explicit point",provenance_ids=[anchor.id],payload={"coordinates":{"x":1.0,"y":2.0},"dimensions":{"x":{"dimension":"length","unit":"m","frame":"cartesian-0"},"y":{"dimension":"length","unit":"m","frame":"cartesian-0"}},"space_id":"cartesian-0"})
            options.update({"point_id":point["id"],"matrix":[[1,0],[0,1]],"offset":[1,0],"target_frame":"cartesian-1"})
        exp=e.public_api.dynamic_exploration("discover","water phase pressure",domain="physics",start_record_ids=[anchor.id]).journey["dynamic_exploration"]["exploration_id"]
        ctx=e.public_api._context(f"policy-{action}")
        step={"exploration_id":exp,"operation":"inspect_relation","direction":"forward","query":"water phase pressure","from_ids":[anchor.id]}
        e.registry.invoke("ouroboros.step",ctx,step); e.registry.invoke("ouroboros.step",ctx,step)
        policy={"policy_id":f"test-brody-policy-{action}","decision_authority":"Brody","action_order":[action],"inputs_by_action":{action:options}}
        response=e.public_api.dynamic_exploration("resume","",exploration_id=exp,brody_reorientation_policy=policy,allow_acquisition=False)
        result=response.journey["dynamic_exploration"]
        assert "anti_ouroboros_reroute" in result, result
        receipt=result["anti_ouroboros_reroute"]
        assert receipt["brody_policy_selection"]["selected_action"]==action
        assert receipt["executor_receipt"]["executed"] is True
        assert receipt["history_preserved"] is True
    finally: e.close()

def test_stagnation_uses_brody_policy_without_per_event_manual_choice(tmp_path):
    e=open_engine(tmp_path/"automatic-policy.sqlite3")
    try:
        anchor=KnowledgeRecord(label="automatic policy anchor",content="persisted reroute fixture",domain="physics")
        e.store.put_node(anchor,"knowledge")
        exp=e.public_api.dynamic_exploration("discover","water phase pressure",domain="physics",start_record_ids=[anchor.id]).journey["dynamic_exploration"]["exploration_id"]
        ctx=e.public_api._context("automatic-policy-stagnation")
        step={"exploration_id":exp,"operation":"inspect_relation","direction":"forward","query":"water phase pressure","from_ids":[anchor.id]}
        e.registry.invoke("ouroboros.step",ctx,step); e.registry.invoke("ouroboros.step",ctx,step)
        policy={"policy_id":"standing-brody-reroute-policy","decision_authority":"Brody","action_order":["change_dimension"],"inputs_by_action":{"change_dimension":{"dimension":"Objectif","start_record_ids":[anchor.id]}}}
        response=e.public_api.dynamic_exploration("run","water phase pressure",domain="physics",exploration_id=exp,brody_reorientation_policy=policy,allow_acquisition=False)
        run=response.journey["dynamic_exploration"]
        automatic=run["automatic_reroute"]
        assert automatic["anti_ouroboros_reroute"]["brody_policy_selection"]["selected_action"]=="change_dimension"
        assert automatic["anti_ouroboros_reroute"]["executor_receipt"]["executed"]
        assert automatic["anti_ouroboros_reroute"]["history_preserved"]
    finally: e.close()

def test_route_preferences_are_decayed_and_never_change_truth(tmp_path):
    e=open_engine(tmp_path/"signals.sqlite3")
    try:
        profile=e.store.get_node("wikidata_entities")
        e.public_api.native_memory("signal",label="successful route",referenced_ids=[profile["id"]],context={"domain":"physics"},signal_type="trail_preference",weight=0.8,outcome="success")
        e.public_api.native_memory("signal",label="failed route",referenced_ids=[profile["id"]],context={"domain":"physics"},signal_type="trail_preference",weight=0.4,outcome="failure")
        ranking=e.registry.invoke("native_memory.signal_rank",e.public_api._context("signal-check"),{"domain":"physics","signal_type":"trail_preference"})
        assert ranking["status"]=="preference_only" and ranking["truth_effect"] is False
        assert ranking["ranked"][0]["preference_score"]>0
        assert ranking["decay"]["method"]=="exponential_half_life"
    finally: e.close()

def test_dynamic_cli_and_http_share_canonical_request_path(tmp_path,capsys,monkeypatch):
    from worldgraph.cli import main
    from worldgraph.http_api import create_server
    e=open_engine(tmp_path/"http.sqlite3"); server=None
    try:
        payload=json.dumps({"objective":"find water pressure evidence","domain":"physics","allow_acquisition":False})
        assert main(["dynamic-explore","discover",payload])==0
        cli=json.loads(capsys.readouterr().out)
        assert cli["status"]=="ok" and cli["journey"]["mode"]=="dynamic_exploration"
        server=create_server(e,"127.0.0.1",0,enabled=True)
        thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
        body=json.dumps({"objective":"find geometry evidence","domain":"mathematics"}).encode()
        req=urllib.request.Request(f"http://127.0.0.1:{server.server_port}/v1/exploration/dynamic/discover",data=body,headers={"Content-Type":"application/json"},method="POST")
        with urllib.request.urlopen(req,timeout=5) as response: result=json.loads(response.read())
        assert result["journey"]["dynamic_exploration"]["status"]=="planned"
    finally:
        if server: server.shutdown(); server.server_close()
        e.close()

def test_dynamic_request_contract_bounds_operations():
    with pytest.raises(ValueError): DynamicExplorationRequest(objective="x",source_limit=6)
    with pytest.raises(ValueError): DynamicExplorationRequest(objective="x",max_depth=101)
