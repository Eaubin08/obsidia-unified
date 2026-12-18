"""Strict forensic adapter: observed SENS evidence -> method request.

This is not a selector or a replacement engine. It refuses selection when
the observed frame lacks verified relations, spans, or an executable method
contract. It never receives an expected method id or certification oracle.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class MethodRequest:
    router_verdict: str
    language: str
    units: tuple[Any, ...]
    relations: tuple[Any, ...]
    spans: tuple[Any, ...]
    memory_items: tuple[Any, ...]
    provenance: tuple[str, ...]
    status: str
    missing: tuple[str, ...]


def build_request(*, router: dict[str, Any], frame: Any, memory: dict[str, Any]) -> MethodRequest:
    units = tuple(getattr(frame, "units", ()) or ())
    relations = tuple(getattr(frame, "relations", ()) or ())
    spans = tuple(getattr(frame, "spans", ()) or ())
    selected = tuple(memory.get("selected_items", ()) or ())
    executable = tuple(
        item for item in selected
        if isinstance(item, dict) and item.get("method_id") and item.get("callable_path")
    )
    missing: list[str] = []
    verdict = str(router.get("gate", {}).get("verdict", "UNKNOWN"))
    if verdict != "ALLOW":
        missing.append("router_allow")
    if not units:
        missing.append("observed_units")
    if not relations:
        missing.append("observed_relations")
    if not spans:
        missing.append("observed_spans")
    if not executable:
        missing.append("executable_method_contract")
    status = "ADMISSIBLE_NO_METHOD_SELECTED" if not missing else "HOLD_STRUCTURAL_OR_METHOD_EVIDENCE"
    return MethodRequest(
        router_verdict=verdict,
        language=str(router.get("ir", {}).get("language", "unknown")),
        units=units,
        relations=relations,
        spans=spans,
        memory_items=executable,
        provenance=("CURRENT_ROUTER", "CURRENT_SENS", "CURRENT_NATIVE_MEMORY_READONLY"),
        status=status,
        missing=tuple(missing),
    )


def select_method(_: MethodRequest) -> dict[str, Any]:
    return {"status": "HOLD_NO_COMPATIBLE_EXECUTABLE_METHOD", "selected_method": None}
