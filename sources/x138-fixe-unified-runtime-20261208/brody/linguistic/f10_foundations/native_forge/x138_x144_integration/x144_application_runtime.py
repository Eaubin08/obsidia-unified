
"""Application-facing entry for native F10 operations.

This module does not expose a network listener.
The existing application transport may consume it.
No automatic execution or persistent admission.
"""

from copy import deepcopy
import hashlib
import json

from brody.learning.native_grammar_construction import (
    consume_native_grammar_construction,
)


def _digest(value):

    return hashlib.sha256(
        json.dumps(
            value,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
    ).hexdigest()


def _hold(reason, **details):

    return {
        "schema": "F10_APPLICATION_RESULT_V1",

        "status": "HOLD",

        "reason": reason,

        **details,

        "decision_authority": "KX108_ONLY",

        "execution_authorized": False,

        "memory_write": False,

        "method_promoted": False,

        "verified_fact": False,
    }


def consume_f10_application_request(request):

    if not isinstance(request, dict):

        return _hold(
            "NATIVE_REQUEST_MAPPING_REQUIRED"
        )

    try:

        encoded = json.dumps(
            request,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")

        if len(encoded) > 2 * 1024 * 1024:

            return _hold(
                "NATIVE_REQUEST_SIZE_LIMIT"
            )

        operation = request.get(
            "operation"
        )

        if (
            not isinstance(operation, str)

            or not operation
        ):

            return _hold(
                "NATIVE_OPERATION_REQUIRED"
            )

        request_hash = _digest(request)

        result = consume_native_grammar_construction(
            deepcopy(request)
        )

        if not isinstance(result, dict):

            return _hold(
                "NATIVE_RESULT_MAPPING_REQUIRED"
            )

        if result.get("status") == "HOLD":

            return _hold(

                result.get(
                    "reason",
                    "NATIVE_OPERATION_HOLD",
                ),

                operation=operation,

                request_sha256=request_hash,

                native_result=result,
            )

        if result.get("decision_authority") != (
            "KX108_ONLY"
        ):

            return _hold(
                "NATIVE_AUTHORITY_DIVERGENCE"
            )

        for field in (
            "execution_authorized",
            "memory_write",
            "method_promoted",
            "verified_fact",
            "emits_act",
        ):

            if result.get(field) is True:

                return _hold(
                    "NATIVE_BOUNDARY_CONFLICT",

                    field=field,
                )

        return {

            "schema":
                "F10_APPLICATION_RESULT_V1",

            "status":
                "NATIVE_RESULT_RETURNED",

            "operation":
                operation,

            "request_sha256":
                request_hash,

            "native_result":
                result,

            "native_result_sha256":
                _digest(result),

            "native_consumer_invoked":
                True,

            "independent_functional_certification":
                False,

            "external_teacher_called_by_bridge":
                False,

            "decision_authority":
                "KX108_ONLY",

            "execution_authorized":
                False,

            "memory_write":
                False,

            "method_promoted":
                False,

            "verified_fact":
                False,
        }

    except Exception as exc:

        return _hold(

            type(exc).__name__,

            detail=str(exc)[:2048],
        )
