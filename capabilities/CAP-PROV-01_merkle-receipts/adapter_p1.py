"""Adaptateur P1 de CAP-PROV-01 : scelle une liste d'éléments dans une racine Merkle, en LECTURE SEULE, sans autorité.

Utilise `build_merkle_root` d'origine (audit_merkle.py). Ne lit aucun fichier, n'écrit rien, n'appelle aucun réseau.
Une racine n'est pas une décision : elle prouve seulement que ces éléments, dans cet ordre, donnent cette empreinte.
"""
from __future__ import annotations

import hashlib
import sys
from pathlib import Path
from typing import Any

_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from audit_merkle import build_merkle_root  # noqa: E402

CAPABILITY = "CAP-PROV-01"
MAX_ITEMS = 200
MAX_CHARS = 5000


def _envelope(**values: Any) -> dict[str, Any]:
    return {"capability": CAPABILITY, "read_only": True, "authority": "NONE", "kernel_authority": "KX108_ONLY", **values}


def merkle_seal(items: list[str], expected_root: str | None = None) -> dict[str, Any]:
    if not isinstance(items, list) or not items:
        return _envelope(ok=False, reason="NO_ITEMS")
    if len(items) > MAX_ITEMS:
        return _envelope(ok=False, reason="TOO_MANY_ITEMS", max_items=MAX_ITEMS)
    texts = [str(item) for item in items]
    if any(len(text) > MAX_CHARS for text in texts):
        return _envelope(ok=False, reason="ITEM_TOO_LONG", max_chars=MAX_CHARS)
    leaves = [hashlib.sha256(text.encode("utf-8")).hexdigest() for text in texts]
    root = build_merkle_root(leaves)
    expected = (expected_root or "").strip().lower() or None
    return _envelope(ok=True, count=len(leaves), leaves=leaves, merkle_root=root,
                     expected_root=expected, matches=(root == expected) if expected else None,
                     note="Un changement d'un seul caractère ou de l'ordre change la racine. La racine ne décide rien.")
