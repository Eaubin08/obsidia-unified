
"""Explicitly enabled F10 consultation transport.

No external teacher.
No arbitrary operation dispatch.
No caller-supplied filesystem paths.
No permanent memory admission.
"""

from threading import BoundedSemaphore
from hmac import compare_digest
import hashlib
import json
import os

from fastapi import HTTPException, Request
from starlette.concurrency import run_in_threadpool

from brody.linguistic.f10_foundations.native_forge.x138_x144_integration.x144_application_runtime import (
    consume_f10_application_request,
)


ALLOWED = {
    "X60_ANALYZE_LEXICAL_TEXT": {
        "text",
        "language",
        "include_senses",
    },

    "X144_NATIVE_SEMANTIC_CLOSURE": {
        "text",
        "language",
    },

    "X144_NATIVE_SEMANTIC_IR": {
        "text",
        "language",
    },

    "X144_NATIVE_EVENT_SEMANTIC_CHAIN": {
        "text",
        "language",
    },
}

MAX_BODY_BYTES = 16384

MAX_RESPONSE_BYTES = 2 * 1024 * 1024

MAX_TEXT_LENGTH = 2048

_EXECUTION_SLOT = BoundedSemaphore(1)


def _authorize(request):

    if os.environ.get(
        "OBSIDIA_F10_HTTP_ENABLED"
    ) != "1":

        raise HTTPException(
            status_code=404,
            detail="F10_TRANSPORT_DISABLED",
        )

    expected = os.environ.get(
        "OBSIDIA_F10_HTTP_TOKEN", ""
    )

    supplied = request.headers.get(
        "X-Obsidia-F10-Token", ""
    )

    if (
        len(expected) < 32

        or not compare_digest(
            supplied.encode("utf-8"),
            expected.encode("utf-8"),
        )
    ):

        raise HTTPException(
            status_code=403,
            detail="F10_AUTHORIZATION_REQUIRED",
        )


async def _read_request(request):

    chunks = []

    size = 0

    async for chunk in request.stream():

        size += len(chunk)

        if size > MAX_BODY_BYTES:

            raise HTTPException(
                status_code=413,
                detail="F10_BODY_SIZE_LIMIT",
            )

        chunks.append(chunk)

    try:

        payload = json.loads(
            b"".join(chunks).decode("utf-8")
        )

    except (ValueError, UnicodeError):

        raise HTTPException(
            status_code=400,
            detail="INVALID_JSON",
        )

    if not isinstance(payload, dict):

        raise HTTPException(
            status_code=422,
            detail="MAPPING_REQUIRED",
        )

    return payload


def _validate(payload):

    operation = payload.get("operation")

    if (
        not isinstance(operation, str)

        or operation not in ALLOWED
    ):

        raise HTTPException(
            status_code=422,
            detail="OPERATION_NOT_HTTP_ADMITTED",
        )

    unknown = (
        set(payload)
        - ALLOWED[operation]
        - {"operation"}
    )

    if unknown:

        raise HTTPException(
            status_code=422,
            detail="UNKNOWN_REQUEST_FIELDS",
        )

    text = payload.get("text")

    if (
        not isinstance(text, str)

        or not 1 <= len(text) <= MAX_TEXT_LENGTH
    ):

        raise HTTPException(
            status_code=422,
            detail="INVALID_TEXT_LENGTH",
        )

    if payload.get("language") not in {"fr", "en"}:

        raise HTTPException(
            status_code=422,
            detail="LANGUAGE_UNSUPPORTED",
        )

    if (
        "include_senses" in payload

        and type(payload["include_senses"]) is not bool
    ):

        raise HTTPException(
            status_code=422,
            detail="INVALID_INCLUDE_SENSES",
        )

    return payload


def _consume(payload):

    if not _EXECUTION_SLOT.acquire(
        blocking=False
    ):

        raise HTTPException(
            status_code=429,
            detail="F10_CONSUMER_BUSY",
        )

    try:

        result = consume_f10_application_request(
            payload
        )

        if not isinstance(result, dict):

            raise HTTPException(
                status_code=500,
                detail="NATIVE_RESULT_INVALID",
            )

        if result.get("decision_authority") != (
            "KX108_ONLY"
        ):

            raise HTTPException(
                status_code=500,
                detail="NATIVE_AUTHORITY_DIVERGENCE",
            )

        for field in (
            "execution_authorized",
            "memory_write",
            "method_promoted",
            "verified_fact",
        ):

            if result.get(field) is not False:

                raise HTTPException(
                    status_code=500,
                    detail="NATIVE_BOUNDARY_DIVERGENCE",
                )

        # Keep internal error details off the HTTP
        # transport until explicit diagnostic admission.

        if result.get("status") == "HOLD":

            result = {
                "schema": "F10_APPLICATION_RESULT_V1",

                "status": "HOLD",

                "reason": "NATIVE_OPERATION_HELD",

                "operation": payload["operation"],

                "decision_authority": "KX108_ONLY",

                "execution_authorized": False,

                "memory_write": False,

                "method_promoted": False,

                "verified_fact": False,
            }

        raw = json.dumps(
            result,
            sort_keys=True,
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")

        if len(raw) > MAX_RESPONSE_BYTES:

            raise HTTPException(
                status_code=422,
                detail="NATIVE_RESPONSE_SIZE_LIMIT",
            )

        return {

            "schema": "F10_HTTP_RESULT_V1",

            "result": result,

            "result_sha256":
                hashlib.sha256(raw).hexdigest(),

            "transport": "EXISTING_BRODY_API",

            "decision_authority": "KX108_ONLY",

            "execution_authorized": False,

            "memory_write": False,

            "method_promoted": False,

            "verified_fact": False,
        }

    except HTTPException:
        raise

    except Exception:

        raise HTTPException(
            status_code=500,
            detail="NATIVE_F10_INTERNAL_ERROR",
        )

    finally:

        _EXECUTION_SLOT.release()


async def consume_f10_http_request(request: Request):

    _authorize(request)

    payload = await _read_request(request)

    payload = _validate(payload)

    return await run_in_threadpool(
        _consume,
        payload,
    )
