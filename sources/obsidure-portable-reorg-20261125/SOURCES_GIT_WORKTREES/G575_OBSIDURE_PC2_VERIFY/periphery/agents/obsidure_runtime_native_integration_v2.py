"""Explicit Obsidure runtime/native bridge V2.

The legacy runtime's verified flag is not execution attestation.
No minting, economic certification or sovereign authorization.
"""

import hashlib
import json


def _canonical(value):
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


def execute_bound_runtime_mission(
    *,
    enabled=False,
    mission_id=None,
    capability=None,
    proof_target=None,
    payload=None,
    bridge_kwargs=None,
    runtime_adapter=None,
    native_gate=None,
):
    def hold(reason):
        return {
            "status": "LOCAL_HOLD",
            "reason": reason,
            "agent_executed": False,
            "mint_allowed": False,
            "economic_value_certified": False,
            "independent_attestation": False,
            "authority": "KX108_ONLY",
        }

    if enabled is not True:
        return hold("RUNTIME_OPT_IN_DISABLED")

    if not isinstance(mission_id, str) or not mission_id:
        return hold("MISSION_ID_INVALID")

    if not isinstance(capability, str) or not capability:
        return hold("CAPABILITY_INVALID")

    if not isinstance(proof_target, str) or not proof_target:
        return hold("PROOF_TARGET_INVALID")

    if not isinstance(payload, dict):
        return hold("PAYLOAD_INVALID")

    required = {
        "registry_path",
        "signed_manifest",
        "signature_hex",
        "proof_directory",
        "replay_database",
        "action",
        "native_outcome",
        "work_evidence",
        "journal_path",
    }

    if not isinstance(bridge_kwargs, dict) or set(bridge_kwargs) != required:
        return hold("BRIDGE_SCHEMA_INVALID")

    action = bridge_kwargs["action"]
    manifest = bridge_kwargs["signed_manifest"]

    if getattr(action, "action_id", None) != mission_id:
        return hold("MISSION_ACTION_MISMATCH")

    if not isinstance(manifest, dict):
        return hold("SIGNED_MANIFEST_INVALID")

    if manifest.get("action_id") != mission_id:
        return hold("SIGNED_ACTION_MISMATCH")

    if manifest.get("mint_allowed") is not False:
        return hold("MINT_INJECTION")

    if manifest.get("economic_value_certified") is not False:
        return hold("ECONOMIC_INJECTION")

    try:
        manifest_hash = hashlib.sha256(_canonical(manifest)).hexdigest()
    except (TypeError, ValueError):
        return hold("MANIFEST_CANONICALIZATION_FAILED")

    if runtime_adapter is None:
        from scripts.providers.obsidure_runtime_receipt_adapter_v1 import (
            ObsidureRuntimeReceiptAdapter,
        )
        runtime_adapter = ObsidureRuntimeReceiptAdapter()

    if not callable(getattr(runtime_adapter, "execute_with_receipt", None)):
        return hold("RUNTIME_ADAPTER_INVALID")

    # Runtime first: its failure must not consume the native replay receipt.
    try:
        runtime = runtime_adapter.execute_with_receipt(
            mission_id=mission_id,
            capability=capability,
            proof_target=proof_target,
            payload=payload,
        )
    except Exception:
        return hold("RUNTIME_PREFLIGHT_FAILED")

    if not isinstance(runtime, dict):
        return hold("RUNTIME_RESULT_INVALID")

    runtime_result = runtime.get("result")
    runtime_receipt = runtime.get("receipt")

    if not isinstance(runtime_result, dict):
        return hold("RUNTIME_RESULT_INVALID")

    if not isinstance(runtime_receipt, dict):
        return hold("RUNTIME_RECEIPT_INVALID")

    runtime_id = runtime_result.get("runtime_id")

    if not isinstance(runtime_id, str) or not runtime_id:
        return hold("RUNTIME_ID_INVALID")

    if runtime_result.get("mission_id") != mission_id:
        return hold("RUNTIME_MISSION_MISMATCH")

    if runtime_result.get("provider_id") != "obsidure":
        return hold("RUNTIME_PROVIDER_MISMATCH")

    if runtime_receipt.get("invocation_id") != mission_id:
        return hold("RECEIPT_ACTION_MISMATCH")

    if runtime_receipt.get("provider_id") != "obsidure":
        return hold("RECEIPT_PROVIDER_MISMATCH")

    if runtime_receipt.get("result_ref") != runtime_id:
        return hold("RECEIPT_RESULT_MISMATCH")

    forbidden_true = (
        "decision_authority",
        "execution_authority",
        "memory_write",
        "kernel_mutation",
        "emits_act",
    )

    if any(runtime_result.get(key) is not False for key in forbidden_true):
        return hold("RUNTIME_AUTHORITY_BOUNDARY_FAILED")

    if native_gate is None:
        from periphery.agents.obsidure_runtime_opt_in_gate_v1 import (
            consume_opt_in_runtime_mission,
        )
        native_gate = consume_opt_in_runtime_mission

    if not callable(native_gate):
        return hold("NATIVE_GATE_INVALID")

    try:
        native = native_gate(
            enabled=True,
            mission_id=mission_id,
            bridge_kwargs=bridge_kwargs,
        )
    except Exception:
        return hold("NATIVE_GATE_EXCEPTION")

    if not isinstance(native, dict):
        return hold("NATIVE_RESULT_INVALID")

    if native.get("status") != "CANDIDATE_ONLY":
        return hold("NATIVE_GATE_REFUSED")

    if (
        native.get("action_id") != mission_id
        or native.get("agent_executed") is not True
        or native.get("mint_allowed") is not False
        or native.get("economic_value_certified") is not False
        or native.get("independent_attestation") is not False
    ):
        return hold("NATIVE_BOUNDARY_FAILED")

    receipt_id = native.get("receipt_id")

    if (
        not isinstance(receipt_id, str)
        or len(receipt_id) != 64
        or any(c not in "0123456789abcdef" for c in receipt_id)
    ):
        return hold("NATIVE_RECEIPT_INVALID")

    bound_receipt = {
        "schema": "OBSIDURE_RUNTIME_NATIVE_BOUND_RECEIPT_V2",
        "mission_id": mission_id,
        "runtime_id": runtime_id,
        "native_receipt_id": receipt_id,
        "signed_manifest_sha256": manifest_hash,
        "runtime_receipt": runtime_receipt,
        "runtime_validated": True,
        "execution_verified": False,
        "independent_attestation": False,
        "mint_allowed": False,
        "economic_value_certified": False,
        "authority": "KX108_ONLY",
    }

    try:
        bound_hash = hashlib.sha256(
            _canonical(bound_receipt)
        ).hexdigest()
    except (TypeError, ValueError):
        return hold("BOUND_RECEIPT_INVALID")

    return {
        "status": "CANDIDATE_ONLY",
        "reason": "RUNTIME_RECEIPT_BOUND_TO_NATIVE_CANDIDATE",
        "action_id": mission_id,
        "receipt_id": receipt_id,
        "bound_receipt": bound_receipt,
        "bound_receipt_sha256": bound_hash,
        "runtime_validated": True,
        "execution_verified": False,
        "agent_executed": True,
        "runtime_auto_invocation": False,
        "independent_attestation": False,
        "mint_allowed": False,
        "economic_value_certified": False,
        "authority": "KX108_ONLY",
    }
