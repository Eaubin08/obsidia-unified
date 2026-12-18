"""Obsidure durable observation proof gate. Non-sovereign, fail-closed."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

ROLE = "OBSERVATION"
AUTHORITY = "KX108_ONLY"

def _hold(reason):
    return {
        "status": "LOCAL_HOLD",
        "reason": reason,
        "authority": AUTHORITY,
        "mint_allowed": False,
        "economic_value_certified": False,
        "real_world_actions": 0,
        "gencoin_issued": 0,
    }

def _canonical(value):
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")

def verify_durable_proof(
    *,
    registry_path,
    signed_manifest,
    signature_hex,
    proof_directory,
    expected_action_id,
):
    """Verify producer identity and proof integrity; never authorize execution."""
    try:
        registry = json.loads(Path(registry_path).read_text(encoding="utf-8"))

        if registry.get("production_activated") is not False:
            return _hold("REGISTRY_PRODUCTION_STATE_INVALID")

        roles = registry["roles"]
        identity = roles[ROLE]

        if not isinstance(identity, dict):
            return _hold("IDENTITY_INVALID")

        if identity.get("active") is not True:
            return _hold("PRODUCER_INACTIVE")

        if identity.get("revoked") is not False:
            return _hold("PRODUCER_REVOKED")

        if identity.get("allowed_to_mint") is not False:
            return _hold("ECONOMIC_AUTHORITY_INJECTION")

        if identity.get("allowed_to_authorize") is not False:
            return _hold("SOVEREIGN_AUTHORITY_INJECTION")

        public_key = bytes.fromhex(identity["public_key_hex"])

        if hashlib.sha256(public_key).hexdigest() != identity["fingerprint_sha256"]:
            return _hold("KEY_FINGERPRINT_MISMATCH")

        if not isinstance(signed_manifest, dict):
            return _hold("MANIFEST_INVALID")

        if signed_manifest.get("role") != ROLE:
            return _hold("ROLE_MISMATCH")

        if signed_manifest.get("action_id") != expected_action_id:
            return _hold("ACTION_MISMATCH")

        if (
            not isinstance(expected_action_id, str)
            or not expected_action_id
        ):
            return _hold("ACTION_INVALID")

        if signed_manifest.get("mint_allowed") is not False:
            return _hold("MINT_INJECTION")

        if signed_manifest.get("economic_value_certified") is not False:
            return _hold("ECONOMIC_INJECTION")

        forbidden = {
            "private_key", "authorization", "sovereign_ticket",
            "economic_value_eur", "gencoin_issued",
        }
        if forbidden.intersection(signed_manifest):
            return _hold("FORBIDDEN_AUTHORITY_FIELD")

        hashes = signed_manifest.get("files")
        if not isinstance(hashes, dict) or not hashes:
            return _hold("PROOF_FILES_INVALID")

        root = Path(proof_directory).resolve(strict=True)

        for name, expected_hash in hashes.items():
            if (
                not isinstance(name, str)
                or not name
                or Path(name).is_absolute()
                or ".." in Path(name).parts
                or not isinstance(expected_hash, str)
                or len(expected_hash) != 64
            ):
                return _hold("PROOF_PATH_OR_HASH_INVALID")

            artifact = (root / name).resolve(strict=True)

            if not artifact.is_relative_to(root) or not artifact.is_file():
                return _hold("PROOF_PATH_ESCAPE")

            actual = hashlib.sha256(artifact.read_bytes()).hexdigest()

            if actual != expected_hash:
                return _hold("PROOF_HASH_MISMATCH")

        Ed25519PublicKey.from_public_bytes(public_key).verify(
            bytes.fromhex(signature_hex),
            _canonical(signed_manifest),
        )

    except InvalidSignature:
        return _hold("SIGNATURE_INVALID")
    except Exception:
        return _hold("PROOF_VERIFICATION_FAILED")

    return {
        "status": "LOCAL_TRUSTED_RECEIPT_ONLY",
        "reason": "DURABLE_OBSERVATION_SIGNATURE_VERIFIED",
        "action_id": expected_action_id,
        "role": ROLE,
        "authority": AUTHORITY,
        "proof_integrity_valid": True,
        "execution_independently_authenticated": False,
        "mint_allowed": False,
        "economic_value_certified": False,
        "real_world_actions": 0,
        "gencoin_issued": 0,
    }
