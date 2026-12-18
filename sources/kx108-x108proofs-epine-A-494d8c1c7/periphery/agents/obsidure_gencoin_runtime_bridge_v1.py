"""Explicit Obsidure ? Gencoin runtime bridge.

No automatic invocation, no sovereign authority, no mint.
The producer must supply a complete signed native proof.
"""

from periphery.agents.gencoin_persistent_replay_adapter_v1 import (
    run_with_persistent_native_proof,
)


def consume_signed_native_mission(
    *,
    registry_path,
    signed_manifest,
    signature_hex,
    proof_directory,
    replay_database,
    action,
    native_outcome,
    work_evidence,
    journal_path,
):
    def hold(reason):
        return {
            "status": "LOCAL_HOLD",
            "reason": reason,
            "agent_executed": False,
            "mint_allowed": False,
            "economic_value_certified": False,
            "authority": "KX108_ONLY",
            "freeze": "HOLD",
        }

    if (
        action is None
        or native_outcome is None
        or not isinstance(work_evidence, dict)
        or not isinstance(signed_manifest, dict)
        or not isinstance(signature_hex, str)
        or not signature_hex
    ):
        return hold("SIGNED_NATIVE_INPUTS_INCOMPLETE")

    result = run_with_persistent_native_proof(
        registry_path=registry_path,
        signed_manifest=signed_manifest,
        signature_hex=signature_hex,
        proof_directory=proof_directory,
        replay_database=replay_database,
        action=action,
        native_outcome=native_outcome,
        work_evidence=work_evidence,
        journal_path=journal_path,
    )

    if not isinstance(result, dict):
        return hold("NATIVE_CONSUMER_RESULT_INVALID")

    if result.get("status") != "CANDIDATE_ONLY":
        return hold("NATIVE:" + str(result.get("reason", "UNKNOWN")))

    if (
        result.get("agent_executed") is not True
        or result.get("mint_allowed") is not False
        or result.get("economic_value_certified") is not False
    ):
        return hold("NON_SOVEREIGN_BOUNDARY_FAILED")

    return {
        "status": "CANDIDATE_ONLY",
        "reason": "EXPLICIT_OBSIDURE_GENCOIN_RUNTIME_BRIDGE",
        "action_id": result["action_id"],
        "receipt_id": result["receipt_id"],
        "agent_executed": True,
        "mint_allowed": False,
        "economic_value_certified": False,
        "independent_attestation": False,
        "authority": "KX108_ONLY",
        "freeze": "HOLD",
    }
