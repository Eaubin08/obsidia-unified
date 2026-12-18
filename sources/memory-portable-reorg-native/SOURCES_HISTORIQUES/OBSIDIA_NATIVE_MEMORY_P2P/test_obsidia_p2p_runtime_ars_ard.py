from copy import deepcopy

import pytest

from obsidia_native_relation_graph_p2a import NativeRelationGraphP2A, SemanticContext
from obsidia_temporal_ars_ard_p2o import project_temporal_ars_ard
from apps.obsidia_api.brody_real_cognitive_join import run_real_cognitive_join
from test_obsidia_temporal_ars_ard_p2o import _graph, _add


def _snapshot(tmp_path):
    graph = _graph(tmp_path)
    _add(graph, "a", "b", "PRECEDES")
    _add(graph, "a", "c", "SYMBOLIZES", SemanticContext(
        "glyph-a", "glyph-c", "symbol", "hanzi", "symbolism",
        "canonical_candidate", "source:canonical", "UNVERIFIED",
    ))
    reopened = _graph(tmp_path)
    return project_temporal_ars_ard(reopened, principal="reader", grants=("a", "b", "c"))


def _join(snapshot):
    return run_real_cognitive_join(
        message="Explorer les arbres symboliques temporels",
        language="fr", session_id="p2p-ars-ard",
        precomputed_temporal_ars_ard=snapshot,
    )


def test_ars_ard_distinct_candidates_reach_real_context(tmp_path):
    snapshot = _snapshot(tmp_path)
    result = _join(snapshot)
    packet = result["context_packet_v2"]
    assert any(x.startswith("ARD_TEMPORAL:PRECEDES:") for x in packet["context_items"])
    assert any(x.startswith("ARS_SYMBOLIC:SYMBOLIZES:") for x in packet["context_items"])
    assert any(x.startswith("obsidia:ard_temporal:") for x in packet["source_refs"])
    assert any(x.startswith("obsidia:ars_symbolic:") for x in packet["source_refs"])
    assert result["decision_authority"] == "KX108_ONLY"
    assert result["memory_write"] is result["emits_act"] is False


def test_absent_candidates_preserve_prior_context(tmp_path):
    result = _join(None)
    refs = result["context_packet_v2"]["source_refs"]
    assert not any(x.startswith("obsidia:ars_symbolic:") for x in refs)
    assert not any(x.startswith("obsidia:ard_temporal:") for x in refs)


def test_forged_temporal_authority_fails_closed(tmp_path):
    forged = deepcopy(_snapshot(tmp_path))
    forged["decision_authority"] = "ARS_SOVEREIGN"
    with pytest.raises(ValueError, match="P2P_AUTHORITY_CONTRACT_INVALID"):
        _join(forged)
