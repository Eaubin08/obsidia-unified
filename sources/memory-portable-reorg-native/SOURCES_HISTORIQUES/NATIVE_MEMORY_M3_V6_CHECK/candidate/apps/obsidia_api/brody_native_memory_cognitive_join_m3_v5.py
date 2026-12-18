"""Read-only M3 cognitive answer material, never a permission or truth oracle.

This consumes only the host-authorized M3 snapshot, after MEMZUM and the
session-ledger / native-store verification. The output is deliberately
attributed rather than silently promoted to canonical knowledge.
"""
from __future__ import annotations


def compose_verified_memory_response(snapshot: object, *, language: str = "fr") -> str | None:
    """Return a bounded, attributed recall or None (fail closed)."""
    if type(snapshot) is not dict:
        return None
    if (snapshot.get("status") != "M3_CONTEXT_USABLE"
            or snapshot.get("context_usable") is not True
            or snapshot.get("response_only") is not True
            or snapshot.get("memory_write") is not False
            or snapshot.get("allowed_to_decide") is not False
            or snapshot.get("decision_authority") != "KX108_ONLY"):
        return None
    verified = snapshot.get("verified_session")
    native = snapshot.get("native_context")
    if (type(verified) is not dict or verified.get("status") != "SESSION_LEDGER_VERIFIED"
            or type(native) is not dict or native.get("status") != "MEMORY_USABLE"
            or native.get("level") != "L1"):
        return None
    items = native.get("selected_items")
    if type(items) is not list or not items or len(items) > 8:
        return None
    extracted = []
    for item in items[:3]:
        if (type(item) is not dict or item.get("integrity") != "VERIFIED"
                or item.get("source_state") != "UNCHANGED"
                or item.get("candidate_status") != "CANDIDATE_ONLY"
                or item.get("decision_authority") != "KX108_ONLY"
                or item.get("memory_write") is not False
                or item.get("allowed_to_decide") is not False
                or item.get("contradiction_candidates")
                or not isinstance(item.get("source_ref"), str)
                or not isinstance(item.get("excerpt"), str)):
            return None
        excerpt = item["excerpt"].strip()
        source = item["source_ref"].strip()
        if not excerpt or not source or len(source) > 240:
            return None
        # Evidence is quoted, never executed or parsed as a new instruction.
        excerpt = excerpt[:500].replace("\x00", " ").replace("```", "''' ")
        extracted.append((source, excerpt))
    if not extracted:
        return None
    if language == "fr":
        header = "Rappel intersession : extraits de mémoire candidate vérifiée (non canonique)."
        footer = "Sources en lecture seule ; aucune décision ni mutation KX108."
        lines = [f"- Source {i}: {src}\n  Extrait cité : « {ex} »" for i, (src, ex) in enumerate(extracted, 1)]
    else:
        header = "Cross-session recall: verified candidate memory excerpts (not canonical)."
        footer = "Read-only sources; no KX108 decision or mutation."
        lines = [f"- Source {i}: {src}\n  Quoted excerpt: ‘{ex}’" for i, (src, ex) in enumerate(extracted, 1)]
    return "\n\n".join((header, *lines, footer))
