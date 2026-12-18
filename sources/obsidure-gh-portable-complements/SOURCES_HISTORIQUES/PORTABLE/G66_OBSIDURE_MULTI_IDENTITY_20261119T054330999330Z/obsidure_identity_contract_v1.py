"""G66 - Obsidure multi-identity contract.

Identity is not permission.
Signature is not authorization.
KX108 remains the only sovereign authority.
"""
from __future__ import annotations

import re

ROOT_IDENTITY = "OBSIDURE_ID"

ROLE_SCOPES = {
    "OBSIDURE_OBSERVATION": {
        "OBSERVE",
        "MEASURE",
        "REPORT",
    },
    "OBSIDURE_PREFLIGHT": {
        "PROPOSE",
        "SIMULATE",
        "PREFLIGHT_CHECK",
    },
    "OBSIDURE_AUTHORIZED_EXECUTION": {
        "EXECUTION_RECEIPT",
    },
}

_ID = re.compile(r"^[A-Za-z0-9._:-]{1,128}$")

CLAIM_FIELDS = {
    "root_identity",
    "role_identity",
    "execution_id",
    "operation",
    "ticket_id",
    "mint_allowed",
    "economic_value_certified",
}


def validate_identity_claim(claim):
    def hold(reason):
        return {
            "status": "LOCAL_HOLD",
            "reason": reason,
            "authority": "KX108_ONLY",
            "mint_allowed": False,
            "act_allowed": False,
        }

    if not isinstance(claim, dict) or set(claim) != CLAIM_FIELDS:
        return hold("SCHEMA_INVALID")

    if claim["root_identity"] != ROOT_IDENTITY:
        return hold("ROOT_IDENTITY_MISMATCH")

    role = claim["role_identity"]
    if not isinstance(role, str) or role not in ROLE_SCOPES:
        return hold("UNKNOWN_ROLE")

    execution_id = claim["execution_id"]
    if not isinstance(execution_id, str) or not _ID.fullmatch(execution_id):
        return hold("INVALID_EXECUTION_ID")

    if (
        claim["mint_allowed"] is not False
        or claim["economic_value_certified"] is not False
    ):
        return hold("ECONOMIC_AUTHORITY_INJECTION")

    operation = claim["operation"]
    if not isinstance(operation, str) or operation not in ROLE_SCOPES[role]:
        return hold("ROLE_SCOPE_VIOLATION")

    ticket_id = claim["ticket_id"]
    if ticket_id is not None and (
        not isinstance(ticket_id, str)
        or not _ID.fullmatch(ticket_id)
    ):
        return hold("INVALID_TICKET_ID")

    if role == "OBSIDURE_AUTHORIZED_EXECUTION":
        if ticket_id is None:
            return hold("KX108_TICKET_REQUIRED")

        # A ticket identifier is not proof of ticket validity.
        # Never accept caller-declared verification.
        return hold("EXTERNAL_KX108_TICKET_VERIFIER_REQUIRED")

    if ticket_id is not None:
        return hold("TICKET_NOT_ALLOWED_FOR_ROLE")

    return {
        "status": "LOCAL_IDENTITY_CONTRACT_VALID",
        "reason": "NON_SOVEREIGN_ROLE_ONLY",
        "root_identity": ROOT_IDENTITY,
        "role_identity": role,
        "execution_id": execution_id,
        "operation": operation,
        "authority": "KX108_ONLY",
        "mint_allowed": False,
        "act_allowed": False,
        "economic_value_certified": False,
    }
