from worldgraph import RuntimeEngine
from worldgraph.contracts import ConceptRecord, RelationRecord, stable_identifier


def test_original_fifteen_questions_are_optional_and_exact():
    engine=RuntimeEngine(":memory:")
    try:
        rows=engine.public_api.doctrinal_dimensions()
        assert len(rows)==15
        assert [(x["name"],x["question"]) for x in rows][0]==("Objectif","Quelle finalité cherche-t-on réellement ?")
        assert rows[-1]["name"]=="Vérification"
        assert all(not row["mandatory"] for row in rows)
    finally: engine.close()


def test_doctrine_catalog_is_persisted_in_shared_graph_with_limits(tmp_path):
    db=tmp_path/"graph.sqlite3"
    engine=RuntimeEngine(db)
    try:
        result=engine.public_api.load_doctrine_catalog()
        assert result["methods"]==15 and result["dimensions"] and result["records_share_canonical_graph"]
        selected=engine.public_api.doctrinal_methods(query="balance exponentielle",limit=5)
        assert any("Balance exponentielle" in item["label"] for item in selected)
        assert "pas un algorithme général complet" in next(item for item in selected if "Balance exponentielle" in item["label"])["limitations"][0]
        catalog=engine.store.list_nodes("method",100)
        exponential=next(item for item in catalog if item["label"]=="Balance exponentielle")
        reversible=next(item for item in catalog if item["label"]=="Balance mathématique réversible")
        assert exponential["id"]!=reversible["id"]
    finally: engine.close()
    engine=RuntimeEngine(db)
    try:
        assert any("Anti-Ouroboros V1" in item["label"] for item in engine.public_api.retrieve_methods("Anti-Ouroboros",limit=50))
    finally: engine.close()


def test_open_paths_persists_relation_derived_branches_without_conceptual_cap(tmp_path):
    engine=RuntimeEngine(tmp_path/"graph.sqlite3")
    try:
        a=ConceptRecord(id="concept-a",label="A",definition="node A")
        b=ConceptRecord(id="concept-b",label="B",definition="node B")
        c=ConceptRecord(id="concept-c",label="C",definition="node C")
        for item in (a,b,c): engine.store.put_node(item,"concept")
        engine.store.put_edge(RelationRecord(id="edge-ab",subject_id=a.id,object_id=b.id,predicate="RELATES_TO",epistemic_status="candidate"))
        engine.store.put_edge(RelationRecord(id="edge-ac",subject_id=a.id,object_id=c.id,predicate="HAS_PART",epistemic_status="candidate"))
        exploration=engine.public_api.start_exploration("Explore A",start_record_ids=[a.id])['exploration']
        result=engine.public_api.open_exploration_paths(exploration["id"],start_record_ids=[a.id],directions=["forward"],operation_budget=100,max_depth=2)
        assert result["branch_count"]==2 and result["conceptual_branch_limit"] is None
        assert len(engine.public_api.exploration_action("trace",exploration_id=exploration["id"])["steps"])==2
    finally: engine.close()


def test_v09_doctrine_routes_use_the_existing_optional_http_facade(tmp_path):
    import json,threading,urllib.request
    from worldgraph.http_api import create_server
    engine=RuntimeEngine(tmp_path/"http.sqlite3")
    server=create_server(engine,host="127.0.0.1",port=0,enabled=True)
    thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{server.server_port}/v1/doctrine/dimensions",timeout=3) as response:
            rows=json.load(response)
        assert len(rows)==15 and rows[0]["question"]=="Quelle finalité cherche-t-on réellement ?"
        payload=json.dumps({"query":"balance exponentielle","limit":2}).encode()
        req=urllib.request.Request(f"http://127.0.0.1:{server.server_port}/v1/doctrine/methods",data=payload,headers={"Content-Type":"application/json"},method="POST")
        with urllib.request.urlopen(req,timeout=3) as response:
            methods=json.load(response)
        assert methods and "Balance exponentielle" in methods[0]["label"]
    finally:
        server.shutdown(); server.server_close(); thread.join(timeout=3); engine.close()


def test_v09_open_paths_survive_runtime_restart(tmp_path):
    db=tmp_path/"restart.sqlite3"
    engine=RuntimeEngine(db)
    a=ConceptRecord(id="restart-a",label="A",definition="restart node A")
    b=ConceptRecord(id="restart-b",label="B",definition="restart node B")
    engine.store.put_node(a,"concept"); engine.store.put_node(b,"concept")
    engine.store.put_edge(RelationRecord(id="restart-edge",subject_id=a.id,object_id=b.id,predicate="RELATES_TO"))
    exploration=engine.public_api.start_exploration("Restart open paths",start_record_ids=[a.id])["exploration"]
    opened=engine.public_api.open_exploration_paths(exploration["id"],start_record_ids=[a.id],directions=["forward"],operation_budget=8,max_depth=1)
    assert opened["branch_count"]==1
    exploration_id=exploration["id"]
    engine.close()
    engine=RuntimeEngine(db)
    try:
        recovered=engine.public_api.exploration_action("trace",exploration_id=exploration_id)
        assert len(recovered["steps"])==1
        assert recovered["steps"][0]["relation_ids"]==["restart-edge"]
        assert len(recovered["paths"])>=2
    finally: engine.close()
