"""Non-sovereign durable mission journal around Obsidure runtime V2."""

import hashlib
import json

from periphery.agents.obsidure_mission_commit_guard_v1 import (
    consume_prepared_mission,
)
from periphery.agents.obsidure_runtime_native_integration_v2 import (
    execute_bound_runtime_mission,
)


def _hold(reason):
    return {
        "status": "LOCAL_HOLD",
        "reason": reason,
        "agent_executed": False,
        "mint_allowed": False,
        "economic_value_certified": False,
        "independent_attestation": False,
        "authority": "KX108_ONLY",
    }


def execute_durable_runtime_mission(
    *,
    database,
    mission_id,
    capability,
    proof_target,
    payload,
    bridge_kwargs,
    enabled=False,
    runtime_adapter=None,
    native_gate=None,
):
    """Reserve a durable mission before invoking runtime V2.

    A PREPARED state after a crash requires manual reconciliation.
    It is never automatically retried.
    """
    if enabled is not True:
        return _hold("DURABLE_RUNTIME_DISABLED")

    if not isinstance(mission_id, str) or not mission_id:
        return _hold("MISSION_ID_INVALID")

    if not isinstance(bridge_kwargs, dict):
        return _hold("BRIDGE_INPUT_INVALID")

    action = bridge_kwargs.get("action")
    manifest = bridge_kwargs.get("signed_manifest")

    if getattr(action, "action_id", None) != mission_id:
        return _hold("MISSION_ACTION_MISMATCH")

    if not isinstance(manifest, dict):
        return _hold("SIGNED_MANIFEST_INVALID")

    if manifest.get("action_id") != mission_id:
        return _hold("SIGNED_ACTION_MISMATCH")

    if manifest.get("mint_allowed") is not False:
        return _hold("MINT_INJECTION")

    if manifest.get("economic_value_certified") is not False:
        return _hold("ECONOMIC_INJECTION")

    try:
        canonical = json.dumps(
            manifest,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError):
        return _hold("MANIFEST_CANONICALIZATION_FAILED")

    manifest_digest = hashlib.sha256(canonical).hexdigest()

    receipt_id = hashlib.sha256(
        b"OBSIDURE_DURABLE_RUNTIME_V1\\0"
        + mission_id.encode("utf-8")
        + b"\\0"
        + bytes.fromhex(manifest_digest)
    ).hexdigest()

    def consumer():
        return execute_bound_runtime_mission(
            enabled=True,
            mission_id=mission_id,
            capability=capability,
            proof_target=proof_target,
            payload=payload,
            bridge_kwargs=bridge_kwargs,
            runtime_adapter=runtime_adapter,
            native_gate=native_gate,
        )

    try:
        result = consume_prepared_mission(
            database=database,
            receipt_id=receipt_id,
            action_id=mission_id,
            consumer=consumer,
        )
    except Exception:
        return _hold("DURABLE_RUNTIME_JOURNAL_FAILED")

    if not isinstance(result, dict):
        return _hold("DURABLE_RUNTIME_RESULT_INVALID")

    if result.get("status") != "CANDIDATE_ONLY":
        return _hold("DURABLE_RUNTIME_REFUSED")

    if result.get("mint_allowed") is not False:
        return _hold("DURABLE_RUNTIME_MINT_BOUNDARY")

    if result.get("economic_value_certified") is not False:
        return _hold("DURABLE_RUNTIME_ECONOMIC_BOUNDARY")

    return {
        "status": "CANDIDATE_ONLY",
        "reason": "DURABLE_RUNTIME_MISSION_COMMITTED",
        "action_id": mission_id,
        "receipt_id": receipt_id,
        "manifest_sha256": manifest_digest,
        "agent_executed": True,
        "mint_allowed": False,
        "economic_value_certified": False,
        "independent_attestation": False,
        "authority": "KX108_ONLY",
    }
