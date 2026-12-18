from types import SimpleNamespace

import pytest

from obsidia_native_graph_context_p2g import project_authorized_graph_context


def _relation(i="a", **changes):
    record = {
        "relation_id": i, "relation_type": "TRANSLATES_TO",
        "source_id": "s", "target_id": "t", "evidence_source_id": "s",
        "source_digest": "sd", "target_digest": "td", "evidence_digest": "sd",
        "semantic_context": {"domain": "memory", "provenance": "canon:sha256",
                             "fidelity_status": "UNVERIFIED",
                             "semantic_authority": "NONE_CANDIDATE_ONLY"},
        "epistemic_status": "OBSERVATION", "validation_status": "NOT_VALIDATED",
        "advisory_only": True, "decision_authority": "KX108_ONLY",
    }
    record.update(changes)
    return record


class ReadOnlyGraph:
    def __init__(self, relations):
        self.data = relations
        self.calls = []

    def relations(self, *, principal, grants):
        self.calls.append((principal, grants))
        return self.data


def test_authorized_relation_projects_with_provenance_and_no_act():
    graph = ReadOnlyGraph([_relation()])
    result = project_authorized_graph_context(graph, principal="reader", grants=("grant",))
    assert graph.calls == [("reader", ("grant",))]
    assert result["relation_count"] == 1
    assert result["relation_evidence"][0]["semantic_provenance"] == "canon:sha256"
    assert result["context_items"] == ["NATIVE_GRAPH_RELATION:TRANSLATES_TO:a"]
    assert result["decision_authority"] == "KX108_ONLY"
    assert result["memory_write"] is result["graph_write"] is result["emits_act"] is False


def test_no_evidence_is_not_fabricated():
    result = project_authorized_graph_context(ReadOnlyGraph([]), principal="x", grants=())
    assert result["status"] == "NO_AUTHORIZED_GRAPH_EVIDENCE"
    assert result["source_refs"] == []


def test_bounded_deterministic_projection():
    result = project_authorized_graph_context(
        ReadOnlyGraph([_relation("z"), _relation("a")]), principal="x", grants=(), limit=1
    )
    assert result["truncated"] is True
    assert result["relation_evidence"][0]["relation_id"] == "a"


@pytest.mark.parametrize("changes", [
    {"advisory_only": False}, {"decision_authority": "BRODY"},
    {"validation_status": "VALIDATED"},
    {"semantic_context": {"semantic_authority": "PROVEN", "fidelity_status": "VERIFIED"}},
])
def test_authority_and_translation_promotion_denied(changes):
    with pytest.raises(ValueError):
        project_authorized_graph_context(ReadOnlyGraph([_relation(**changes)]), principal="x", grants=())


def test_limit_guard():
    with pytest.raises(ValueError):
        project_authorized_graph_context(ReadOnlyGraph([]), principal="x", grants=(), limit=0)
