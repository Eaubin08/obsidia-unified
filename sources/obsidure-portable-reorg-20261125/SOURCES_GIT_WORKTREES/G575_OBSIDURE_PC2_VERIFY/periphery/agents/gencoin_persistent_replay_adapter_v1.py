"""Obsidure durable native replay adapter. Non-sovereign, manual invocation."""

import hashlib
import json
from pathlib import Path

from periphery.agents.obsidure_replay_guard_v1 import consume_once
from periphery.agents.obsidure_durable_proof_gate_v1 import verify_durable_proof
from periphery.agents.gencoin_value_agent import run_with_measured_work


def run_with_persistent_native_proof(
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
        }

    action_id = getattr(action, "action_id", None)

    if not isinstance(action_id, str) or not action_id:
        return hold("ACTION_INVALID")

    if not isinstance(signed_manifest, dict):
        return hold("MANIFEST_INVALID")

    if not isinstance(work_evidence, dict):
        return hold("WORK_EVIDENCE_INVALID")

    if signed_manifest.get("action_id") != action_id:
        return hold("ACTION_MISMATCH")

    if work_evidence.get("action_id") != action_id:
        return hold("WORK_ACTION_MISMATCH")

    def canonical(value):
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")

    try:
        root = Path(proof_directory).resolve(strict=True)
        journal = Path(journal_path).resolve(strict=True)

        if journal != (root / "world_bus.jsonl").resolve(strict=True):
            return hold("JOURNAL_PATH_MISMATCH")

        files = signed_manifest["files"]

        if not isinstance(files, dict):
            return hold("SIGNED_FILES_INVALID")

        expected_journal_hash = files["world_bus.jsonl"]
        expected_work_hash = files["measured_work.json"]

        if hashlib.sha256(journal.read_bytes()).hexdigest() != expected_journal_hash:
            return hold("JOURNAL_HASH_MISMATCH")

        if hashlib.sha256(canonical(work_evidence)).hexdigest() != expected_work_hash:
            return hold("WORK_HASH_MISMATCH")

        receipt_id = hashlib.sha256(canonical({
            "action_id": action_id,
            "manifest": signed_manifest,
            "signature": signature_hex,
        })).hexdigest()

    except (OSError, ValueError, KeyError, TypeError):
        return hold("PROOF_BINDING_INVALID")

    def verifier():
        return verify_durable_proof(
            registry_path=registry_path,
            signed_manifest=signed_manifest,
            signature_hex=signature_hex,
            proof_directory=proof_directory,
            expected_action_id=action_id,
        )

    def consumer():
        return run_with_measured_work(
            action,
            native_outcome,
            work_evidence,
            journal_path,
        )

    result = consume_once(
        replay_database,
        receipt_id,
        action_id,
        verifier,
        consumer,
    )

    if result.get("status") != "CANDIDATE_ONLY":
        return hold("REPLAY_GATE:" + result.get("reason", "UNKNOWN"))

    if (
        result.get("mint_allowed") is not False
        or result.get("economic_value_certified") is not False
    ):
        return hold("ECONOMIC_BOUNDARY_FAILED")

    return {
        "status": "CANDIDATE_ONLY",
        "reason": "DURABLE_NATIVE_REPLAY_CONSUMED",
        "action_id": action_id,
        "receipt_id": receipt_id,
        "agent_executed": True,
        "independent_attestation": False,
        "mint_allowed": False,
        "economic_value_certified": False,
        "authority": "KX108_ONLY",
        "freeze": "HOLD",
    }
