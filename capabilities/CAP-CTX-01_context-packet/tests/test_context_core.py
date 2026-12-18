"""Tests de CAP-CTX-01, écrits dans OBSIDIA_UNIFIED (le code d'origine n'a pas de test direct).

Chaque test vérifie une garantie que le code annonce lui-même : échec fermé, bornes de taille, déterminisme,
états inconnus jamais écartés, divulgation différente de permission, aucune surface d'écriture ou de réseau.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from brody.context import (BOUNDARY, ContextBoundError, DuplicateStateError, StateEntry, StateStatus, WorkingStateRegistry,
                           assemble_context)
from brody.context.contracts import MAX_PACKET_BYTES, MAX_PAYLOAD_CHARS, MAX_QUERY_CHARS

MATRIX = {"matrix": {"lecture": {"droit": 1}, "ecriture": {"droit": 0}}}


def _entry(state_id="s1", payload=None, **kw):
    return StateEntry(state_id=state_id, state_type="demo", source_ref="test", payload={"a": 1} if payload is None else payload, **kw)


def _registry(*entries):
    r = WorkingStateRegistry()
    for e in entries:
        r.register(e)
    return r


def test_entry_digest_is_deterministic_and_changes_with_the_state():
    assert _entry().content_digest == _entry().content_digest
    assert _entry().content_digest != _entry(payload={"a": 2}).content_digest


def test_oversize_payload_and_empty_identifiers_are_refused():
    with pytest.raises(ValueError):
        _entry(payload={"x": "y" * (MAX_PAYLOAD_CHARS + 1)})
    with pytest.raises(ValueError):
        StateEntry(state_id="  ", state_type="t", source_ref="r", payload=1)


def test_duplicate_state_id_fails_closed_never_replaces():
    r = _registry(_entry("s1"))
    with pytest.raises(DuplicateStateError):
        r.register(_entry("s1", payload={"a": 99}))
    assert r.get("s1").payload == {"a": 1}                      # l'original est intact
    with pytest.raises(DuplicateStateError):                    # même règle à l'assemblage
        assemble_context("q", r, capability_matrix=MATRIX, memory_entries=[_entry("s1")])
    with pytest.raises(KeyError):
        r.get("inconnu")                                        # un identifiant inconnu échoue, il ne se devine pas


def test_registry_is_working_state_not_durable_memory():
    snap = _registry(_entry()).snapshot()
    assert snap["durable_memory"] is False and snap["boundary"] == dict(BOUNDARY)
    assert _entry().readonly is True


def test_query_longer_than_the_bound_fails_closed_instead_of_being_truncated():
    with pytest.raises(ContextBoundError):
        assemble_context("x" * (MAX_QUERY_CHARS + 1), _registry(_entry()), capability_matrix=MATRIX)
    assemble_context("x" * MAX_QUERY_CHARS, _registry(_entry()), capability_matrix=MATRIX)   # la borne elle-même est acceptée


def test_packet_is_deterministic_bounded_and_declares_its_boundary():
    r = _registry(_entry("s1", summary="premier"), _entry("s2", payload={"b": 2}))
    a, b = assemble_context("bonjour", r, capability_matrix=MATRIX), assemble_context("bonjour", r, capability_matrix=MATRIX)
    assert a.to_json() == b.to_json() and a.to_dict()["packet_id"] == b.to_dict()["packet_id"]
    assert len(a.to_json().encode("utf-8")) <= MAX_PACKET_BYTES
    d = a.to_dict()
    assert d["schema"].startswith("B6_") and d["boundary"] and d["query"] == "bonjour"


def test_unknown_and_error_states_are_listed_never_dropped():
    r = _registry(_entry("ok"), _entry("flou", status=StateStatus.UNKNOWN, uncertainty=("source muette",)),
                  _entry("casse", status=StateStatus.ERROR))
    unknown_ids = {u["state_id"] for u in assemble_context("q", r, capability_matrix=MATRIX).to_dict()["unknowns"]}
    assert unknown_ids == {"flou", "casse"}


def test_capability_disclosure_is_not_a_permission_and_authority_stays_with_kx108():
    caps = assemble_context("q", _registry(_entry()), capability_matrix=MATRIX).to_dict()["capabilities"]
    assert caps["disclosure_is_permission"] is False and caps["execution_authority"] == "KX108_ONLY"


def test_core_modules_have_no_write_network_or_process_surface():
    root = Path(__file__).resolve().parents[1] / "brody" / "context"
    for name in ("contracts", "capabilities", "instructions", "registry", "projection", "context_assembly"):
        src = (root / f"{name}.py").read_text(encoding="utf-8")
        for forbidden in ("open(", "write_text", "write_bytes", "socket", "urllib", "requests", "httpx", "subprocess", "os.system"):
            assert forbidden not in src, f"{name}.py contient {forbidden}"
