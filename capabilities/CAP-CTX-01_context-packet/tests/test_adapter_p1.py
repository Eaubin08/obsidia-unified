"""Adaptateur P1 : refus motivés, jamais d'exception, aucune écriture."""
from __future__ import annotations

from pathlib import Path

import adapter_p1 as a
from brody.context.contracts import MAX_QUERY_CHARS

M = {"matrix": {"lecture": {"d": 1}}}
S = {"state_id": "s1", "state_type": "demo", "source_ref": "t", "payload": {"x": 1}}


def test_builds_a_packet_and_declares_no_authority():
    r = a.build_context_packet("bonjour", [S], M)
    assert r["ok"] is True and r["packet"]["state"] and r["read_only"] is True and r["authority"] == "NONE" and r["kernel_authority"] == "KX108_ONLY"


def test_refuses_with_a_reason_instead_of_raising():
    assert a.build_context_packet("x" * (MAX_QUERY_CHARS + 1), [S], M)["reason"] == "CONTEXT_BOUND_EXCEEDED"
    assert a.build_context_packet("q", [S, S], M)["reason"] == "DUPLICATE_STATE_ID"
    assert a.build_context_packet("q", [{**S, "state_id": ""}], M)["reason"] == "INVALID_STATE"
    assert a.build_context_packet("q", [{**S, "pouvoir": True}], M) == {**a._envelope(ok=False, reason="UNKNOWN_STATE_FIELD", fields=["pouvoir"])}
    assert a.build_context_packet("q", [{"nope": 1}], M)["ok"] is False


def test_adapter_source_has_no_write_network_or_process_surface():
    src = Path(a.__file__).read_text(encoding="utf-8")
    for forbidden in ("open(", "write_text", "socket", "urllib", "requests", "subprocess", "os.system", "shutil"):
        assert forbidden not in src, forbidden
