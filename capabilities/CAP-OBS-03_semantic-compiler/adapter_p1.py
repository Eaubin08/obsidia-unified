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
