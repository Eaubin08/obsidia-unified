"""No network, no approval, no repository mutations: synthetic V2 fixtures."""
import copy
import importlib.util
import json
from pathlib import Path

import pytest

# Load the exact candidate source.  In staging, the repository may already
# expose a regular `apps` package which otherwise shadows Downloads/candidate.
_source = (Path(__file__).resolve().parents[1] / "apps" / "obsidia_api"
           / "brody_native_memory_intersession_m3.py")
_spec = importlib.util.spec_from_file_location("obsidia_m3_candidate_under_test", _source)
_module = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_module)
M3Hold = _module.M3Hold
_canonical = _module._canonical
_sha = _module._sha
build_m3_intersession_context = _module.build_m3_intersession_context
verify_session_ledger = _module.verify_session_ledger


def _record(sid, previous, sequence, user="hello", response="answer"):
    data = {
        "status": "BRODY_SESSION_MEMORY_LEDGER_READONLY_V2_RECORD",
        "session_id": sid, "sequence": sequence, "previous_event_hash": previous,
        "user_input": user, "response_md": response,
        "user_input_sha256": _sha(user), "response_md_sha256": _sha(response),
        "memory_query": "alpha", "packet_results_count": 1,
        "memory_decision": False, "allowed_to_decide": False,
        "emits_act": False, "emits_verdict": False,
        "kernel_mutation": False, "x108_mutation": False,
        "graphiti_index_write": False, "auto_triage": False,
        "readonly": True, "response_only": True,
        "no_external_model_call": True, "no_network_call": True,
        "decision_authority": "KX108_ONLY",
    }
    data["event_hash"] = _sha(previous + _canonical(data))
    return data


def _write(root, sid, rows):
    folder = root / "_local_audits" / "brody_sessions" / sid
    folder.mkdir(parents=True, exist_ok=True)
    index_rows = [{key: rec[key] for key in (
        "sequence", "event_hash", "user_input_sha256", "response_md_sha256",
        "memory_query", "packet_results_count")} for rec in rows]
    (folder / "SESSION_INDEX.json").write_text(json.dumps({
        "session_id": sid, "record_count": len(rows),
        "latest_event_hash": rows[-1]["event_hash"], "records": index_rows}), encoding="utf-8")
    (folder / "SESSION_LEDGER.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n", encoding="utf-8")
    return folder


@pytest.fixture
def session(tmp_path):
    a = _record("alpha", "GENESIS", 1)
    b = _record("alpha", a["event_hash"], 2, "follow-up", "second")
    folder = _write(tmp_path, "alpha", [a, b])
    return tmp_path, folder, a, b


def test_verified_recall_and_restart(session):
    root, _, _, b = session
    first = verify_session_ledger(root, "alpha")
    second = verify_session_ledger(Path(str(root)), "alpha")
    assert first == second
    assert first["latest_event_hash"] == b["event_hash"]
    assert first["last_turn_context"]["user_input"] == "follow-up"
    assert first["memory_write"] is False


def test_corrupted_line_fails_closed(session):
    root, folder, _, _ = session
    with (folder / "SESSION_LEDGER.jsonl").open("a", encoding="utf-8") as stream:
        stream.write("{not json}\n")
    with pytest.raises(M3Hold):
        verify_session_ledger(root, "alpha")


@pytest.mark.parametrize("mutate", [
    lambda rows: rows[0].update(user_input="forged"),
    lambda rows: rows[1].update(previous_event_hash="GENESIS"),
    lambda rows: rows[1].update(session_id="beta"),
    lambda rows: rows[1].update(kernel_mutation=True),
    lambda rows: rows[1].update(sequence=1),
])
def test_tampering_denied(session, mutate):
    root, _, a, b = session
    rows = copy.deepcopy([a, b])
    mutate(rows)
    _write(root, "alpha", rows)
    with pytest.raises(M3Hold):
        verify_session_ledger(root, "alpha")


def test_index_tip_mismatch(session):
    root, folder, _, _ = session
    file = folder / "SESSION_INDEX.json"
    index = json.loads(file.read_text(encoding="utf-8"))
    index["latest_event_hash"] = "forged"
    file.write_text(json.dumps(index), encoding="utf-8")
    with pytest.raises(M3Hold):
        verify_session_ledger(root, "alpha")


def test_path_collision_and_traversal_denied(session):
    root, _, _, _ = session
    for name in ("../alpha", "a/b", "a?b", "", "é"):
        with pytest.raises(M3Hold):
            verify_session_ledger(root, name)


def test_no_cross_session_without_explicit_host_grant(session):
    root, _, _, _ = session
    class Store:
        def resolve(self, *_args, **_kwargs):
            return {"status": "MEMORY_USABLE", "selected_items": [{"content": "alpha"}]}
    with pytest.raises(M3Hold, match="NOT_AUTHORIZED"):
        build_m3_intersession_context(workspace=root, source_session_id="alpha",
            authorized_session_ids=("beta",), native_store=Store(),
            principal="operator", grants=(), query="alpha",
            point_cloud={"memory_packet_required": True})
    result = build_m3_intersession_context(workspace=root, source_session_id="alpha",
        authorized_session_ids=("alpha",), native_store=Store(),
        principal="operator", grants=(), query="alpha",
        point_cloud={"memory_packet_required": True})
    assert result["status"] == "M3_CONTEXT_USABLE"
    assert result["allowed_to_decide"] is False


def test_native_failure_stays_hold(session):
    root, _, _, _ = session
    class Store:
        def resolve(self, *_args, **_kwargs):
            return {"status": "MEMORY_SOURCE_BLOCKED"}
    with pytest.raises(M3Hold, match="NATIVE_MEMORY_UNAVAILABLE"):
        build_m3_intersession_context(workspace=root, source_session_id="alpha",
            authorized_session_ids=("alpha",), native_store=Store(),
            principal="operator", grants=(), query="alpha",
            point_cloud={"memory_packet_required": True})
