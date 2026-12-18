"""
Canonical RED test suite for Phase E3-H Forensic Defect Resolution.

Verifies the two forensic defects:
- E3-H1: Nonce store corruption must be strictly fail-closed (no re-acceptance of nonces).
- E3-H2: Key revocation must be durably persisted and survive process restarts and env reloads.

10 Targeted Tests:
1. Truncated JSONL line after consumption.
2. Syntactically invalid JSON line.
3. Incomplete nonce schema.
4. Read failure on nonce store.
5. Failure of fsync() during nonce persistence.
6. Revocation survives simulated process restart.
7. Revocation survives environment variable reload.
8. Corrupted revocation store fails-closed.
9. Unknown nonce with healthy store passes.
10. Authorized source with active key allows and executes.
"""

from __future__ import annotations

import json
import os
import sys
import time
import uuid
from pathlib import Path
from unittest.mock import patch

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[2]
for _p in (str(_REPO_ROOT), str(_REPO_ROOT / "scripts"), str(Path(__file__).resolve().parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from sigma.contracts import EcomState
from obsidia_governed_runtime_cycle_v1 import run_governed_runtime_cycle
from scripts.providers.canonical_runtime_receipt_flow_v1 import CanonicalRuntimeReceiptFlow
from _r7_domain_fixtures import action_for
from periphery.ecom_attestation import (
    clear_ecom_key_registry,
    consume_ecom_nonce,
    extract_ecom_metrics,
    get_ecom_source_key,
    load_ecom_consumed_nonces,
    register_ecom_source_key,
    revoke_ecom_source_key,
    sign_ecom_attestation,
    verify_ecom_attestation,
)

AGENT_ID = "DATA_PURITY_AGENT"
TEST_KEY = b"test-key-pos-gateway-alpha-32b-ok"


class DomainProvider:
    def __init__(self, domain: str = "ecom"):
        self.domain = domain
        self.invocations = 0

    def __call__(self, **kwargs):
        self.invocations += 1
        return {"runtime_id": f"runtime-r7-{self.domain}", "provider": f"{self.domain}_provider"}


@pytest.fixture
def rig(tmp_path):
    flow = CanonicalRuntimeReceiptFlow()
    providers = {"ecom": DomainProvider("ecom")}
    flow.register_provider("ecom_provider", providers["ecom"])
    nonce_store = str(tmp_path / "ecom_test_nonces.jsonl")
    rev_store = str(tmp_path / "ecom_test_revocations.jsonl")
    return {
        "flow": flow,
        "providers": providers,
        "ctx_dir": tmp_path / "agent_contexts",
        "dec_dir": tmp_path / "kx108_decisions",
        "nonce_store": nonce_store,
        "revocation_store": rev_store,
        "tmp_path": tmp_path,
    }


@pytest.fixture(autouse=True)
def setup_keys():
    clear_ecom_key_registry()
    register_ecom_source_key("pos_gateway_alpha", TEST_KEY)
    yield
    clear_ecom_key_registry()


def nominal_metrics():
    return {
        "traffic_quality": 0.85,
        "basket_intent_score": 0.9,
        "stock_ok": True,
        "margin_rate": 0.35,
        "roas": 3.2,
        "customer_trust": 0.9,
        "conversion_readiness": 0.88,
        "fulfillment_risk": 0.1,
        "intent_conflict_score": 0.05,
        "checkout_friction_score": 0.1,
        "merchant_policy_score": 0.95,
        "order_value": 299.0,
        "x108_compliance_rate": 0.98,
    }


def run_domain(rig, domain, state, action_id, attestation=None):
    if attestation is not None:
        setattr(state, "attestation", attestation)
    setattr(state, "_nonce_store_path", rig["nonce_store"])
    setattr(state, "_revocation_store_path", rig["revocation_store"])
    return run_governed_runtime_cycle(
        AGENT_ID,
        action_for(domain, action_id),
        state,
        execution_surface=rig["flow"],
        mission_id=f"mission-{action_id}",
        provider_id=f"{domain}_provider",
        capability="analysis",
        execution_payload={"domain": domain},
        agent_context_store_dir=rig["ctx_dir"],
        decision_store_dir=rig["dec_dir"],
    )


# ── Test 1: Ligne JSONL tronquée après consommation (E3-H1) ─────────────────


def test_e3h1_truncated_jsonl_line_fails_closed(rig):
    """
    E3-H1.1: A truncated line in the nonce store must NOT be silently skipped.
    It must render the storage untrusted and fail-closed into HOLD.
    Existing data must remain untouched.
    """
    metrics = nominal_metrics()
    store = rig["nonce_store"]

    # Write a valid consumed nonce line, followed by a truncated line
    with open(store, "w", encoding="utf-8") as fh:
        fh.write(json.dumps({"nonce": "valid-consumed-1", "session_id": "s1", "source_id": "pos_gateway_alpha", "consumed_at": 1000.0}) + "\n")
        fh.write('{"nonce": "truncated-nonce-entry-partial\n')

    initial_content = Path(store).read_text(encoding="utf-8")

    # Attestation attempting to evaluate with corrupted store
    att = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="s-test-trunc",
        nonce="fresh-nonce-001",
        metrics=metrics,
    )

    status, reason, _ = verify_ecom_attestation(
        att, metrics, "s-test-trunc", nonce_store_path=store, revocation_store_path=rig["revocation_store"]
    )
    assert status == "INVALID"
    assert "NONCE_STORE_CORRUPTED" in reason

    state = EcomState(session_id="s-test-trunc", **metrics)
    result = run_domain(rig, "ecom", state, "act_trunc", attestation=att)
    assert result.x108_gate == "HOLD"
    assert result.execution_authorized is False

    # Store must not have been deleted or truncated automatically
    assert Path(store).read_text(encoding="utf-8") == initial_content


# ── Test 2: Ligne JSON syntaxiquement invalide (E3-H1) ───────────────────────


def test_e3h2_malformed_json_syntax_fails_closed(rig):
    """
    E3-H1.2: Syntactically malformed JSON in the nonce store must fail-closed.
    """
    metrics = nominal_metrics()
    store = rig["nonce_store"]
    with open(store, "w", encoding="utf-8") as fh:
        fh.write("{malformed json line here}\n")

    att = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="s-test-malformed",
        nonce="fresh-nonce-002",
        metrics=metrics,
    )

    status, reason, _ = verify_ecom_attestation(
        att, metrics, "s-test-malformed", nonce_store_path=store, revocation_store_path=rig["revocation_store"]
    )
    assert status == "INVALID"
    assert "NONCE_STORE_CORRUPTED" in reason


# ── Test 3: Schéma de nonce incomplet (E3-H1) ────────────────────────────────


def test_e3h3_incomplete_nonce_schema_fails_closed(rig):
    """
    E3-H1.3: An entry with valid JSON syntax but invalid schema (missing required fields)
    must fail-closed into HOLD.
    """
    metrics = nominal_metrics()
    store = rig["nonce_store"]
    with open(store, "w", encoding="utf-8") as fh:
        # Missing consumed_at and source_id
        fh.write(json.dumps({"nonce": "valid-syntax-bad-schema"}) + "\n")

    att = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="s-test-schema",
        nonce="fresh-nonce-003",
        metrics=metrics,
    )

    status, reason, _ = verify_ecom_attestation(
        att, metrics, "s-test-schema", nonce_store_path=store, revocation_store_path=rig["revocation_store"]
    )
    assert status == "INVALID"
    assert "NONCE_STORE_CORRUPTED" in reason


# ── Test 4: Échec de lecture du registre (E3-H1) ─────────────────────────────


def test_e3h4_read_failure_on_nonce_store_fails_closed(rig):
    """
    E3-H1.4: An I/O read failure (e.g. PermissionError) on the nonce store
    must fail-closed into HOLD.
    """
    metrics = nominal_metrics()
    store = rig["nonce_store"]
    Path(store).write_text(json.dumps({"nonce": "n1", "session_id": "s1", "source_id": "pos_gateway_alpha", "consumed_at": 100.0}) + "\n")

    att = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="s-test-io",
        nonce="fresh-nonce-004",
        metrics=metrics,
    )

    with patch("builtins.open", side_effect=PermissionError("Simulated access denied")):
        status, reason, _ = verify_ecom_attestation(
            att, metrics, "s-test-io", nonce_store_path=store, revocation_store_path=rig["revocation_store"]
        )
        assert status == "INVALID"
        assert "NONCE_STORE_CORRUPTED" in reason or "READ" in reason


# ── Test 5: Échec de fsync() (E3-H1) ─────────────────────────────────────────


def test_e3h5_fsync_failure_causes_conservative_refusal(rig):
    """
    E3-H1.5: If fsync() fails during nonce consumption, the transaction must
    be refused conservatorily into HOLD without marking the nonce consumed.
    """
    metrics = nominal_metrics()
    store = rig["nonce_store"]
    nonce = "fsync-fail-nonce-001"

    att = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="s-test-fsync",
        nonce=nonce,
        metrics=metrics,
    )

    with patch("os.fsync", side_effect=OSError("Disk hardware sync error")):
        status, reason, _ = verify_ecom_attestation(
            att, metrics, "s-test-fsync", nonce_store_path=store, revocation_store_path=rig["revocation_store"]
        )
        assert status == "INVALID"
        assert "NONCE_PERSISTENCE_FAILED" in reason


# ── Test 6: Révocation puis redémarrage simulé (E3-H2) ───────────────────────


def test_e3h6_revocation_survives_simulated_process_restart(rig):
    """
    E3-H2.1: Key revocation must be written to durable persistent storage
    and survive a simulated process restart (clearing memory caches).
    """
    metrics = nominal_metrics()
    rev_store = rig["revocation_store"]

    att = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="s-test-rev-restart",
        nonce=f"nonce-rev-restart-{uuid.uuid4().hex[:8]}",
        metrics=metrics,
    )

    # Revoke persistently
    ok = revoke_ecom_source_key(
        "pos_gateway_alpha", key_id="k1", reason="compromised_terminal", store_path=rev_store
    )
    assert ok is True

    # Simulate restart by clearing in-memory registries and re-registering the key
    clear_ecom_key_registry()
    register_ecom_source_key("pos_gateway_alpha", TEST_KEY)

    # Verification must STILL fail because revocation is on disk
    status, reason, _ = verify_ecom_attestation(
        att, metrics, "s-test-rev-restart",
        nonce_store_path=rig["nonce_store"],
        revocation_store_path=rev_store,
    )
    assert status == "INVALID"
    assert "SOURCE_KEY_REVOKED" in reason or "REVOKED" in reason


# ── Test 7: Révocation puis rechargement depuis l'environnement (E3-H2) ───────


def test_e3h7_revocation_survives_env_reload(rig, monkeypatch):
    """
    E3-H2.2: A key that has been persistently revoked must NOT become valid again
    even if loaded or reloaded from environment variables.
    """
    metrics = nominal_metrics()
    rev_store = rig["revocation_store"]

    revoke_ecom_source_key("pos_gateway_alpha", key_id="k1", reason="compromised", store_path=rev_store)

    # Re-inject key into environment
    clear_ecom_key_registry()
    monkeypatch.setenv("OBSIDIA_ECOM_KEY_POS_GATEWAY_ALPHA", TEST_KEY.decode("utf-8"))

    # Key lookup must return None because it is persistently revoked
    k = get_ecom_source_key("pos_gateway_alpha", key_id="k1", revocation_store_path=rev_store)
    assert k is None, "Revoked key must not be returned even if present in environment!"

    att = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="s-test-env-rev",
        nonce=f"nonce-env-rev-{uuid.uuid4().hex[:8]}",
        metrics=metrics,
        secret_key=TEST_KEY,
    )
    status, reason, _ = verify_ecom_attestation(
        att, metrics, "s-test-env-rev",
        nonce_store_path=rig["nonce_store"],
        revocation_store_path=rev_store,
    )
    assert status == "INVALID"
    assert "REVOKED" in reason


# ── Test 8: Registre de révocation corrompu (E3-H2) ──────────────────────────


def test_e3h8_corrupted_revocation_store_fails_closed(rig):
    """
    E3-H2.3: If the persistent revocation store is corrupted (malformed JSON or truncated),
    the system must fail-closed: no attestation verification may succeed.
    """
    metrics = nominal_metrics()
    rev_store = rig["revocation_store"]
    with open(rev_store, "w", encoding="utf-8") as fh:
        fh.write('{"revocation_id": "corrupted-truncated-line\n')

    att = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="s-test-rev-corrupt",
        nonce=f"nonce-rev-corrupt-{uuid.uuid4().hex[:8]}",
        metrics=metrics,
    )

    status, reason, _ = verify_ecom_attestation(
        att, metrics, "s-test-rev-corrupt",
        nonce_store_path=rig["nonce_store"],
        revocation_store_path=rev_store,
    )
    assert status == "INVALID"
    assert "REVOCATION_STORE_CORRUPTED" in reason


# ── Test 9: Nonce inconnu avec registre sain (E3-H1/H2) ───────────────────────


def test_e3h9_unknown_nonce_healthy_store_passes(rig):
    """
    E3-H1/H2: When both stores are healthy and nonce is unknown, verification succeeds
    and nonce is durably persisted.
    """
    metrics = nominal_metrics()
    nonce = f"nonce-healthy-{uuid.uuid4().hex[:12]}"
    att = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="s-healthy",
        nonce=nonce,
        metrics=metrics,
    )

    status, reason, _ = verify_ecom_attestation(
        att, metrics, "s-healthy",
        nonce_store_path=rig["nonce_store"],
        revocation_store_path=rig["revocation_store"],
    )
    assert status == "VERIFIED"
    assert reason == "ATTESTATION_VALID"

    # Second check must detect replay
    records = load_ecom_consumed_nonces(rig["nonce_store"])
    assert nonce in records


# ── Test 10: Source autorisée avec clé active permet ALLOW et exécution ──────


def test_e3h10_authorized_source_active_key_attestation_allows_and_executes(rig):
    """
    E3-H: Complete end-to-end integration: an authorized source with an active (unrevoked)
    key and healthy persistent stores reaches ALLOW, authorizes provider execution,
    and completes receipt under governed runtime.
    """
    metrics = nominal_metrics()
    att = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="s-e2e-e3h",
        nonce=f"nonce-e2e-{uuid.uuid4().hex[:12]}",
        metrics=metrics,
    )

    state = EcomState(session_id="s-e2e-e3h", **metrics)
    result = run_domain(rig, "ecom", state, "act_e3h_nominal", attestation=att)

    assert result.x108_gate == "ALLOW"
    assert result.execution_authorized is True
    assert result.provider_invoked is True
    assert rig["providers"]["ecom"].invocations == 1
    assert result.receipt is not None
    assert result.receipt["status"] == "COMPLETED"
    assert result.decision_record_verified is True
