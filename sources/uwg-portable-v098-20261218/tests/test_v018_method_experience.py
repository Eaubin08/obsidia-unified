from worldgraph.runtime import RuntimeContext, RuntimeEngine


def test_method_execute_records_reusable_experience_and_selection(tmp_path):
    engine = RuntimeEngine(tmp_path / "method-v018.sqlite3")
    try:
        ctx = RuntimeContext(engine.store, "v018-method-test")
        execution = engine.registry.invoke("method.execute", ctx, {"operation": "math.simplify", "expression": "x + x"})
        assert execution["status"] == "executed_and_result_checked"
        experiences = engine.store.list_nodes("method_experience", 20)
        assert len(experiences) == 1
        assert experiences[0]["payload"]["operation"] == "math.simplify"
        selected = engine.registry.invoke("method.select", ctx, {"query": "simplify expression", "required_inputs": ["expression"]})
        assert selected["candidates"][0]["operation"] == "math.simplify"
        assert selected["candidates"][0]["prior_experiences"] == 1
        assert selected["execution_performed"] is False
    finally:
        engine.close()


def test_method_composition_uses_only_allowlisted_operations(tmp_path):
    engine = RuntimeEngine(tmp_path / "method-plan-v018.sqlite3")
    try:
        ctx = RuntimeContext(engine.store, "v018-plan-test")
        plan = engine.registry.invoke("method.compose", ctx, {
            "steps": [
                {"operation": "math.simplify", "inputs": {"expression": "x + x"}},
                {"operation": "math.differentiate", "inputs": {"expression": "$previous_result.result", "variable": "x"}},
            ]
        })
        assert plan["status"] == "executed_and_checked"
        assert [step["result"]["result"] for step in plan["results"]] == ["2*x", "2"]
        assert len(engine.store.list_nodes("method_experience", 20)) == 2
        try:
            engine.registry.invoke("method.compose", ctx, {"steps": [{"operation": "os.delete", "inputs": {}}]})
        except ValueError as exc:
            assert "allowlisted" in str(exc)
        else:
            raise AssertionError("non-allowlisted operations must be rejected")
    finally:
        engine.close()


def test_historical_memory_invariants_project_as_uwg_candidates(tmp_path):
    engine = RuntimeEngine(tmp_path / "memory-adapters-v018.sqlite3")
    try:
        ctx = RuntimeContext(engine.store, "v018-memory-adapters")
        for node_id in ("concept-a", "concept-b", "evidence-a", "source-a"):
            engine.store.put_node({"id": node_id, "label": node_id, "payload": {}}, "candidate_record")
        fractal = engine.registry.invoke("memory.validate_fractal_links", ctx, {"links": [{"source_id": "concept-a", "target_id": "concept-b", "type": "HIERARCHICAL", "strength": "MEDIUM", "evidence_ids": ["evidence-a"]}]})
        assert fractal["status"] == "candidate_links_persisted"
        edge = engine.store.get_relation(fractal["accepted"][0]["relation_id"])
        assert edge["epistemic_status"] == "candidate"
        assert fractal["records_deleted"] == 0
        symbolic = engine.registry.invoke("memory.project_ars_ard_candidates", ctx, {"symbolic_relations": [{"source_id": "concept-a", "target_id": "concept-b", "relation": "ANALOGOUS_TO", "provenance_ids": ["source-a"]}]})
        assert symbolic["accepted"] and symbolic["historical_authority_imported"] is False
        swarm = engine.registry.invoke("memory.project_swarm_signals", ctx, {"signals": [
            {"actor_id": "ant-1", "referenced_ids": ["concept-a"], "outcome": "success"},
            {"actor_id": "ant-1", "referenced_ids": ["concept-b"], "outcome": "success"},
            {"actor_id": "bee-2", "referenced_ids": ["concept-b"], "outcome": "partial"},
        ]})
        assert swarm["distinct_actor_count"] == 2
        assert len(swarm["signals"]) == 2
        assert swarm["truth_effect"] is False
    finally:
        engine.close()
