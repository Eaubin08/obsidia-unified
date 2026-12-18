"""P2-D read-only, exact-match canon bridge. Aliases are candidates, not proofs."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from obsidia_native_relation_graph_p2a import SemanticContext

CANON_SCHEMA = "OBSIDIA_REVERSE_OS_INTERLANGUAGE_TRANSDUCTION_V1"
ALIAS_FIELDS = frozenset({"fr", "en", "hanzi", "geometry", "math", "totem"})


def load_canon_readonly(path: str | Path) -> dict:
    path = Path(path)
    raw = path.read_bytes()
    canon = json.loads(raw.decode("utf-8-sig"))
    if (not isinstance(canon, dict) or canon.get("schema") != CANON_SCHEMA
            or canon.get("authority", {}).get("decision_authority") != "KX108_ONLY"
            or canon.get("authority", {}).get("readonly") is not True
            or not isinstance(canon.get("concepts"), list)):
        raise ValueError("INTERLANGUAGE_CANON_CONTRACT_FAILURE")
    ids: set[str] = set()
    for item in canon["concepts"]:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"]:
            raise ValueError("INTERLANGUAGE_CONCEPT_INVALID")
        if item["id"] in ids:
            raise ValueError("INTERLANGUAGE_DUPLICATE_CONCEPT_ID")
        ids.add(item["id"])
    return {"canon": canon, "sha256": hashlib.sha256(raw).hexdigest(), "path": str(path.resolve())}


def canonical_alias_candidates(loaded: dict, *, field: str, value: str) -> list[dict]:
    if field not in ALIAS_FIELDS or not isinstance(value, str) or not value.strip():
        raise ValueError("INTERLANGUAGE_INVALID_ALIAS_REQUEST")
    candidates = []
    for item in loaded["canon"]["concepts"]:
        alias = item.get(field)
        if isinstance(alias, str) and alias.strip().casefold() == value.strip().casefold():
            candidates.append({"concept_id": item["id"], "alias_field": field,
                               "status": "CANON_ALIAS_CANDIDATE_ONLY"})
    return candidates


def propose_canon_relation_context(
    loaded: dict, *, concept_id: str, source_field: str, target_field: str,
) -> SemanticContext:
    if source_field not in ALIAS_FIELDS or target_field not in ALIAS_FIELDS:
        raise ValueError("INTERLANGUAGE_UNSUPPORTED_REPRESENTATION")
    matches = [x for x in loaded["canon"]["concepts"] if x["id"] == concept_id]
    if len(matches) != 1:
        raise ValueError("INTERLANGUAGE_CONCEPT_NOT_FOUND")
    entry = matches[0]
    src, dst = entry.get(source_field), entry.get(target_field)
    if not isinstance(src, str) or not src.strip() or not isinstance(dst, str) or not dst.strip():
        raise ValueError("INTERLANGUAGE_REPRESENTATION_UNAVAILABLE")
    domain = entry.get("domain")
    domains = ",".join(domain) if isinstance(domain, list) else str(domain or "unknown")
    return SemanticContext(
        source_representation=src,
        target_representation=dst,
        source_language=source_field,
        target_language=target_field,
        domain=domains,
        method="READONLY_CANON_ALIAS_PROJECTION",
        provenance=f"sha256:{loaded['sha256']}:concept:{concept_id}",
        fidelity_status="UNVERIFIED",
    )
