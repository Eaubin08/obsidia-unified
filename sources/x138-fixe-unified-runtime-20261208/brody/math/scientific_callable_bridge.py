"""Read-only connection between historical contracts
and existing native scientific source declarations.

No dynamic import from memory.
No execution authorization or automatic promotion.
"""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

BINDINGS = Path(__file__).with_name(
    "scientific_callable_bindings.json"
)


def load_bindings():

    data = json.loads(
        BINDINGS.read_text(encoding="utf-8")
    )

    if data.get("schema") != "OBSIDIA_SCIENTIFIC_BINDINGS_V1":
        raise ValueError("SCIENTIFIC_BINDINGS_SCHEMA_INVALID")

    return data


def resolve_method_contract(method_id, *, registry_sha256=None):

    matches = [
        item
        for item in load_bindings()["bindings"]
        if item["method_id"] == method_id
        and (
            registry_sha256 is None
            or item["registry_sha256"] == registry_sha256
        )
    ]

    if not matches:
        return {
            "status": "HOLD_METHOD_NOT_RESOLVED",
            "method_id": method_id,
            "execution_authorized": False,
        }

    explicit_version = registry_sha256 is not None

    distinct_contracts = {
        json.dumps(
            item["historical_contract"],
            sort_keys=True,
            ensure_ascii=False,
        )
        for item in matches
    }

    distinct_callables = {
        item["resolved_callable"]
        for item in matches
    }

    version_isolated = (
        explicit_version
        and len(distinct_contracts) == 1
        and len(distinct_callables) == 1
    )

    blocking_statuses = [
        item["status"]
        for item in matches
        if item["status"].startswith("HOLD")
        and not (
            version_isolated
            and item["status"]
                == "HOLD_HISTORICAL_CONTRACT_DIVERGENCE"
        )
    ]

    if blocking_statuses:
        return {
            "status": "HOLD_CONTRACT_DIVERGENCE",
            "method_id": method_id,
            "candidates": matches,
            "execution_authorized": False,
        }

    verified = []

    for item in matches:

        from .scientific_registry_reader import read_registry

        historical = read_registry(
            item["registry_sha256"]
        )

        expected_contract = item["historical_contract"]

        stack = [historical]
        found = False

        while stack:
            node = stack.pop()

            if isinstance(node, dict):
                if node == expected_contract:
                    found = True
                    break
                stack.extend(node.values())

            elif isinstance(node, list):
                stack.extend(node)

        if not found:
            return {
                "status": "HOLD_HISTORICAL_CONTRACT_NOT_FOUND",
                "method_id": method_id,
                "execution_authorized": False,
            }

        source = item["local_source"]

        p = (
            ROOT / source["source_path"]
        ).resolve(strict=True)

        if ROOT not in p.parents:
            raise ValueError("LOCAL_SOURCE_PATH_ESCAPE")

        actual = hashlib.sha256(
            p.read_bytes()
        ).hexdigest()

        if actual != source["source_sha256"]:
            return {
                "status": "HOLD_LOCAL_SOURCE_CHANGED",
                "method_id": method_id,
                "execution_authorized": False,
            }

        verified.append(item)

    return {
        "status": (
            "EXPLICIT_HISTORICAL_VERSION_RESOLVED"
            if version_isolated
            else "LOCAL_SOURCE_RESOLVED"
        ),
        "method_id": method_id,
        "registry_sha256": registry_sha256,
        "historical_equivalence_proven": False,
        "contracts": verified,
        "runtime_verified": False,
        "preconditions_satisfied": False,
        "execution_authorized": False,
        "advisory_only": True,
        "decision_authority": "KX108_ONLY",
    }


def scientific_binding_summary():

    data = load_bindings()

    return {
        "native_source_functions": len(data["catalog"]),
        "historical_bindings": len(data["bindings"]),
        "unresolved": len(data["unresolved"]),
        "runtime_execution_proven": False,
        "decision_authority": "KX108_ONLY",
    }


def resolve_obsidure_scientific_inputs(
    method_requests,
    *,
    scientific_context=None,
):
    """Prepare source-bound scientific inputs for engineering.

    This function does not execute historical methods,
    create patches, authorize actions or promote memory.
    """

    if not isinstance(method_requests, (list, tuple)):
        raise ValueError("METHOD_REQUESTS_REQUIRED")

    if len(method_requests) > 32:
        raise ValueError("METHOD_REQUEST_BOUND_EXCEEDED")

    if scientific_context is not None:

        if not isinstance(scientific_context, dict):
            raise ValueError("SCIENTIFIC_CONTEXT_INVALID")

        if (
            scientific_context.get("advisory_only") is not True
            or scientific_context.get("decision_authority")
                != "KX108_ONLY"
            or scientific_context.get("memory_write") is not False
            or scientific_context.get("emits_act") is not False
        ):
            raise ValueError("SCIENTIFIC_CONTEXT_AUTHORITY_INVALID")

    resolved = []
    held = []

    for request in method_requests:

        if isinstance(request, str):

            method_id = request
            registry_sha256 = None

        elif isinstance(request, dict):

            method_id = request.get("method_id")
            registry_sha256 = request.get("registry_sha256")

        else:

            held.append({
                "status": "HOLD_INVALID_METHOD_REQUEST",
            })
            continue

        if not isinstance(method_id, str) or not method_id.strip():

            held.append({
                "status": "HOLD_METHOD_ID_REQUIRED",
            })
            continue

        try:

            result = resolve_method_contract(
                method_id,
                registry_sha256=registry_sha256,
            )

        except (ValueError, OSError, KeyError) as exc:

            held.append({
                "method_id": method_id,
                "status": "HOLD_SOURCE_RESOLUTION_ERROR",
                "reason": str(exc),
            })
            continue

        if result.get("status") not in (
            "LOCAL_SOURCE_RESOLVED",
            "EXPLICIT_HISTORICAL_VERSION_RESOLVED",
        ):

            held.append(result)
            continue

        resolved.append({
            "method_id": method_id,
            "resolution": result,
            "source_available": True,
            "preconditions_satisfied": False,
            "runtime_verified": False,
            "execution_authorized": False,
        })

    return {
        "schema_version": "OBSIDURE_SCIENTIFIC_INPUTS_V1",
        "status": (
            "SCIENTIFIC_INPUT_CANDIDATES_AVAILABLE"
            if resolved
            else "HOLD_NO_RESOLVED_SCIENTIFIC_INPUT"
        ),
        "resolved_methods": resolved,
        "held_methods": held,
        "scientific_context": scientific_context,
        "resolved_count": len(resolved),
        "held_count": len(held),
        "advisory_only": True,
        "decision_authority": "KX108_ONLY",
        "memory_write": False,
        "emits_act": False,
        "patch_created": False,
        "execution_authorized": False,
        "auto_promotion": False,
    }
