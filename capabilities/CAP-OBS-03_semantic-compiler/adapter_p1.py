"""Adaptateur P1 de CAP-OBS-03 : aperçu du code que produirait le compilateur sémantique Obsidure, en LECTURE SEULE.

Rien n'est écrit, rien n'est appliqué : on rend seulement le texte des modifications demandées. KX108 reste seul décideur.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from periphery.agents.obsidure_native_decomposer import compile_native_deltas_to_plan  # noqa: E402
from periphery.agents.obsidure_native_program_executor import execute_native_plan  # noqa: E402
from periphery.agents.obsidure_native_semantic_compiler import (  # noqa: E402
    NativeSemanticCompileError, SemanticOperation, compile_semantic_operations, self_check)

CAPABILITY = "CAP-OBS-03"
MAX_OPERATIONS = 50
MAX_PREVIEW = 1500


def describe() -> dict[str, Any]:
    """Ce que le compilateur sait faire (opérations, expressions, instructions) et ses garanties d'absence d'effet."""
    return {"capability": CAPABILITY, "ok": True, "read_only": True, "authority": "NONE", "kernel_authority": "KX108_ONLY", **self_check()}


def compile_preview(operations: list[dict[str, Any]]) -> dict[str, Any]:
    """Compile des opérations sémantiques en modifications décrites (texte) sans rien écrire. Refus clair si une opération est invalide."""
    base = {"capability": CAPABILITY, "read_only": True, "authority": "NONE", "kernel_authority": "KX108_ONLY", "applied": False}
    if not isinstance(operations, list) or not operations or len(operations) > MAX_OPERATIONS:
        return {**base, "ok": False, "reason": "OPERATIONS_REQUIRED_1_TO_50"}
    try:
        ops = [SemanticOperation(kind=str(o.get("kind", "")), target_path=str(o.get("target_path", "")), payload=dict(o.get("payload") or {}),
                                 rationale=str(o.get("rationale", "")), operation_id=str(o.get("operation_id", ""))) for o in operations]
        deltas = compile_semantic_operations(ops)
    except (NativeSemanticCompileError, AttributeError, TypeError, ValueError) as exc:
        return {**base, "ok": False, "reason": str(exc)[:200] or exc.__class__.__name__}
    return {**base, "ok": True, "count": len(deltas),
            "deltas": [{"primitive": d.primitive, "target_path": d.target_path, "preview": str(d.parameters.get("source") or d.parameters.get("statement") or "")[:MAX_PREVIEW]} for d in deltas]}


def apply_in_memory(operations: list[dict[str, Any]], sources: dict[str, str] | None = None) -> dict[str, Any]:
    """Compile les opérations, exécute le plan Obsidure EN MÉMOIRE sur les sources données et rend les fichiers produits (texte).

    Aucune écriture ici : c'est l'appelant (espace de travail confirmé par la personne) qui décide d'écrire. KX108 reste seul décideur.
    """
    base = {"capability": CAPABILITY, "read_only": True, "authority": "NONE", "kernel_authority": "KX108_ONLY", "applied": False}
    if not isinstance(operations, list) or not operations or len(operations) > MAX_OPERATIONS:
        return {**base, "ok": False, "reason": "OPERATIONS_REQUIRED_1_TO_50"}
    try:
        ops = [SemanticOperation(kind=str(o.get("kind", "")), target_path=str(o.get("target_path", "")), payload=dict(o.get("payload") or {}),
                                 rationale=str(o.get("rationale", "")), operation_id=str(o.get("operation_id", ""))) for o in operations]
        deltas = compile_semantic_operations(ops)
        plan = compile_native_deltas_to_plan(request_id="atelier", spec_id="BRODY_ENGINEERING_SPEC_V1", objective="atelier", deltas=deltas)
        result = execute_native_plan(plan, {str(k): str(v) for k, v in (sources or {}).items()})
    except (NativeSemanticCompileError, AttributeError, TypeError, ValueError, KeyError) as exc:
        return {**base, "ok": False, "reason": str(exc)[:200] or exc.__class__.__name__}
    ok = getattr(result, "status", "") == "PASS"
    return {**base, "ok": ok, "status": str(getattr(result, "status", "")), "errors": [str(e) for e in (getattr(result, "errors", None) or [])][:10],
            "files": {str(k): str(v) for k, v in (getattr(result, "generated_sources", None) or {}).items()} if ok else {}}
