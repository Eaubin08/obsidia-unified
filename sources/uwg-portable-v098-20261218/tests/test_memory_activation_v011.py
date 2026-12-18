"""V0.11 cross-memory activation integration scenarios (synthetic unless noted)."""
from worldgraph.contracts import ConceptRecord, EntityRecord, KnowledgeRecord, MethodRecord, RelationRecord, SourceRecord, WorldGraphRequest
from worldgraph.runtime import RuntimeEngine

def graph(tmp_path):
    return RuntimeEngine(tmp_path/"v011.sqlite3")

def save(engine, record, kind):
    engine.store.put_node(record,kind)
    return record

def test_a_single_request_activates_multiple_memories_and_records_trace(tmp_path):
    e=graph(tmp_path)
    try:
        concept=save(e,ConceptRecord(label="orbital mechanics",definition="motion of bodies in orbit",domain="physics"),"concept")
        e.public_api.native_memory("record",category="fractal",label="planetary scale",referenced_ids=[concept.id],payload={"scale":"system"})
        e.public_api.native_memory("record",category="method_memory",label="orbit observation method",referenced_ids=[concept.id],payload={"conditions":["time series"],"executable":False})
        response=e.handle(WorldGraphRequest(query="orbital mechanics bodies",mode="activate_memory",context={"domain":"physics","memory_activation":{"concept_ids":[concept.id],"persist":True}}))
        activation=response.journey["memory_activation"]
        kinds=set(activation["retrieval"]["metrics"]["memory_types_consulted"])
        assert response.status=="ok" and {"conceptual","fractal","method"}<=kinds
        assert activation["activation_id"] and activation["exploration_id"] and activation["trace"]
        assert e.store.node_kind(activation["activation_id"])=="NativeMemoryActivationRecord"
        assert e.store.list_nodes("exploration_step",20)
    finally: e.close()

def test_b_concept_query_returns_related_properties_and_methods_from_reverse_entry(tmp_path):
    e=graph(tmp_path)
    try:
        concept=save(e,ConceptRecord(label="thermal expansion",definition="change in size under temperature change",domain="physics"),"concept")
        method=save(e,MethodRecord(label="measure length at two temperatures",steps=["measure","heat","remeasure"],domain="laboratory physics"),"method")
        e.public_api.native_memory("record",category="method_memory",label="thermal measurement experience",referenced_ids=[concept.id,method.id],payload={"conditions":["same specimen"]})
        result=e.public_api.memory_activation_action("method_retrieve",question="thermal expansion measure length",concept_ids=[concept.id],persist=False)
        assert {concept.id,method.id} <= {item["id"] for item in result["records"]}
        assert result["metrics"]["records_retrieved"]>=2
    finally: e.close()

def test_c_multiscale_traversal_returns_parent_structure_and_local_element(tmp_path):
    e=graph(tmp_path)
    try:
        local=save(e,EntityRecord(label="local component of a watershed",entity_type="landform",domain="ecology"),"entity")
        level=e.public_api.native_memory("record",category="fractal_level",label="watershed scale",referenced_ids=[local.id],payload={"scale":"regional"})
        structure=e.public_api.native_memory("record",category="fractal",label="watershed system structure",referenced_ids=[local.id,level["id"]],payload={"scale":"system"})
        result=e.public_api.memory_activation_action("fractal_traverse",question="watershed system structure",start_record_id=local.id,graph_depth=3)
        ids={item["id"] for item in result["records"]}
        assert local.id in ids and level["id"] in ids and structure["id"] in ids
    finally: e.close()

def test_d_pointcloud_activation_keeps_geometry_separate_from_semantics(tmp_path):
    e=graph(tmp_path)
    try:
        a=e.public_api.native_memory("record",category="point",label="specimen A",payload={"space_id":"lab-mm","dimensions":{"x":{"unit":"mm"}},"coordinates":{"x":0}})
        b=e.public_api.native_memory("record",category="point",label="specimen B",payload={"space_id":"lab-mm","dimensions":{"x":{"unit":"mm"}},"coordinates":{"x":2}})
        result=e.public_api.memory_activation_action("pointcloud_query",question="specimen position",point_id=a["id"],axes=["x"])
        assert result["geometric_neighbors"][0]["point_id"]==b["id"]
        assert result["geometric_neighbors"][0]["is_semantic_evidence"] is False
    finally: e.close()

def test_e_symbol_ambiguity_and_ars_ard_are_retrieved_together(tmp_path):
    e=graph(tmp_path)
    try:
        symbol=e.public_api.native_memory("record",category="symbol",label="contextual mark",payload={"form":"◇","variants":["diamond mark"]})
        i1=e.public_api.native_memory("record",category="symbol_interpretation",label="navigation symbol",referenced_ids=[symbol["id"]],context={"domain":"mapping"},payload={"meaning":"junction"})
        i2=e.public_api.native_memory("record",category="symbol_interpretation",label="mathematical symbol",referenced_ids=[symbol["id"]],context={"domain":"mathematics"},payload={"meaning":"candidate operator"})
        ars=e.public_api.native_memory("record",category="ars",label="symbol structure",referenced_ids=[symbol["id"],i1["id"],i2["id"]])
        ard=e.public_api.native_memory("record",category="ard",label="context evolution",referenced_ids=[i2["id"]])
        result=e.public_api.memory_activation_action("symbolic_query",question="contextual mark diamond",start_record_ids=[symbol["id"]])
        ids={x["id"] for x in result["records"]}
        assert {symbol["id"],i1["id"],i2["id"],ars["id"],ard["id"]}<=ids
        contexts={x["id"]:x["record"].get("context",{}) for x in result["records"]}
        assert contexts[i1["id"]]["domain"]!=contexts[i2["id"]]["domain"]
    finally: e.close()

def test_f_continuum_reactivation_retrieves_without_replaying_actions(tmp_path):
    e=graph(tmp_path)
    try:
        prior=e.public_api.native_memory("record",category="continuum_context",label="calibration context",context={"domain":"physics","instrument":"sensor-A"},payload={"prior_decision":"measure baseline"})
        result=e.public_api.memory_activation_action("context_reactivate",question="calibration context",start_record_ids=[prior["id"]],context={"domain":"physics"})
        assessment=next(x["reactivation_assessment"] for x in result["records"] if x["id"]==prior["id"])
        assert assessment["retrieved_only"] and not assessment["actions_replayed"]
    finally: e.close()

def test_g_method_retrieval_and_transfer_remain_candidate(tmp_path):
    e=graph(tmp_path)
    try:
        method=save(e,MethodRecord(label="compare two time series",steps=["align time","compare change"],domain="physics",preconditions=["shared interval"]), "method")
        e.public_api.native_memory("record",category="method_memory",label="time-series use history",referenced_ids=[method.id],payload={"conditions":["same sampling basis"],"result":"candidate"})
        result=e.public_api.memory_activation_action("method_retrieve",question="compare time series",domain="physics")
        assert any(x["id"]==method.id for x in result["records"])
        transfer=e.registry.invoke("methods.select_transfer",e.public_api._context("v011-method-transfer"),{"query":"compare time series","target_context":{"domain":"biology","conditions":["shared interval"]},"limit":5})
        assert transfer["automatic_transfer"] is False
        assert transfer["status"] in {"INSUFFICIENT_EVIDENCE","TRANSFER_PARTIALLY_COMPATIBLE","TRANSFER_INCOMPATIBLE"}
    finally: e.close()

def test_h_prior_path_retrieval_reports_outcome_without_assuming_freshness(tmp_path):
    e=graph(tmp_path)
    try:
        route=e.public_api.native_memory("record",category="path_memory",label="open physics catalog access",payload={"domain":"physics","outcome":"useful","checked_at":"2026-01-01","conditions":["public access"]})
        result=e.public_api.memory_activation_action("path_retrieve",question="physics catalog access",domain="physics")
        item=next(x for x in result["records"] if x["id"]==route["id"])
        assert item["record"]["payload"]["checked_at"]=="2026-01-01"
    finally: e.close()

def test_i_shared_anchor_reports_context_divergence_without_merge(tmp_path):
    e=graph(tmp_path)
    try:
        anchor=save(e,KnowledgeRecord(label="river flow observation",domain="hydrology",content="observation anchor"),"knowledge")
        left=e.public_api.native_memory("record",category="representation",label="river flow representation",referenced_ids=[anchor.id],context={"period":"spring"},payload={"value":"high"})
        right=e.public_api.native_memory("record",category="fractal",label="river flow system representation",referenced_ids=[anchor.id],context={"period":"summer"},payload={"value":"low"})
        retrieved=e.public_api.memory_activation_action("cross_retrieve",question="river flow representation",start_record_ids=[anchor.id],graph_depth=2)
        comparison=e.public_api.memory_activation_action("reason",retrieval=retrieved)
        pair=next(f for f in comparison["findings"] if {f.get("left_id"),f.get("right_id")}=={left["id"],right["id"]})
        assert {pair["context_differences"]["period"]["left"],pair["context_differences"]["period"]["right"]}=={"spring","summer"}
        assert pair["automatic_merge"] is False
    finally: e.close()

def test_j_revision_history_is_included_in_activation_and_not_erased(tmp_path):
    e=graph(tmp_path)
    try:
        prior=e.public_api.native_memory("record",category="representation",label="seasonal flow rate",payload={"value":3})
        revised=e.public_api.native_memory("record",category="representation",label="seasonal flow rate updated",revision_of=prior["id"],revision_reason="new observation",payload={"value":4})
        result=e.public_api.memory_activation_action("cross_retrieve",question="seasonal flow rate",start_record_ids=[prior["id"],revised["id"]])
        old=next(x for x in result["records"] if x["id"]==prior["id"])
        assert old["revisions"] and e.store.get_node(prior["id"])["payload"]["value"]==3
    finally: e.close()

def test_k_shared_source_origin_is_not_counted_as_independent_corroboration(tmp_path):
    e=graph(tmp_path)
    try:
        root=SourceRecord(uri="fixture://primary",title="Primary source",allowed=True,source_role="primary",metadata={"lineage_complete":True})
        first=SourceRecord(uri="fixture://copy-a",title="Derivative A",allowed=True,source_role="secondary",parent_source_ids=[root.id])
        second=SourceRecord(uri="fixture://copy-b",title="Derivative B",allowed=True,source_role="secondary",parent_source_ids=[root.id])
        for source in (root,first,second): e.store.put_node(source,"source")
        a=e.public_api.native_memory("record",category="representation",label="shared source statement",provenance_ids=[first.id],payload={"statement":"candidate"})
        b=e.public_api.native_memory("record",category="symbol_interpretation",label="shared source statement contextual",provenance_ids=[second.id],payload={"statement":"candidate"})
        retrieval=e.public_api.memory_activation_action("cross_retrieve",question="shared source statement",start_record_ids=[a["id"],b["id"]])
        result=e.public_api.memory_activation_action("reason",retrieval=retrieval)
        assert result["metrics"]["shared_root_source_count"]==1
        assert result["metrics"]["independent_corroboration"]=="unverified"
        assert any(f["type"]=="shared_documentary_origin" for f in result["findings"])
    finally: e.close()

def test_l_activation_records_and_trajectories_survive_restart(tmp_path):
    e=graph(tmp_path)
    item=e.public_api.native_memory("record",category="representation",label="restart orbital concept",payload={"value":"stored"})
    first=e.handle(WorldGraphRequest(query="restart orbital concept",mode="activate_memory",context={"memory_activation":{"start_record_ids":[item["id"]]}}))
    activation_id=first.journey["memory_activation"]["activation_id"]
    exploration_id=first.journey["memory_activation"]["exploration_id"]
    e.close()
    e=graph(tmp_path)
    try:
        assert e.store.get_node(activation_id) is not None
        assert e.store.get_node(exploration_id) is not None
        resumed=e.public_api.cross_memory_retrieve(question="restart orbital concept",prior_exploration_ids=[exploration_id])
        assert any(row["id"]==item["id"] for row in resumed["records"])
        assert e.store.list_nodes("memory_activation_trace",20)
    finally: e.close()

def test_canonical_python_and_cli_entrypoints_use_the_same_activation_runtime(tmp_path, monkeypatch, capsys):
    import json
    from worldgraph.cli import main
    db=tmp_path/"canonical.sqlite3"
    monkeypatch.setenv("WORLDGRAPH_DB",str(db))
    e=RuntimeEngine(db)
    item=e.public_api.native_memory("record",category="representation",label="canonical activation target")
    response=e.public_api.activate_memory(WorldGraphRequest(query="canonical activation target",mode="activate_memory",context={"memory_activation":{"start_record_ids":[item["id"]],"persist":False}}))
    assert response.status=="ok"
    e.close()
    assert main(["ask","canonical activation target","--mode","activate_memory","--context-json",json.dumps({"memory_activation":{"persist":False}})])==0
    cli=json.loads(capsys.readouterr().out)
    assert cli["status"]=="ok" and cli["journey"]["memory_activation"]["retrieval"]["metrics"]["external_acquisition_performed"] is False

def test_activation_refuses_implicit_external_acquisition(tmp_path):
    e=graph(tmp_path)
    try:
        response=e.handle(WorldGraphRequest(query="must not fetch this URL",mode="activate_memory",source_urls=["https://example.invalid/"],context={"memory_activation":{"persist":False}}))
        assert response.status=="error"
        assert "never acquires sources implicitly" in response.answer
    finally: e.close()

def test_optional_http_activation_routes_to_canonical_runtime(tmp_path):
    import json, threading, urllib.request
    from worldgraph.http_api import create_server
    e=graph(tmp_path)
    server=None
    try:
        item=e.public_api.native_memory("record",category="representation",label="loopback activation target")
        server=create_server(e,"127.0.0.1",0,enabled=True)
        worker=threading.Thread(target=server.serve_forever,daemon=True); worker.start()
        body=json.dumps({"question":"loopback activation target","memory_activation":{"start_record_ids":[item["id"]],"persist":False}}).encode()
        request=urllib.request.Request(f"http://127.0.0.1:{server.server_port}/v1/memory/activate",data=body,headers={"Content-Type":"application/json"},method="POST")
        with urllib.request.urlopen(request,timeout=3) as response: result=json.loads(response.read())
        assert result["status"]=="ok"
        assert result["journey"]["memory_activation"]["retrieval"]["metrics"]["records_retrieved"]>=1
    finally:
        if server: server.shutdown(); server.server_close()
        e.close()
