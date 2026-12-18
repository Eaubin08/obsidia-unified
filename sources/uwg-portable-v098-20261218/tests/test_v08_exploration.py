"""V0.8 integration scenarios through the canonical RuntimeEngine entry."""
from __future__ import annotations

from worldgraph import RuntimeEngine,WorldGraphRequest
from worldgraph.contracts import AssertionRecord,EntityRecord,RelationRecord,SourceRecord


def action(engine,name,payload,query=None):
    response=engine.handle(WorldGraphRequest(query=query or f"run exploration operation {name}",mode="explore",context={"exploration_action":name,"payload":payload}))
    assert response.status=="ok",response.answer
    return response.journey["result"]


def start(engine,objective="Investigate a directed system",**kwargs):
    return action(engine,"start",{"objective":objective,**kwargs})["exploration"]


def test_v08_scenario_a_three_documents_one_known_upstream_origin(tmp_path):
    engine=RuntimeEngine(tmp_path/"lineage.sqlite3")
    try:
        root=SourceRecord(id="origin",uri="https://origin.example/",title="Initial statement",provider="origin",independence_group="origin",source_role="primary")
        engine.store.put_node(root,"source")
        docs=[]
        for index in range(3):
            item=SourceRecord(id=f"doc-{index}",uri=f"https://doc{index}.example/",provider=f"publisher-{index}",independence_group=f"group-{index}",source_role="secondary",parent_source_ids=[root.id])
            engine.store.put_node(item,"source"); docs.append(item.id)
        explore=start(engine,"Check a repeated citation")
        action(engine,"step",{"exploration_id":explore["id"],"source_ids":docs,"query":"Inspect three publications"})
        result=action(engine,"analyze",{"exploration_id":explore["id"]})
        assert result["three_document_paths"] is True
        assert result["source_lineage"]["document_path_count"]==3
        assert result["source_lineage"]["known_origin_count"]==1
        assert result["independent_corroboration"]=="unverified"
    finally: engine.close()


def test_v08_scenario_b_physical_relation_cycle_is_not_cognitive_cycle(tmp_path):
    engine=RuntimeEngine(tmp_path/"physical-cycle.sqlite3")
    try:
        a=EntityRecord(id="reservoir-a",label="Reservoir A",entity_type="physical_system",domain="physics")
        b=EntityRecord(id="reservoir-b",label="Reservoir B",entity_type="physical_system",domain="physics")
        engine.store.put_node(a,"entity"); engine.store.put_node(b,"entity")
        engine.store.put_edge(RelationRecord(id="feedback-ab",subject_id=a.id,object_id=b.id,predicate="TRANSFERS_HEAT_TO",epistemic_status="candidate",context={"system":"closed feedback fixture"}))
        engine.store.put_edge(RelationRecord(id="feedback-ba",subject_id=b.id,object_id=a.id,predicate="TRANSFERS_HEAT_TO",epistemic_status="candidate",context={"system":"closed feedback fixture"}))
        explore=start(engine,"Inspect a physical feedback loop",start_record_ids=[a.id])
        result=action(engine,"analyze",{"exploration_id":explore["id"]})
        assert any(item["classification"]=="RELATIONAL_CYCLE" and item["cognitive_circularity"] is False for item in result["relational_cycles"])
        assert result["cognitive_dependency_cycles"]==[]
        assert result["automatic_relation_deletion"] is False
    finally: engine.close()


def test_v08_scenario_c_reciprocity_retains_directional_meaning(tmp_path):
    engine=RuntimeEngine(tmp_path/"reciprocity.sqlite3")
    try:
        cause=EntityRecord(id="cause",label="Cause",entity_type="event",domain="physics")
        effect=EntityRecord(id="effect",label="Effect",entity_type="event",domain="physics")
        engine.store.put_node(cause,"entity"); engine.store.put_node(effect,"entity")
        relation=RelationRecord(id="causal-edge",subject_id=cause.id,object_id=effect.id,predicate="CAUSES",epistemic_status="candidate",compatibility_conditions=["same system and period"])
        engine.store.put_edge(relation)
        explore=start(engine,"Explore causes and effects",start_record_ids=[cause.id,effect.id],directions=["forward","reverse"])
        result=action(engine,"reciprocal",{"exploration_id":explore["id"],"relation_id":relation.id})
        assert result["candidate"]["source_id"]==effect.id
        assert result["candidate"]["target_id"]==cause.id
        assert result["candidate"]["candidate_predicate"]=="CAUSED_BY"
        assert result["candidate"]["relationship_is_symmetric"] is False
        assert engine.store.get_relation(relation.id)["predicate"]=="CAUSES"
    finally: engine.close()


def test_v08_scenario_d_multiscale_comparison_keeps_noninvariance_explicit(tmp_path):
    engine=RuntimeEngine(tmp_path/"scales.sqlite3")
    try:
        nodes=[EntityRecord(id=value,label=value,entity_type="system",domain="biology") for value in ("local-a","part-a","global-b","part-b")]
        for node in nodes: engine.store.put_node(node,"entity")
        engine.store.put_edge(RelationRecord(id="local-part",subject_id="local-a",object_id="part-a",predicate="HAS_PART",epistemic_status="candidate"))
        engine.store.put_edge(RelationRecord(id="global-part",subject_id="global-b",object_id="part-b",predicate="HAS_PART",epistemic_status="candidate"))
        explore=start(engine,"Compare local and global structure",start_record_ids=["local-a","global-b"])
        result=action(engine,"fractal",{"exploration_id":explore["id"],"from_record_ids":["local-a"],"to_record_ids":["global-b"],"from_scale":"local","to_scale":"global","conditions":["same domain fixture"]})
        assert result["comparison"]["structural_overlap_candidate"] is True
        assert result["comparison"]["invariance_assumed"] is False
        assert result["comparison"]["equivalence_asserted"] is False
        assert len(result["candidate_relation_ids"])==1
        assert engine.store.get_relation(result["candidate_relation_ids"][0])["epistemic_status"]=="candidate"
    finally: engine.close()


def test_v08_scenario_e_repeated_path_and_blocker_reorient_without_auto_action(tmp_path):
    engine=RuntimeEngine(tmp_path/"repeat.sqlite3")
    try:
        explore=start(engine,"Find a causal mechanism")
        payload={"exploration_id":explore["id"],"operation":"inspect_gap","direction":"forward","query":"Identify the missing mechanism"}
        action(engine,"step",payload)
        repeated=action(engine,"step",payload)
        assert repeated["outcome"]["classification"]=="repetition"
        assert repeated["repetition_finding"]["finding_type"]=="repeated_path"
        action(engine,"obstacle",{"exploration_id":explore["id"],"code":"missing_independent_source","description":"No new source provider"})
        obstacle=action(engine,"obstacle",{"exploration_id":explore["id"],"code":"missing_independent_source","description":"No new source provider"})
        assert obstacle["repeated"] is True
        result=action(engine,"reorient",{"exploration_id":explore["id"]})
        assert result["recommendations"]
        assert result["automatic_reorientation"] is False
    finally: engine.close()


def test_v08_scenario_f_refutation_is_a_result_and_prior_assertion_survives(tmp_path):
    engine=RuntimeEngine(tmp_path/"refutation.sqlite3")
    try:
        source_a=SourceRecord(id="lab-a",uri="https://lab-a.example/",provider="Lab A",independence_group="lab-a",source_role="primary")
        source_b=SourceRecord(id="lab-b",uri="https://lab-b.example/",provider="Lab B",independence_group="lab-b",source_role="primary")
        for item in (source_a,source_b): engine.store.put_node(item,"source")
        old=AssertionRecord(id="hypothesis-claim",subject="sample X",predicate="mass",object_value=10,unit="kg",domain="physics",provenance_ids=[source_a.id],epistemic_status="asserted_in_source")
        new=AssertionRecord(id="new-claim",subject="sample X",predicate="mass",object_value=12,unit="kg",domain="physics",provenance_ids=[source_b.id],epistemic_status="asserted_in_source")
        engine.store.put_node(old,"assertion"); engine.store.put_node(new,"assertion")
        comparison=engine.public_api.confront_sources([old.id,new.id])["comparisons"][0]
        assert comparison["classification"]=="CONTRADICTION_CANDIDATE"
        explore=start(engine,"Re-examine mass estimate",start_record_ids=[old.id,new.id])
        step=action(engine,"step",{"exploration_id":explore["id"],"operation":"confront_claims","direction":"cross_domain","query":"Independent evidence contradicts the prior estimate","input_ids":[old.id,new.id,comparison["relation_id"]],"output_ids":[comparison["relation_id"]],"source_ids":[source_a.id,source_b.id],"result_kind":"refutation_candidate"})
        assert step["outcome"]["classification"]=="refutation_candidate"
        assert step["outcome"]["contribution_types"]==["refutation_candidate"]
        assert engine.store.get_node(old.id)["object_value"]==10
        assert engine.store.get_relation(comparison["relation_id"])
    finally: engine.close()


def test_v08_scenario_g_human_orientation_pause_and_resume_preserves_history(tmp_path):
    engine=RuntimeEngine(tmp_path/"human-resume.sqlite3")
    try:
        explore=start(engine,"Resolve ambiguous model direction")
        pending=action(engine,"request_orientation",{"exploration_id":explore["id"],"question":"Choose the next valid path","options":["explore_reciprocal","seek_independent_source"],"basis_record_ids":[]})
        assert pending["exploration"]["status"]=="paused"
        review_id=pending["review_request"]["id"]
        answered=engine.public_api.respond_review(review_id,"seek_independent_source","Choose an independent evidence path")
        assert answered["status"]=="answered"
        resumed=action(engine,"resume",{"exploration_id":explore["id"],"review_id":review_id,"decision":"seek_independent_source","actor":"human"})
        assert resumed["exploration"]["status"]=="active"
        assert resumed["exploration"]["decision_log"][-1]["decision"]=="seek_independent_source"
        assert resumed["history_preserved"] is True
    finally: engine.close()


def test_v08_scenario_h_exploration_trace_resumes_after_runtime_restart(tmp_path):
    database=tmp_path/"restart.sqlite3"
    engine=RuntimeEngine(database)
    explore=start(engine,"Persist a restartable investigation",directions=["forward","reverse"])
    step=action(engine,"step",{"exploration_id":explore["id"],"operation":"inspect","direction":"reverse","query":"Inspect consequences","scale":"system"})
    step_id=step["step"]["id"]; exploration_id=explore["id"]
    stopped=action(engine,"stop",{"exploration_id":exploration_id,"status":"blocked","reason":"Awaiting an independent source"})
    assert stopped["exploration"]["stop_reason"]=="Awaiting an independent source"
    engine.close()
    reopened=RuntimeEngine(database)
    try:
        resumed=action(reopened,"resume",{"exploration_id":exploration_id,"orientation":"seek_independent_source"})
        assert resumed["exploration"]["status"]=="active"
        assert resumed["exploration"]["stop_reason"]=="Awaiting an independent source"
        trace=action(reopened,"trace",{"exploration_id":exploration_id})
        listed=action(reopened,"list",{"query":"restartable"})
        assert step_id in trace["trace"]["step_ids"]
        assert trace["exploration"]["status"]=="active"
        assert any(item["id"]==exploration_id for item in listed)
        assert len(trace["paths"])>=2
    finally: reopened.close()


def test_v08_declared_step_dependency_cycle_is_candidate_cognitive_circularity(tmp_path):
    engine=RuntimeEngine(tmp_path/"cognitive-cycle.sqlite3")
    try:
        explore=start(engine,"Check reasoning dependency cycle")
        left=action(engine,"step",{"exploration_id":explore["id"],"query":"left reasoning node"})["step"]
        right=action(engine,"step",{"exploration_id":explore["id"],"query":"right reasoning node"})["step"]
        declared=engine.public_api.exploration_action("dependencies",exploration_id=explore["id"],step_ids=[left["id"],right["id"]],dependencies={left["id"]:[right["id"]],right["id"]:[left["id"]]})
        assert declared["classification"]=="cognitive_circularity_candidate"
        result=action(engine,"analyze",{"exploration_id":explore["id"]})
        assert len(result["cognitive_dependency_cycles"])==1
        assert any(item["finding_type"]=="cognitive_dependency_cycle" for item in result["findings"])
        assert engine.store.list_nodes("exploration_revision",100)
    finally: engine.close()


def test_v08_optional_http_facade_routes_exploration_into_shared_runtime(tmp_path):
    import json,threading,urllib.request
    from worldgraph.http_api import create_server
    engine=RuntimeEngine(tmp_path/"exploration-http.sqlite3")
    server=create_server(engine,host="127.0.0.1",port=0,enabled=True)
    thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
    try:
        payload={"query":"Trace a HTTP-started investigation","mode":"explore","context":{"exploration_action":"start","payload":{"domain":"systems","directions":["forward","reverse"]}}}
        req=urllib.request.Request(f"http://127.0.0.1:{server.server_port}/v1/query",data=json.dumps(payload).encode(),headers={"Content-Type":"application/json"},method="POST")
        with urllib.request.urlopen(req,timeout=3) as response:
            result=json.load(response)
        assert result["journey"]["runtime"]=="central"
        assert result["journey"]["graph"]=="shared_sqlite"
        exploration=result["journey"]["result"]["exploration"]
        assert len(exploration["path_ids"])==2
        assert engine.store.get_node(exploration["id"])
    finally:
        server.shutdown(); server.server_close(); thread.join(timeout=3); engine.close()

