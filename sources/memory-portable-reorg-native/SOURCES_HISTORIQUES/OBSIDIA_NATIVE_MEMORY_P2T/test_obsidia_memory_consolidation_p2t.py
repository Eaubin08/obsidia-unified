import pytest

from obsidia_memory_consolidation_p2t import MemoryTrace, project_consolidation_candidates


RID = "a" * 64
OTHER = "b" * 64


def trace(name, kind="SUPPORT", *, rid=RID, at=1, retracts=""):
    return MemoryTrace(name, rid, "native-source", "evidence-" + name, at,
                       kind, "local:p2t", retracts)


def project(traces, *, ids=None, end=100, stale=20):
    return project_consolidation_candidates(
        authorized_relation_ids=[RID] if ids is None else ids,
        traces=traces, window_end=end, stale_after=stale,
    )


def test_stale_support_only_deprioritizes_view_without_deletion():
    result = project([trace("s1"), trace("s2", at=5)])
    candidate = result["candidates"][0]
    assert candidate["forgetting_proposal"] == "DEPRIORITIZE_VIEW_ONLY"
    assert candidate["source_trace_ids"] == ["s1", "s2"]
    assert result["trace_count_preserved"] == 2
    assert result["history_deleted"] is result["canonical_memory_write"] is False
    assert result["decision_authority"] == "KX108_ONLY"


def test_negative_memory_preserved_even_if_stale():
    result = project([trace("s1"), trace("n1", "NEGATIVE_MEMORY")])
    candidate = result["candidates"][0]
    assert candidate["forgetting_proposal"] == "KEEP_VISIBLE"
    assert candidate["active_negative_memory_trace_ids"] == ["n1"]


def test_contradiction_retained_without_averaging():
    result = project([trace("s1"), trace("c1", "CONTRADICTION")])
    candidate = result["candidates"][0]
    assert candidate["active_support_trace_ids"] == ["s1"]
    assert candidate["active_contradiction_trace_ids"] == ["c1"]
    assert candidate["forgetting_proposal"] == "KEEP_VISIBLE"
    assert result["numeric_averaging"] is False


def test_retraction_keeps_historical_provenance():
    result = project([trace("s1"), trace("r1", "RETRACTION", at=10, retracts="s1")])
    candidate = result["candidates"][0]
    assert candidate["source_trace_ids"] == ["s1", "r1"]
    assert candidate["active_support_trace_ids"] == []
    assert candidate["retracted_trace_ids"] == ["s1"]
    assert result["trace_count_preserved"] == 2


def test_unauthorized_relation_fails_closed():
    with pytest.raises(PermissionError, match="P2T_RELATION_NOT_AUTHORIZED"):
        project([trace("outside", rid=OTHER)])


def test_replay_and_forged_retraction_denied():
    with pytest.raises(ValueError, match="P2T_TRACE_PROVENANCE_OR_REPLAY_INVALID"):
        project([trace("dup"), trace("dup")])
    with pytest.raises(ValueError, match="P2T_RETRACTION_TARGET_INVALID"):
        project([trace("r1", "RETRACTION", retracts="missing")])


def test_temporal_window_and_recent_support():
    with pytest.raises(ValueError, match="P2T_TRACE_PROVENANCE_OR_REPLAY_INVALID"):
        project([trace("future", at=101)])
    result = project([trace("recent", at=95)])
    assert result["candidates"][0]["forgetting_proposal"] == "KEEP_VISIBLE"
