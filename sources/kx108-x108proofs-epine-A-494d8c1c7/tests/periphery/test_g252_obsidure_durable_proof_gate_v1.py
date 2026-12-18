import hashlib
import json
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

from periphery.agents.obsidure_durable_proof_gate_v1 import verify_durable_proof


def fixture(tmp_path):
    key = Ed25519PrivateKey.generate()
    public = key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw)

    registry = {
        "production_activated": False,
        "roles": {
            "OBSERVATION": {
                "public_key_hex": public.hex(),
                "fingerprint_sha256": hashlib.sha256(public).hexdigest(),
                "active": True,
                "revoked": False,
                "allowed_to_mint": False,
                "allowed_to_authorize": False,
            }
        },
    }

    registry_path = tmp_path / "registry.json"
    registry_path.write_text(json.dumps(registry), encoding="utf-8")

    artifact = tmp_path / "proof.json"
    artifact.write_text('{"safe":true}', encoding="utf-8")

    manifest = {
        "role": "OBSERVATION",
        "action_id": "G252-LOCAL",
        "files": {
            "proof.json": hashlib.sha256(artifact.read_bytes()).hexdigest()
        },
        "mint_allowed": False,
        "economic_value_certified": False,
    }

    def sign(value):
        canonical = json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
        return key.sign(canonical).hex()

    def run(value=None, signature=None, action="G252-LOCAL"):
        selected = manifest if value is None else value
        return verify_durable_proof(
            registry_path=registry_path,
            signed_manifest=selected,
            signature_hex=sign(selected) if signature is None else signature,
            proof_directory=tmp_path,
            expected_action_id=action,
        )

    return registry_path, artifact, manifest, sign, run


def test_valid(tmp_path):
    *_, run = fixture(tmp_path)
    result = run()
    assert result["status"] == "LOCAL_TRUSTED_RECEIPT_ONLY"
    assert result["mint_allowed"] is False


def test_wrong_action(tmp_path):
    *_, run = fixture(tmp_path)
    assert run(action="OTHER")["status"] == "LOCAL_HOLD"


def test_signature_tamper(tmp_path):
    *_, run = fixture(tmp_path)
    assert run(signature="00" * 64)["status"] == "LOCAL_HOLD"


def test_proof_tamper(tmp_path):
    _, artifact, _, _, run = fixture(tmp_path)
    artifact.write_text("FORGED", encoding="utf-8")
    assert run()["reason"] == "PROOF_HASH_MISMATCH"


def test_mint_injection(tmp_path):
    _, _, manifest, sign, run = fixture(tmp_path)
    forged = dict(manifest, mint_allowed=True)
    assert run(value=forged, signature=sign(forged))["status"] == "LOCAL_HOLD"


def test_economic_injection(tmp_path):
    _, _, manifest, sign, run = fixture(tmp_path)
    forged = dict(manifest, economic_value_certified=True)
    assert run(value=forged, signature=sign(forged))["status"] == "LOCAL_HOLD"


def test_role_escalation(tmp_path):
    _, _, manifest, sign, run = fixture(tmp_path)
    forged = dict(manifest, role="EXECUTION")
    assert run(value=forged, signature=sign(forged))["status"] == "LOCAL_HOLD"


def test_revocation(tmp_path):
    registry_path, _, _, _, run = fixture(tmp_path)
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    registry["roles"]["OBSERVATION"]["revoked"] = True
    registry_path.write_text(json.dumps(registry), encoding="utf-8")
    assert run()["reason"] == "PRODUCER_REVOKED"


def test_key_substitution(tmp_path):
    registry_path, _, _, _, run = fixture(tmp_path)
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    registry["roles"]["OBSERVATION"]["public_key_hex"] = "00" * 32
    registry_path.write_text(json.dumps(registry), encoding="utf-8")
    assert run()["reason"] == "KEY_FINGERPRINT_MISMATCH"


def test_path_escape(tmp_path):
    _, _, manifest, sign, run = fixture(tmp_path)
    forged = dict(manifest, files={"../secret": "0" * 64})
    assert run(value=forged, signature=sign(forged))["status"] == "LOCAL_HOLD"
