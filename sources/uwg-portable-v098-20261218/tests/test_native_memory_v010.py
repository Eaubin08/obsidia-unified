"""Synthetic integration coverage for V0.10 native-memory operations."""
from worldgraph.runtime import RuntimeEngine

def open_engine(tmp_path, name="memory.sqlite3"):
    return RuntimeEngine(tmp_path/name)

def test_typed_records_share_graph_and_link_world_concepts(tmp_path):
    e=open_engine(tmp_path)
    try:
        concept=e.public_api.native_memory("record",category="representation",label="water concept",context={"questioning_dimensions":["Objectif"]},payload={"dimension":"concept"})
        method=e.public_api.native_memory("record",category="method_memory",label="measurement method",referenced_ids=[concept["id"]],payload={"procedure_status":"documented_not_executable","conditions":["calibrated sensor"]})
        assert e.store.node_kind(concept["id"])=="MemoryRepresentation"
        assert e.store.node_kind(method["id"])=="MethodMemoryRecord"
        assert any(x["predicate"]=="NATIVE_MEMORY_REFERENCES" for x in e.store.traverse(method["id"]))
        assert any(x["predicate"]=="EXAMINED_UNDER_OPTIONAL_DIMENSION" for x in e.store.traverse(concept["id"]))
    finally: e.close()

def test_multiscale_history_and_reactivation_are_append_only(tmp_path):
    e=open_engine(tmp_path)
    try:
        local=e.public_api.native_memory("record",category="fractal_level",label="local",payload={"scale":"local"})
        global_=e.public_api.native_memory("record",category="fractal_level",label="system",referenced_ids=[local["id"]],payload={"scale":"system","retained_ids":[local["id"]],"aggregated_ids":[],"lost_ids":[]})
        structure=e.public_api.native_memory("record",category="fractal",label="multi-scale",referenced_ids=[local["id"],global_["id"]],payload={"non_equivalence_assumed":True})
        structure2=e.public_api.native_memory("record",category="fractal",label="alternate multi-scale",referenced_ids=[local["id"],global_["id"]],payload={"non_equivalence_assumed":True})
        comparison=e.public_api.native_memory("compare_fractal",left_id=structure["id"],right_id=structure2["id"])
        revision=e.public_api.native_memory("reactivate",id=structure["id"],reason="restore prior representation")
        assert e.store.get_node(structure["id"]) is not None
        assert e.store.revisions(structure["id"])[0]["reason"]=="restore prior representation"
        assert revision["revision_of"]==structure["id"]
        assert comparison["equivalence_claimed"] is False and comparison["structural_overlap"]==1
    finally: e.close()

def test_point_cloud_named_axes_projection_and_distance(tmp_path):
    e=open_engine(tmp_path)
    try:
        a=e.public_api.native_memory("record",category="point",label="a",payload={"space_id":"lab-mm","dimensions":{"x":{"unit":"mm"},"y":{"unit":"mm"}},"coordinates":{"x":0,"y":0}})
        b=e.public_api.native_memory("record",category="point",label="b",payload={"space_id":"lab-mm","dimensions":{"x":{"unit":"mm"},"y":{"unit":"mm"}},"coordinates":{"x":3,"y":4}})
        p=e.public_api.native_memory("project",point_ids=[a["id"],b["id"]],axes=["x","y"])
        near=e.public_api.native_memory("neighbors",point_id=a["id"],axes=["x","y"])
        groups=e.public_api.native_memory("clusters",axes=["x","y"],radius=5)
        assert p["kind"]=="PointCloudProjection" and near[0]["distance"]==5
        assert near[0]["is_semantic_evidence"] is False
        assert groups["semantic_claim"] is False and any(g["size"]==2 for g in groups["groups"])
        with __import__("pytest").raises(ValueError):
            e.public_api.native_memory("project",point_ids=[a["id"]],axes=["x"],metric="cosine")
        with __import__("pytest").raises(ValueError):
            e.public_api.native_memory("record",category="point",label="bad",payload={"space_id":"other","coordinates":{"x":1},"dimensions":{"y":{"unit":"s"}}})
    finally: e.close()

def test_points_in_incompatible_spaces_are_not_compared(tmp_path):
    e=open_engine(tmp_path)
    try:
        a=e.public_api.native_memory("record",category="point",label="a",payload={"space_id":"A","dimensions":{"x":{"unit":"m"}},"coordinates":{"x":1}})
        e.public_api.native_memory("record",category="point",label="b",payload={"space_id":"B","dimensions":{"x":{"unit":"m"}},"coordinates":{"x":1}})
        assert e.public_api.native_memory("neighbors",point_id=a["id"],axes=["x"])==[]
    finally: e.close()

def test_symbols_keep_contextual_interpretations_separate_and_ars_ard_distinct(tmp_path):
    e=open_engine(tmp_path)
    try:
        symbol=e.public_api.native_memory("record",category="symbol",label="water sign",payload={"form":"水","readings":["shuǐ"],"domain":"Chinese writing"})
        i1=e.public_api.native_memory("record",category="symbol_interpretation",label="literal water",referenced_ids=[symbol["id"]],context={"domain":"language"},payload={"meaning":"water","status":"candidate"})
        i2=e.public_api.native_memory("record",category="symbol_interpretation",label="contextual use",referenced_ids=[symbol["id"]],context={"domain":"context-B"},payload={"meaning":"contextual interpretation","status":"candidate"})
        ars=e.public_api.native_memory("record",category="ars",label="ARS layer",referenced_ids=[i1["id"],i2["id"]],payload={"responsibility":"symbolic structure"})
        ard=e.public_api.native_memory("record",category="ard",label="ARD state",referenced_ids=[i2["id"]],payload={"responsibility":"contextual evolution"})
        assert ars["kind"]=="ARSRepresentation" and ard["kind"]=="ARDState"
        assert i1["id"]!=i2["id"]
    finally: e.close()

def test_continuum_transition_preserves_previous_context(tmp_path):
    e=open_engine(tmp_path)
    try:
        first=e.public_api.native_memory("record",category="continuum_context",label="initial",payload={"step":1})
        moved=e.public_api.native_memory("continuum_transition",from_context_id=first["id"],label="next",reason="new observation",state={"step":2})
        assert e.store.get_node(first["id"])["payload"]["step"]==1
        assert moved["transition"]["payload"]["from_id"]==first["id"]
    finally: e.close()

def test_human_branch_and_collective_signals_only_affect_preference(tmp_path):
    e=open_engine(tmp_path)
    try:
        target=e.public_api.native_memory("record",category="path_memory",label="historical source route",payload={"domain":"physics","result":"useful"})
        branch=e.public_api.native_memory("record",category="branch",label="human introduced angle",referenced_ids=[target["id"]],context={"introduced_by":"human"},payload={"status":"candidate","angle":"alternative representation"})
        signal=e.public_api.native_memory("signal",label="trail",referenced_ids=[target["id"]],weight=2.0,context={"domain":"physics"})
        ranked=e.public_api.native_memory("signal_rank",domain="physics")
        assert branch["kind"]=="CognitiveBranch"
        assert signal["payload"]["truth_effect"] is False
        assert ranked["ranked"][0]["record_id"]==target["id"] and not ranked["truth_effect"]
    finally: e.close()

def test_native_memory_survives_restart_and_revision_history(tmp_path):
    e=open_engine(tmp_path)
    saved=e.public_api.native_memory("record",category="representation",label="durable concept",payload={"value":7})
    e.public_api.native_memory("record",category="representation",label="revised concept",revision_of=saved["id"],revision_reason="new evidence",payload={"value":8})
    e.close()
    e=open_engine(tmp_path)
    try:
        assert e.public_api.native_memory("get",id=saved["id"])["label"]=="durable concept"
        assert e.store.revisions(saved["id"])[0]["reason"]=="new evidence"
        assert "native_memory.record" in {d["name"] for d in e.registry.descriptors()}
    finally: e.close()

def test_temporary_retention_is_an_explicit_record_not_silent_deletion(tmp_path):
    e=open_engine(tmp_path)
    try:
        src=e.public_api.native_memory("record",category="representation",label="temporary observation",payload={"raw_content_retained":False})
        decision=e.public_api.native_memory("record",category="retention",label="retain references only",referenced_ids=[src["id"]],payload={"class":"temporary","decision":"discard_raw_keep_representation","reversible":True})
        assert e.store.get_node(src["id"]) is not None
        assert decision["kind"]=="MemoryRetentionDecision"
    finally: e.close()

def test_native_memory_cli_and_optional_http_route(tmp_path, capsys):
    import json, threading, urllib.request
    from worldgraph.cli import main
    from worldgraph.http_api import create_server
    e=open_engine(tmp_path)
    server=None
    try:
        assert main(["native-memory","record",json.dumps({"category":"representation","label":"cli record","payload":{"synthetic":True}})])==0
        cli_result=json.loads(capsys.readouterr().out)
        assert cli_result["kind"]=="MemoryRepresentation"
        server=create_server(e,"127.0.0.1",0,enabled=True)
        worker=threading.Thread(target=server.serve_forever,daemon=True); worker.start()
        body=json.dumps({"operation":"record","category":"branch","label":"http branch","payload":{"status":"candidate"}}).encode()
        req=urllib.request.Request(f"http://127.0.0.1:{server.server_port}/v1/native-memory",data=body,headers={"Content-Type":"application/json"},method="POST")
        with urllib.request.urlopen(req,timeout=3) as response: result=json.loads(response.read())
        assert result["kind"]=="CognitiveBranch"
    finally:
        if server: server.shutdown(); server.server_close()
        e.close()
