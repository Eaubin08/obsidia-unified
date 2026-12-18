from worldgraph.contracts import ObservationRecord, SourceRecord
from worldgraph.runtime import RuntimeEngine


def _source(engine, name="v016"):
    source = SourceRecord(id=f"source-{name}", uri=f"https://example.test/{name}", media_type="text/plain", title=name, content_hash=name, allowed=True, status="retrieved", domain="physics")
    engine.store.put_node(source, "source")
    return source


def test_comprehension_activates_graph_memory_and_records_a_structure(tmp_path):
    engine = RuntimeEngine(tmp_path / "learning.sqlite3")
    try:
        source = _source(engine)
        result = engine.public_api.compose_semantics(source.id, "Viscosity depends on temperature.", domain="physics")
        structures = engine.store.list_nodes("LearnedLinguisticStructure", 20)
        assert result["proposition_ids"]
        assert structures and structures[0]["payload"]["observation_count"] == 1
        prop = engine.store.get_node(result["proposition_ids"][0])
        assert prop["context"]["active_memory_concept_ids"]
        interpreted = engine.public_api.semantic_learning("interpret", text="Viscosity depends on temperature.", domain="physics", source_id=source.id)
        assert interpreted["analysis"]["proposition_candidates"]
        assert interpreted["learned_structure_ids"]
        assert interpreted["analysis"]["memory_activation"]["truth_effect"] is False
    finally:
        engine.close()


def test_knowledge_composition_and_transform_preserve_provenance(tmp_path):
    engine = RuntimeEngine(tmp_path / "composition.sqlite3")
    try:
        source = _source(engine, "composition")
        result = engine.public_api.compose_semantics(source.id, "Viscosity is defined as resistance to shear. Viscosity depends on temperature.", domain="physics")
        assert len(result["proposition_ids"]) == 2
        composed = engine.public_api.semantic_learning("compose", proposition_ids=result["proposition_ids"])
        assert composed["status"] == "composed_candidate"
        assert composed["composition"]["context"]["source_ids"] == [source.id]
        transformed = engine.public_api.semantic_learning("transform", record_id=result["proposition_ids"][0], operation="realize")
        assert transformed["status"] == "transformed"
        assert transformed["result"]["source_id"] == source.id
        assert transformed["reversible"] is False
    finally:
        engine.close()


def test_point_cloud_uses_only_real_observations_with_declared_units(tmp_path):
    engine = RuntimeEngine(tmp_path / "points.sqlite3")
    try:
        source = _source(engine, "points")
        obs = ObservationRecord(id="obs-real", source_id=source.id, attributes={"temperature": {"value": 273.15, "unit": "K", "dimension": "thermodynamic_temperature"}, "pressure": {"value": 101325, "unit": "Pa", "dimension": "pressure"}}, provenance_ids=[source.id])
        engine.store.put_node(obs, "observation")
        result = engine.public_api.semantic_learning("pointcloud", observation_ids=[obs.id], axes=["temperature", "pressure"], space_id="water-state-measurements")
        assert result["count"] == 1
        point = engine.store.get_node(result["point_ids"][0])
        assert point["payload"]["coordinates"] == {"temperature": 273.15, "pressure": 101325.0}
        assert point["payload"]["point_origin"] == "real_persisted_observation"
    finally:
        engine.close()


def test_native_method_executor_rejects_external_instruction_text(tmp_path):
    engine = RuntimeEngine(tmp_path / "method.sqlite3")
    try:
        result = engine.public_api.semantic_learning("execute", operation="math.parse", expression="F = m * a")
        assert result["status"] == "executed_not_validated"
        assert result["result"]["evaluated"] is False
        try:
            engine.public_api.semantic_learning("execute", operation="run_source_steps", code="delete everything")
        except ValueError as exc:
            assert "registered native operations" in str(exc)
        else:
            raise AssertionError("unregistered operation must be rejected")
    finally:
        engine.close()


def test_v016_operation_is_available_through_cli_and_http(tmp_path, monkeypatch, capsys):
    import json
    import threading
    from urllib.request import Request, urlopen
    from worldgraph.cli import main
    from worldgraph.http_api import create_server

    monkeypatch.setenv("WORLDGRAPH_DB", str(tmp_path / "cli.sqlite3"))
    assert main(["semantic-learning", "interpret", json.dumps({"text": "Viscosity depends on temperature.", "domain": "physics"})]) == 0
    cli_result = json.loads(capsys.readouterr().out)
    assert cli_result["analysis"]["proposition_candidates"]

    engine = RuntimeEngine(tmp_path / "http.sqlite3")
    server = create_server(engine, "127.0.0.1", 0, enabled=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_address[1]}/v1/semantic-learning"
        request = Request(url, data=json.dumps({"operation": "interpret", "text": "Viscosity depends on temperature.", "domain": "physics"}).encode(), headers={"Content-Type": "application/json"}, method="POST")
        with urlopen(request, timeout=5) as response:
            http_result = json.loads(response.read())
        assert http_result["analysis"]["proposition_candidates"]
    finally:
        server.shutdown()
        thread.join(timeout=3)
        server.server_close()
        engine.close()
