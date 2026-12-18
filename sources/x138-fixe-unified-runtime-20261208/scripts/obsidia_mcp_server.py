#!/usr/bin/env python3
"""OBSIDIA MCP SERVER — expose la stack deterministe comme outils MCP (stdio).

Claude Code appelle ces outils au lieu de lire des fichiers en tokens :
  obsidia_route          verdict pre-inference (IR + gate + level + route)
  obsidia_memory_search  recherche par sens (Shazam 34 arbres + index canonique)
  obsidia_shazam         activation des 34 arbres pour un texte

Contrat adopte depuis 09_MCP_BRIDGE_OBSIDIA_IR (MMONDE) :
  chaque reponse porte non_decision=True, policy_scope=READONLY_CONTEXT,
  et tree_vector quand pertinent. decision_authority = KX108_ONLY.

Chaque appel est logge (append-only) dans audit/obsidia_gateway_usage.jsonl —
donnees MEASURED d'inference evitee.

Stdlib only. Protocole: JSON-RPC 2.0 sur stdio (MCP 2024-11-05).
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "scripts"
AUDIT_LOG = REPO_ROOT / "audit" / "obsidia_gateway_usage.jsonl"

sys.path.insert(0, str(SCRIPTS))
if str(REPO_ROOT) not in sys.path:
    sys.path.append(str(REPO_ROOT))


from export_gateway_memory_index import dominant_trees, words  # noqa: E402
from obsidia_gateway import load_semantic_index, semantic_search  # noqa: E402
import obsidia_gateway_route_decision_v0 as _RD  # noqa: E402

# Native retrieval replaces eager historical index loading.

TOOLS = [
    {
        "name": "obsidia_route",
        "description": ("Verdict pre-inference deterministe d'Obsidia pour une "
                        "requete: intention, couche, gate (DENY/HOLD/CLARIFY/"
                        "ALLOW), niveau d'inference et route. 0 token, 0 reseau."),
        "inputSchema": {"type": "object",
                        "properties": {"query": {"type": "string"}},
                        "required": ["query"]},
    },
    {
        "name": "obsidia_memory_search",
        "description": ("Recherche par sens dans la memoire canonique Obsidia "
                        "(103 entrees MATH_MEMORY_INDEX taguees par les 34 "
                        "arbres MMONDE). Retourne la meilleure entree ou "
                        "no_hit. A utiliser AVANT de lire des fichiers."),
        "inputSchema": {"type": "object",
                        "properties": {"query": {"type": "string"}},
                        "required": ["query"]},
    },
    {
        "name": "obsidia_shazam",
        "description": ("Active les 34 arbres semantiques MMONDE sur un texte "
                        "et retourne les arbres dominants (accents plies, "
                        "mots entiers). Utile pour classer/taguer par sens."),
        "inputSchema": {"type": "object",
                        "properties": {"text": {"type": "string"}},
                        "required": ["text"]},
    },
]

FRAME = {"non_decision": True, "policy_scope": "READONLY_CONTEXT",
         "decision_authority": "KX108_ONLY"}


def _audit(tool: str, preview: str, avoided: bool = True) -> None:
    try:
        entry = {"tool": tool, "request_preview": preview[:120],
                 "model_call_avoided": avoided,
                 "ts": datetime.now(timezone.utc).isoformat(),
                 "source": "OBSIDIA_MCP_SERVER_V1",
                 "decision_authority": "KX108_ONLY"}
        with AUDIT_LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError:
        pass




# T09B244_NATIVE_MCP_MEMORY

def native_mcp_memory_search(query):

    import hashlib

    from brody.memory import (
        build_native_memory_retrieval_snapshot,
    )

    if not isinstance(query, str):

        raise ValueError("MEMORY_QUERY_REQUIRED")

    if not 1 <= len(query) <= 16000:

        raise ValueError(
            "MEMORY_QUERY_BOUND_EXCEEDED"
        )

    # The explicit memory tool request supplies the
    # retrieval purpose. It never grants memory writes.

    snapshot = build_native_memory_retrieval_snapshot(
        query,
        memory_required=True,
        limit=5,
    )

    if not isinstance(snapshot, dict):

        raise ValueError(
            "NATIVE_MEMORY_SNAPSHOT_REQUIRED"
        )

    if (
        snapshot.get("readonly") is not True
        or snapshot.get("decision_authority")
            != "KX108_ONLY"
        or snapshot.get("memory_write") is not False
        or snapshot.get("emits_act") is not False
        or snapshot.get("emits_verdict") is not False
        or snapshot.get("kernel_mutation") is not False
    ):

        raise ValueError(
            "NATIVE_MEMORY_BOUNDARY_REJECTED"
        )

    items = snapshot.get("selected_items")

    if not isinstance(items, list):

        raise ValueError(
            "NATIVE_SELECTED_ITEMS_REQUIRED"
        )

    if len(items) > 5:

        raise ValueError(
            "NATIVE_MEMORY_RESULT_BOUND_EXCEEDED"
        )

    # Preserve native retrieval records, source
    # references and their original classifications.

    encoded = json.dumps(
        items,
        ensure_ascii=False,
        sort_keys=True,
        allow_nan=False,
    ).encode("utf-8")

    if len(encoded) > 262144:

        raise ValueError(
            "NATIVE_MEMORY_PAYLOAD_TOO_LARGE"
        )

    return dict(
        FRAME,
        status=snapshot.get(
            "status",
            snapshot.get("retrieval_status"),
        ),
        hit=bool(items),
        selected_items=items,
        selected_items_count=len(items),
        result_sha256=(
            hashlib.sha256(encoded).hexdigest()
        ),
        source="NATIVE_OBSIDIA_MEMORY_RETRIEVAL",
        memory_write=False,
        kernel_mutation=False,
        execution_authorized=False,
        historical_index_fallback=False,
    )


def native_mcp_cognitive_route(query):

    from brody.cognition import (
        run_cognitive_pipeline,
    )

    if not isinstance(query, str):

        raise ValueError("ROUTING_QUERY_REQUIRED")

    if not 1 <= len(query) <= 16000:

        raise ValueError(
            "ROUTING_QUERY_BOUND_EXCEEDED"
        )

    # Preserve the existing pre-inference gate.
    routing = _RD.build_route_decision(query)

    if not isinstance(routing, dict):

        raise ValueError(
            "PRE_INFERENCE_ROUTE_REQUIRED"
        )

    gate = routing.get("gate_verdict")

    if gate not in (
        "ALLOW", "HOLD", "DENY",
        "BLOCK", "CLARIFY", "MULTI",
    ):

        gate = "HOLD"

    result = dict(
        FRAME,
        ir=routing.get("ir"),
        gate=gate,
        level=routing.get("level"),
        route=routing.get("route_class"),
        reason=routing.get("reason"),
        router_status=routing.get(
            "router_status"
        ),
        fail_closed_hold=(
            routing.get("fail_closed_hold")
        ),
        native_cognitive_context=None,
        sovereign_receipt_verified=False,
        native_route_gate_is_sovereign=False,
        execution_authorized=False,
        kernel_mutation=False,
        memory_write=False,
        emits_act=False,
    )

    # No cognitive work is forced through an
    # already rejected pre-inference route.

    if gate != "ALLOW":

        result["native_cognitive_status"] = (
            "HOLD_PRE_INFERENCE_ROUTE"
        )

        return result

    cognitive = run_cognitive_pipeline(query)

    if not isinstance(cognitive, dict):

        raise ValueError(
            "NATIVE_COGNITIVE_PACKET_REQUIRED"
        )

    # Expose only selected cognitive observations.
    # Do not publish complete internal runtime state.

    context = {}

    for name in (
        "dominant_trees",
        "shazam_output",
        "balance_output",
        "point_cloud_21d",
        "memzum_activation",
        "intent",
    ):

        if name in cognitive:

            context[name] = cognitive[name]

    from dataclasses import (
        is_dataclass,
        asdict,
    )

    from enum import Enum

    def serialize(value):

        if is_dataclass(value):

            return asdict(value)

        if isinstance(value, Enum):

            return value.value

        if hasattr(value, "to_dict"):

            return value.to_dict()

        raise TypeError(
            "UNSUPPORTED_COGNITIVE_VALUE"
        )

    encoded = json.dumps(
        context,
        ensure_ascii=False,
        allow_nan=False,
        default=serialize,
    )

    if len(encoded.encode("utf-8")) > 262144:

        raise ValueError(
            "NATIVE_COGNITIVE_PAYLOAD_TOO_LARGE"
        )

    result["native_cognitive_context"] = (
        json.loads(encoded)
    )

    result["native_cognitive_status"] = (
        "NATIVE_CONTEXT_PRODUCED"
        if context
        else "HOLD_NO_EXPLICIT_COGNITIVE_FIELDS"
    )

    result["gate_overridden"] = False

    return result


def call_tool(name: str, args: dict) -> dict:
    if name == "obsidia_route":

        query = args.get("query")

        result = native_mcp_cognitive_route(
            query
        )

        _audit(name, query, avoided=False)

        return result
    if name == "obsidia_memory_search":

        query = args.get("query")

        result = native_mcp_memory_search(
            query
        )

        _audit(name, query, avoided=False)

        return result
    if name == "obsidia_shazam":

        import math

        from brody.cognition.shazam import shazam

        text = args.get("text")

        if not isinstance(text, str):
            raise ValueError("TEXT_REQUIRED")

        if not 1 <= len(text) <= 16000:
            raise ValueError("TEXT_BOUND_EXCEEDED")

        native = shazam(text)

        if not isinstance(native, dict):
            raise ValueError(
                "NATIVE_SHAZAM_RESULT_REQUIRED"
            )

        activations = native.get("tree_activation")

        if not isinstance(activations, dict):
            raise ValueError(
                "NATIVE_TREE_ACTIVATION_REQUIRED"
            )

        parsed = {}

        for key, value in activations.items():

            if isinstance(key, bool):

                raise ValueError("TREE_ID_INVALID")

            if not isinstance(key, (int, str)):

                raise ValueError("TREE_ID_INVALID")

            tree_id = int(key)

            if tree_id in parsed:

                raise ValueError(
                    "DUPLICATE_TREE_ID"
                )

            if (
                isinstance(value, bool)
                or not isinstance(value, (int, float))
                or not math.isfinite(value)
            ):

                raise ValueError(
                    "TREE_ACTIVATION_INVALID"
                )

            parsed[tree_id] = float(value)

        if set(parsed) == set(range(1, 35)):

            ids = list(range(1, 35))

        elif set(parsed) == set(range(34)):

            ids = list(range(34))

        else:

            raise ValueError(
                "NATIVE_TREE_INDEX_CONTRACT_UNKNOWN"
            )

        # Preserve the actual native scores and IDs.
        # Do not silently shift the tree namespace.

        vector = [parsed[i] for i in ids]

        _audit(name, text)

        return dict(
            FRAME,
            dominant_trees=native.get(
                "dominant_trees"
            ),
            tree_vector=vector,
            tree_ids=ids,
            tree_activation={
                str(i): parsed[i]
                for i in ids
            },
            spectral_hash=native.get(
                "spectral_hash"
            ),
            source="NATIVE_BRODY_SHAZAM",
            execution_authorized=False,
        )
    raise ValueError(f"unknown tool: {name}")


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        rid, method = req.get("id"), req.get("method")
        params = req.get("params") or {}
        result = None
        if method == "initialize":
            result = {"protocolVersion": "2024-11-05",
                      "capabilities": {"tools": {}},
                      "serverInfo": {"name": "obsidia", "version": "1.0.0"}}
        elif method == "notifications/initialized":
            continue  # notification, pas de reponse
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            try:
                out = call_tool(params["name"], params.get("arguments") or {})
                result = {"content": [{"type": "text",
                                       "text": json.dumps(out, ensure_ascii=False)}]}
            except Exception as exc:
                result = {"content": [{"type": "text", "text": f"error: {exc}"}],
                          "isError": True}
        else:
            if rid is None:
                continue
            result = {}
        if rid is not None:
            sys.stdout.write(json.dumps(
                {"jsonrpc": "2.0", "id": rid, "result": result},
                ensure_ascii=False) + "\n")
            sys.stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main())
