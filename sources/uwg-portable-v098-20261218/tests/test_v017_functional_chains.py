from __future__ import annotations

import pytest

from worldgraph.runtime import RuntimeEngine


def test_dependency_parse_preserves_condition_scope_and_quantifier(tmp_path):
    engine = RuntimeEngine(tmp_path / "parse.sqlite3")
    try:
        result = engine.public_api.analyze_language(
            "When temperature increases, the viscosity of many liquids decreases under certain conditions.",
            "physics",
            "source:test",
        )
        parsed = result["linguistic_parse"]
        assert parsed["status"] == "parsed"
        assert parsed["language"] == "en"
        assert parsed["clauses"]
        frame = next(row for row in parsed["clauses"] if row["predicate"] == "decrease")
        assert frame["subject"]
        assert frame["quantifier"] == "many"
        assert frame["conditions"][0]["kind"] == "conditional_clause_candidate"
        assert frame["conditions"][0]["scope"] == "governed_clause"
        assert frame["source_text_persisted"] is False
    finally:
        engine.close()


def test_method_engine_executes_and_checks_safe_symbolic_operation(tmp_path):
    engine = RuntimeEngine(tmp_path / "methods.sqlite3")
    try:
        result = engine.public_api.semantic_learning(
            "execute_v017", operation="math.differentiate", expression="x**3 + 2*x", variable="x"
        )
        assert result["status"] == "executed_and_result_checked"
        assert result["result"]["result"] == "3*x**2 + 2"
        assert result["execution"]["payload"]["instructions_from_source_executed"] is False
    finally:
        engine.close()


@pytest.mark.parametrize("expression", ["__import__('os').system('whoami')", "x[0]", "open('x')"])
def test_method_engine_rejects_non_arithmetic_syntax(tmp_path, expression):
    engine = RuntimeEngine(tmp_path / "reject.sqlite3")
    try:
        with pytest.raises((ValueError, SyntaxError)):
            engine.public_api.semantic_learning("execute_v017", operation="math.simplify", expression=expression)
    finally:
        engine.close()


def test_unknown_native_method_is_refused(tmp_path):
    engine = RuntimeEngine(tmp_path / "unknown.sqlite3")
    try:
        with pytest.raises(ValueError, match="allowlist"):
            engine.public_api.semantic_learning("execute_v017", operation="shell.run", command="echo no")
    finally:
        engine.close()


def test_quantifier_in_object_does_not_leak_to_subject(tmp_path):
    engine = RuntimeEngine(tmp_path / "quantifier-scope.sqlite3")
    try:
        result = engine.public_api.analyze_language("Oceans store 96% of all water on Earth.", "hydrology", "source:test")
        frame = next(row for row in result["linguistic_parse"]["clauses"] if row["predicate"] == "store")
        assert frame["quantifier"] == "unspecified"
        candidate = next(row for row in result["proposition_candidates"] if row["predicate"] == "store")
        assert candidate["subject"].casefold() == "oceans"
        assert "all water" in candidate["object"].casefold()
    finally:
        engine.close()


def test_controlled_subordinate_clause_is_not_summarized_as_independent_fact(tmp_path):
    engine = RuntimeEngine(tmp_path / "subordinate-scope.sqlite3")
    try:
        result = engine.public_api.analyze_language("Gravity causes water to flow downward on land.", "physics", "source:test")
        subordinate = [row for row in result["proposition_candidates"] if row["predicate"].startswith("flow")]
        assert subordinate
        assert all(row["parse_status"] == "partially_resolved" for row in subordinate)
        assert all(row["context"].get("clause_dependency") in {"xcomp", "ccomp"} for row in subordinate)
    finally:
        engine.close()
