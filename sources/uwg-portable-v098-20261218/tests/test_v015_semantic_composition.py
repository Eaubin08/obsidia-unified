from worldgraph.contracts import SourceRecord
from worldgraph.runtime import RuntimeEngine


def _source(engine, name="semantics"):
    source=SourceRecord(id=f"source-{name}",uri=f"https://example.test/{name}",media_type="text/plain",title=name,content_hash=name,allowed=True,status="retrieved",domain="physics")
    engine.store.put_node(source,"source")
    return source


def test_french_definition_composes_a_proposition_and_reconstructs_summary(tmp_path):
    engine=RuntimeEngine(tmp_path/"semantic.sqlite3")
    try:
        source=_source(engine)
        text="La viscosité caractérise la résistance d'un fluide à la déformation par cisaillement."
        result=engine.public_api.compose_semantics(source.id,text,domain="physics")
        assert result["status"]=="composed"
        prop=engine.store.get_node(result["proposition_ids"][0])
        assert prop["subject"].casefold().startswith("la viscosité")
        assert prop["predicate"]=="characterizes"
        assert "cisaillement" in prop["object_value"].casefold()
        assert "caractérise" in result["summary_content"]
        assert result["summary"]["context"]["not_deep_understanding"] is True
        assert engine.public_api.realize_proposition(prop["id"])["text"] in result["summary_content"]
        assert prop["source_sentence_sha256"] and not prop["context"].get("source_sentence")
    finally:
        engine.close()


def test_unknown_sentences_remain_unresolved_and_scope_is_not_overstated(tmp_path):
    engine=RuntimeEngine(tmp_path/"scope.sqlite3")
    try:
        source=_source(engine,"scope")
        result=engine.public_api.compose_semantics(source.id,"All fluids studied do not exhibit this behavior.",domain="physics")
        assert result["status"]=="composed"
        prop=engine.store.get_node(result["proposition_ids"][0])
        assert prop["polarity"]=="unknown"
        assert prop["parse_status"]=="unresolved_scope"
        assert "scope" in result["summary_content"].casefold()
        expanded=engine.public_api.analyze_language("The blue object probably remembers the river.","unknown")
        # V0.18 adds a source-attributed syntax candidate from dependency
        # analysis. This does not promote the interpretation to verified
        # knowledge; the former empty-list expectation encoded V0.15 parser
        # coverage and would suppress the newly connected parser output.
        assert len(expanded["proposition_candidates"]) == 1
        candidate=expanded["proposition_candidates"][0]
        assert candidate["relation_type"] == "syntactic_predicate_candidate"
        assert candidate["parse_status"] == "candidate"
        assert candidate["modality"] == "possible"
        assert candidate["epistemic_status"] == "asserted_in_source"
        assert not candidate.get("context", {}).get("verified_fact", False)
    finally:
        engine.close()


def test_equations_and_numbered_methods_are_structured_but_not_executable(tmp_path):
    engine=RuntimeEngine(tmp_path/"math-method.sqlite3")
    try:
        source=_source(engine,"math")
        result=engine.public_api.compose_semantics(source.id,"Newton's model uses F = m * a.\n1. Measure the input mass.\n2. Calculate the resulting force.",domain="physics")
        assert result["equation_ids"]
        equation=engine.store.get_node(result["equation_ids"][0])
        assert equation["syntax_tree"]["type"]=="equation"
        assert equation["context"]["symbolic_execution"] is False
        assert result["method_ids"]
        method=engine.store.get_node(result["method_ids"][0])
        assert method["method_status"]=="METHOD_STRUCTURED"
        assert method["executable"] is False
    finally:
        engine.close()


def test_etymology_is_only_a_source_attributed_candidate(tmp_path):
    engine=RuntimeEngine(tmp_path/"etymology.sqlite3")
    try:
        source=_source(engine,"etymology")
        result=engine.public_api.compose_semantics(source.id,"The word viscosity derives from a documented historical root.",domain="linguistics")
        assert result["etymology_ids"]
        record=engine.store.get_node(result["etymology_ids"][0])
        assert record["term"]=="viscosity"
        assert record["etymology_status"]=="proposed"
        assert record["context"]["linguistic_parentage_verified"] is False
    finally:
        engine.close()


def test_canonical_comprehension_retains_lexical_and_semantic_views(tmp_path):
    engine=RuntimeEngine(tmp_path/"comprehend.sqlite3")
    try:
        source=_source(engine,"canonical")
        result=engine.public_api.comprehend_source(source.id,"Viscosity characterizes resistance to flow. Pressure depends on force.",domain="physics")
        assert result["summary_id"]
        assert result["semantic_summary_id"]
        assert engine.store.node_kind(result["summary_id"])=="knowledge_summary"
        assert engine.store.node_kind(result["semantic_summary_id"])=="knowledge_summary"
        assert result["semantic_proposition_ids"]
        assert any(item["summary"]["id"]==result["semantic_summary_id"] for item in engine.public_api.retrieve_summaries("viscosity")["items"])
    finally:
        engine.close()


def test_semantic_analysis_is_available_through_cli_and_loopback_http(tmp_path,monkeypatch,capsys):
    import json
    import threading
    from urllib.request import Request, urlopen
    from worldgraph.cli import main
    from worldgraph.http_api import create_server

    monkeypatch.setenv("WORLDGRAPH_DB",str(tmp_path/"interfaces.sqlite3"))
    assert main(["semantics","analyze",json.dumps({"text":"Viscosity depends on temperature.","domain":"physics"})])==0
    cli=json.loads(capsys.readouterr().out)
    assert cli["proposition_candidates"]

    engine=RuntimeEngine(tmp_path/"http.sqlite3")
    server=create_server(engine,"127.0.0.1",0,enabled=True)
    thread=threading.Thread(target=server.serve_forever,daemon=True); thread.start()
    try:
        address=f"http://127.0.0.1:{server.server_address[1]}/v1/semantics/analyze"
        request=Request(address,data=json.dumps({"text":"La viscosité caractérise la résistance au cisaillement.","domain":"physics"}).encode(),headers={"Content-Type":"application/json"},method="POST")
        with urlopen(request,timeout=5) as response: http=json.loads(response.read())
        assert http["proposition_candidates"]
    finally:
        server.shutdown(); thread.join(timeout=3); server.server_close(); engine.close()
