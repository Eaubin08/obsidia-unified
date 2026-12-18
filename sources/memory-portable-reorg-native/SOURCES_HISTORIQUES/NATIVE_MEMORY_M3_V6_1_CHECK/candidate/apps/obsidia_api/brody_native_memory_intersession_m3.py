"""Opt-in M3 read-only intersession context over existing Brody journals and M1/M2.

The caller is responsible for authenticating the principal, grant and requested
session.  This module never writes, approves candidates, or changes KX108.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re


class M3Hold(ValueError):
    """A session cannot be safely used as memory context."""


def _sha(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _canonical(value: object) -> str:
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def _safe_session(session_id: str) -> str:
    if not isinstance(session_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", session_id):
        raise M3Hold("HOLD_INVALID_SESSION_ID")
    return session_id


def verify_session_ledger(workspace: str | Path, session_id: str) -> dict:
    """Verify every V2 event and its index before returning any prior context.

    SHA256 proves consistency, not authenticity.  Permission to read a session
    must be established independently by the trusted caller.
    """
    sid = _safe_session(session_id)
    root = Path(workspace).resolve(strict=True)
    folder = root / "_local_audits" / "brody_sessions" / sid
    if folder.is_symlink() or folder.resolve() != folder.absolute():
        raise M3Hold("HOLD_SESSION_PATH_SUBSTITUTION")
    ledger = folder / "SESSION_LEDGER.jsonl"
    index_path = folder / "SESSION_INDEX.json"
    if ledger.is_symlink() or index_path.is_symlink() or not ledger.is_file() or not index_path.is_file():
        raise M3Hold("HOLD_SESSION_LEDGER_MISSING")
    try:
        index = json.loads(index_path.read_text(encoding="utf-8-sig"))
        lines = ledger.read_text(encoding="utf-8-sig").splitlines()
        records = [json.loads(line) for line in lines]
        if not isinstance(index, dict) or not records or any(not isinstance(x, dict) for x in records):
            raise M3Hold("HOLD_SESSION_EMPTY_OR_INVALID")
        if (index.get("session_id") != sid or type(index.get("record_count")) is not int
                or index["record_count"] != len(records) or not isinstance(index.get("records"), list)
                or len(index["records"]) != len(records)):
            raise M3Hold("HOLD_SESSION_INDEX_MISMATCH")
        previous = "GENESIS"
        for number, (record, entry) in enumerate(zip(records, index["records"]), 1):
            if (not isinstance(entry, dict) or record.get("session_id") != sid
                    or record.get("status") != "BRODY_SESSION_MEMORY_LEDGER_READONLY_V2_RECORD"
                    or type(record.get("sequence")) is not int or record["sequence"] != number
                    or record.get("previous_event_hash") != previous
                    or any(record.get(key) is not False for key in (
                        "memory_decision", "allowed_to_decide", "emits_act", "emits_verdict",
                        "kernel_mutation", "x108_mutation", "graphiti_index_write", "auto_triage"))
                    or any(record.get(key) is not True for key in (
                        "readonly", "response_only", "no_external_model_call", "no_network_call"))
                    or record.get("decision_authority") != "KX108_ONLY"):
                raise M3Hold("HOLD_SESSION_RECORD_CONTRACT")
            user = record.get("user_input")
            response = record.get("response_md")
            if (not isinstance(user, str) or not isinstance(response, str)
                    or record.get("user_input_sha256") != _sha(user)
                    or record.get("response_md_sha256") != _sha(response)):
                raise M3Hold("HOLD_SESSION_CONTENT_HASH")
            base = {key: value for key, value in record.items() if key != "event_hash"}
            event_hash = _sha(previous + _canonical(base))
            if (record.get("event_hash") != event_hash
                    or entry.get("sequence") != number or entry.get("event_hash") != event_hash
                    or entry.get("user_input_sha256") != record["user_input_sha256"]
                    or entry.get("response_md_sha256") != record["response_md_sha256"]
                    or entry.get("memory_query") != record.get("memory_query")
                    or entry.get("packet_results_count") != record.get("packet_results_count")):
                raise M3Hold("HOLD_SESSION_CHAIN_OR_INDEX")
            previous = event_hash
        if index.get("latest_event_hash") != previous:
            raise M3Hold("HOLD_SESSION_INDEX_TIP")
    except (OSError, UnicodeError, json.JSONDecodeError, KeyError, TypeError) as exc:
        raise M3Hold("HOLD_SESSION_UNREADABLE") from exc
    last = records[-1]
    return {"status": "SESSION_LEDGER_VERIFIED", "session_id": sid,
            "record_count": len(records), "latest_event_hash": previous,
            "last_turn_context": {"sequence": last["sequence"], "user_input": last["user_input"],
                                  "response_md": last["response_md"], "event_hash": previous},
            "memory_write": False, "auto_promotion": False,
            "allowed_to_decide": False, "decision_authority": "KX108_ONLY"}


def build_m3_intersession_context(*, workspace, source_session_id, authorized_session_ids,
                                  native_store, principal, grants, query, point_cloud,
                                  level="L1") -> dict:
    """Host-scoped verified session followed by existing M1/M2 native retrieval."""
    if not isinstance(authorized_session_ids, (tuple, frozenset)) or source_session_id not in authorized_session_ids:
        raise M3Hold("HOLD_SESSION_NOT_AUTHORIZED")
    verified = verify_session_ledger(workspace, source_session_id)
    if not principal or not isinstance(query, str) or not query.strip():
        raise M3Hold("HOLD_M3_INCOMPLETE_REQUEST")
    native = native_store.resolve(query, principal=principal, grants=grants,
                                  point_cloud=point_cloud, level=level)
    if native.get("status") != "MEMORY_USABLE":
        raise M3Hold("HOLD_NATIVE_MEMORY_UNAVAILABLE")
    return {"status": "M3_CONTEXT_USABLE", "verified_session": verified,
            "native_context": native, "memory_write": False,
            "auto_promotion": False, "allowed_to_decide": False,
            "decision_authority": "KX108_ONLY"}
