"""Non-sovereign, explicit opt-in runtime boundary for Obsidure."""

def consume_opt_in_runtime_mission(
    *,
    enabled=False,
    mission_id=None,
    bridge_kwargs=None,
    bridge_consumer=None,
):
    def hold(reason):
        return {
            "status": "LOCAL_HOLD",
            "reason": reason,
            "agent_executed": False,
            "mint_allowed": False,
            "economic_value_certified": False,
            "authority": "KX108_ONLY",
        }

    if enabled is not True:
        return hold("RUNTIME_OPT_IN_DISABLED")

    if not isinstance(mission_id, str) or not mission_id:
        return hold("MISSION_ID_INVALID")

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
        return hold("BRIDGE_INPUT_SCHEMA_INVALID")

    action = bridge_kwargs["action"]
    action_id = getattr(action, "action_id", None)
    manifest = bridge_kwargs["signed_manifest"]

    if action_id != mission_id:
        return hold("MISSION_ACTION_MISMATCH")

    if not isinstance(manifest, dict):
        return hold("SIGNED_MANIFEST_INVALID")

    if manifest.get("action_id") != mission_id:
        return hold("SIGNED_ACTION_MISMATCH")

    if manifest.get("mint_allowed") is not False:
        return hold("MINT_INJECTION")

    if manifest.get("economic_value_certified") is not False:
        return hold("ECONOMIC_INJECTION")

    if bridge_consumer is None:
        from periphery.agents.obsidure_gencoin_runtime_bridge_v1 import (
            consume_signed_native_mission,
        )
        bridge_consumer = consume_signed_native_mission

    if not callable(bridge_consumer):
        return hold("BRIDGE_CONSUMER_INVALID")

    try:
        result = bridge_consumer(**bridge_kwargs)
    except Exception:
        return hold("BRIDGE_EXECUTION_FAILED")

    if not isinstance(result, dict):
        return hold("BRIDGE_RESULT_INVALID")

    if result.get("status") != "CANDIDATE_ONLY":
        return hold("BRIDGE_REFUSED")

    if result.get("agent_executed") is not True:
        return hold("AGENT_EXECUTION_NOT_CONFIRMED")

    if result.get("mint_allowed") is not False:
        return hold("MINT_BOUNDARY_FAILED")

    if result.get("economic_value_certified") is not False:
        return hold("ECONOMIC_BOUNDARY_FAILED")

    if result.get("independent_attestation") is not False:
        return hold("ATTESTATION_BOUNDARY_FAILED")

    receipt_id = result.get("receipt_id")

    if not isinstance(receipt_id, str) or not receipt_id:
        return hold("NATIVE_RECEIPT_ID_MISSING")

    return {
        "status": "CANDIDATE_ONLY",
        "reason": "EXPLICIT_OPT_IN_NATIVE_BRIDGE",
        "action_id": mission_id,
        "receipt_id": receipt_id,
        "agent_executed": True,
        "mint_allowed": False,
        "economic_value_certified": False,
        "independent_attestation": False,
        "runtime_auto_invocation": False,
        "authority": "KX108_ONLY",
    }
