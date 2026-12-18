from worldgraph import RuntimeEngine


def test_mixed_python_console_expression_is_segmented_without_execution(tmp_path):
    engine = RuntimeEngine(tmp_path / "vertical.sqlite3")
    try:
        result = engine.public_api.vertical_cognition(
            "segment_mixed", text="expr = x ** 2 / exp ( x ) >>> expr\nexpr = exp ( sin ( x )) >>> expr"
        )
        math = [x for x in result["fragments"] if x["type"] == "mathematical_expression_candidate"]
        code = [x for x in result["fragments"] if x["type"] == "code_assignment"]
        prompts = [x for x in result["fragments"] if x["type"] == "console_prompt_or_output"]
        assert [x["parsed_expression"] for x in math] == ["x**2*exp(-x)", "exp(sin(x))"]
        assert len(code) == len(prompts) == 2
        assert result["execution_of_acquired_content"] is False
        executed = engine.public_api.vertical_cognition("execute_math", expression_id=math[0]["id"], variable="x")
        assert executed["status"] == "executed_and_result_checked"
        assert executed["execution"]["result"]["result"] == "-x**2*exp(-x) + 2*x*exp(-x)"
        assert executed["source_code_executed"] is False
    finally:
        engine.close()


def test_g1_g2_g3_chain_preserves_candidate_status_and_source(tmp_path):
    engine = RuntimeEngine(tmp_path / "vertical.sqlite3")
    try:
        for node_id, label in (("a", "Solar energy"), ("b", "Evaporation")):
            engine.store.put_node({"id": node_id, "label": label, "record_type": "concept", "provenance_ids": ["source-1"]}, "concept")
        proposition = {
            "id": "p1", "record_type": "semantic_proposition", "subject": "Solar energy",
            "subject_concept_id": "a", "predicate": "causes", "object_value": "Evaporation",
            "object_concept_id": "b", "source_id": "source-1", "source_locator": "paragraph:1",
            "parse_status": "candidate", "epistemic_status": "asserted_in_source", "conditions": ["source context"],
        }
        engine.store.put_node(proposition, "semantic_proposition")
        g2 = engine.public_api.vertical_cognition("g1_to_g2", proposition_ids=["p1"])
        assert g2["graph_level_to"] == "G2"
        assert g2["items"][0]["relation_type"] == "causal_relation_candidate"
        assert g2["items"][0]["epistemic_status"] == "semantic_relation_candidate"
        g3 = engine.public_api.vertical_cognition("g2_to_g3", knowledge_ids=[g2["items"][0]["id"]], label="Evaporation model")
        assert g3["structure"]["graph_level"] == "G3"
        assert g3["structure"]["model_is_not_the_real_phenomenon"] is True
        explanation = engine.public_api.vertical_cognition("explain", structure_id=g3["structure"]["id"])
        assert "Solar energy" in explanation["explanation"]
        assert "source-linked candidate" in explanation["explanation"]
        assert explanation["provenance_ids"] == ["source-1"]
    finally:
        engine.close()
