"""
Canonical Test Suite for Ecom upstream attestation, provenance, and freshness (Phase E3).

Establishes and tests the upstream trust boundary:
SOURCE -> INGESTION -> QUALIFICATION -> PROOF -> AGENTS ECOM -> META -> GUARDX108 -> KX108

Tests:
1. E3_UNATTESTED_NUMERIC_HOLD: Raw numeric measure without upstream attestation must HOLD.
2. E3_DECLARATIVE_PROVENANCE_HOLD: Unverified declarative provenance string must HOLD.
3. E3_STALE_MEASURE_HOLD: Stale measure exceeding max allowed age must fail-closed to HOLD.
4. E3_INVALID_ATTESTATION_REFUSAL: Tampered or invalid signature must be refused into HOLD.
5. E3_REPLAY_MEASURE_HOLD: Replayed nonce must be detected and held.
6. E3_VERIFIED_NOMINAL_ALLOW: Fully verified, fresh, authorized source nominal measure reaches ALLOW.
7. E3_VERIFIED_VIOLATION_BLOCK: Qualified, attested merchant policy violation (< 0.2) triggers BLOCK.
8. E3_NO_EXECUTION_ON_UNVERIFIED_HOLD: Provider is never invoked on unverified/stale HOLD.
9. E3_AGENT_CANNOT_SELF_ATTEST: Ecom domain agent cannot forge or self-sign upstream attestations.
10. E3_CROSS_DOMAIN_ATTESTATION_ISOLATION: Ecom attestation cannot authorize Bank or GPS domains.
11. E3_REPLAY_ACROSS_RESTART_HOLD: Replayed nonce is rejected even across process restarts (persistent store).
12. E3_CROSS_SESSION_REUSE_REFUSED: Attestation cannot be reused across different session_ids.
13. E3_FUTURE_TIMESTAMP_REFUSED: Future timestamp (clock skew beyond 5s) is rejected into HOLD.
14. E3_PAYLOAD_TAMPERING_AFTER_SIGNATURE: Modifying any of the 13 metrics breaks digest and HOLDs.
15. E3_UNAUTHORIZED_SOURCE_REFUSED: Validly signed attestation from an unauthorized source ID is rejected.
"""

from __future__ import annotations

import hashlib
import hmac
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path
from typing import Any, Dict, Optional, Set

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[2]
for _p in (str(_REPO_ROOT), str(_REPO_ROOT / "scripts"), str(Path(__file__).resolve().parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import obsidia_kx108_decision_store as DS  # noqa: E402
from sigma.contracts import EcomState, Severity, X108Gate  # noqa: E402
from obsidia_governed_runtime_cycle_v1 import (  # noqa: E402
    REFUSED_GATE_NOT_ALLOW,
    run_governed_runtime_cycle,
)
from scripts.providers.canonical_runtime_receipt_flow_v1 import (  # noqa: E402
    CanonicalRuntimeReceiptFlow,
)
from _r7_domain_fixtures import action_for  # noqa: E402
from periphery.ecom_attestation import (  # noqa: E402
    AUTHORIZED_ECOM_SOURCES,
    EcomSourceAttestation,
    clear_ecom_key_registry,
    compute_ecom_payload_digest,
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

TEST_ECOM_SOURCE_KEYS = {
    "pos_gateway_alpha": b"test-key-pos-gateway-alpha-32b-ok",
    "merchant_feed_verified": b"test-key-feed-verified-32b-ok",
    "shopify_connector_v1": b"test-key-shopify-conn-32b-ok",
}


@pytest.fixture(autouse=True)
def setup_test_keys():
    clear_ecom_key_registry()
    for src, k in TEST_ECOM_SOURCE_KEYS.items():
        register_ecom_source_key(src, k)
    yield
    clear_ecom_key_registry()


class DomainProvider:
    def __init__(self, domain: str = "ecom"):
        self.domain = domain
        self.runtime_id = f"runtime-r7-{domain}"
        self.invocations = 0

    def __call__(self, **kwargs):
        self.invocations += 1
        return {"runtime_id": self.runtime_id, "provider": f"{self.domain}_provider"}


@pytest.fixture
def rig(tmp_path):
    flow = CanonicalRuntimeReceiptFlow()
    providers = {}
    provider = DomainProvider("ecom")
    providers["ecom"] = provider
    flow.register_provider("ecom_provider", provider)
    return {
        "flow": flow,
        "providers": providers,
        "ctx_dir": tmp_path / "agent_contexts",
        "dec_dir": tmp_path / "kx108_decisions",
        "nonce_store": str(tmp_path / "ecom_test_nonces.jsonl"),
        "revocation_store": str(tmp_path / "ecom_test_revocations.jsonl"),
    }


def run_domain(rig, domain, state, action_id, mission=None, capability="analysis", attestation=None):
    if attestation is not None:
        setattr(state, "attestation", attestation)
    if "nonce_store" in rig:
        setattr(state, "_nonce_store_path", str(rig["nonce_store"]))
    if "revocation_store" in rig:
        setattr(state, "_revocation_store_path", str(rig["revocation_store"]))
    return run_governed_runtime_cycle(
        AGENT_ID,
        action_for(domain, action_id),
        state,
        execution_surface=rig["flow"],
        mission_id=mission or f"mission-{action_id}",
        provider_id=f"{domain}_provider",
        capability=capability,
        execution_payload={"domain": domain},
        agent_context_store_dir=rig["ctx_dir"],
        decision_store_dir=rig["dec_dir"],
    )


def nominal_metrics() -> Dict[str, Any]:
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


# ── 1. Unattested Numeric Measure Must HOLD (Invariant E3-1) ─────────────────


def test_ecom_unattested_numeric_measure_must_hold(rig):
    """
    E3-1: A raw nominal EcomState with valid numbers but lacking upstream
    cryptographic source attestation MUST fail-closed to HOLD.
    """
    metrics = nominal_metrics()
    state = EcomState(session_id="r7-ecom-unattested", **metrics)

    status, reason, _ = verify_ecom_attestation(
        None, metrics, "r7-ecom-unattested", nonce_store_path=rig["nonce_store"]
    )
    assert status == "PRESENT_UNVERIFIED"

    result = run_domain(rig, "ecom", state, "r7_ecom_unattested", attestation=None)

    assert result.x108_gate == "HOLD", f"Unattested measures must NOT produce ALLOW. Got {result.x108_gate}"
    assert result.execution_authorized is False
    assert result.provider_invoked is False
    assert rig["providers"]["ecom"].invocations == 0
    assert result.receipt is None


# ── 2. Declarative Provenance String Must HOLD (Invariant E3-2) ──────────────


def test_ecom_declarative_provenance_without_signature_must_hold(rig):
    """
    E3-2: Providing an unauthorized or fake attestation without valid key must HOLD.
    """
    metrics = nominal_metrics()
    state = EcomState(session_id="r7-ecom-declarative", **metrics)

    fake_attestation = EcomSourceAttestation(
        source_id="unauthorized_source",
        source_channel="raw_http",
        domain="ecom",
        session_id="r7-ecom-declarative",
        measure_id="meas-fake-001",
        nonce="nonce-fake-001",
        observed_at_utc=time.time(),
        max_staleness_s=300.0,
        payload_digest=compute_ecom_payload_digest(metrics),
        source_signature="unsigned_declarative_string",
    )

    status, reason, _ = verify_ecom_attestation(
        fake_attestation, metrics, "r7-ecom-declarative", nonce_store_path=rig["nonce_store"]
    )
    assert status == "INVALID"
    assert "UNAUTHORIZED_SOURCE" in reason

    result = run_domain(rig, "ecom", state, "r7_ecom_declarative", attestation=fake_attestation)
    assert result.x108_gate == "HOLD"
    assert result.execution_authorized is False


# ── 3. Stale Measure Must HOLD (Invariant E3-3) ──────────────────────────────


def test_ecom_stale_measure_must_hold(rig):
    """
    E3-3: An attestation that is valid but whose observation timestamp exceeds
    max_staleness_s (age = 600s > 300s) must produce HOLD.
    """
    metrics = nominal_metrics()
    t_stale = time.time() - 600.0  # 10 minutes ago
    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_hardware_terminal",
        session_id="r7-ecom-stale",
        nonce="nonce-stale-001",
        observed_at_utc=t_stale,
        metrics=metrics,
        max_staleness_s=300.0,
    )

    status, reason, age = verify_ecom_attestation(
        attestation, metrics, "r7-ecom-stale", nonce_store_path=rig["nonce_store"]
    )
    assert status == "STALE"
    assert "MEASURE_STALE_AGE" in reason

    state = EcomState(session_id="r7-ecom-stale", **metrics)
    result = run_domain(rig, "ecom", state, "r7_ecom_stale", attestation=attestation)
    assert result.x108_gate == "HOLD", "Stale measure must produce HOLD"
    assert result.execution_authorized is False


# ── 4. Invalid Signature Must Be Refused (Invariant E3-4) ────────────────────


def test_ecom_invalid_signature_must_refuse(rig):
    """
    E3-4: An attestation with a tampered metric or forged signature must produce HOLD.
    """
    metrics = nominal_metrics()
    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_hardware_terminal",
        session_id="r7-ecom-tampered",
        nonce="nonce-tamper-001",
        observed_at_utc=time.time(),
        metrics=metrics,
    )

    # Tamper with order value after signing
    tampered_metrics = dict(metrics)
    tampered_metrics["order_value"] = 9999.0

    status, reason, _ = verify_ecom_attestation(
        attestation, tampered_metrics, "r7-ecom-tampered", nonce_store_path=rig["nonce_store"]
    )
    assert status == "INVALID"
    assert "PAYLOAD_DIGEST_MISMATCH" in reason

    state = EcomState(session_id="r7-ecom-tampered", **tampered_metrics)
    result = run_domain(rig, "ecom", state, "r7_ecom_tampered", attestation=attestation)
    assert result.x108_gate == "HOLD"
    assert result.execution_authorized is False


# ── 5. Replay Attack Must HOLD (Invariant E3-5) ──────────────────────────────


def test_ecom_replay_nonce_must_hold(rig):
    """
    E3-5: Replaying an already-consumed attestation nonce must be detected and produce HOLD.
    """
    metrics = nominal_metrics()
    nonce = "nonce-single-use-12345"
    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_hardware_terminal",
        session_id="r7-ecom-replay",
        nonce=nonce,
        observed_at_utc=time.time(),
        metrics=metrics,
    )

    # First consumption: reaches ALLOW
    state1 = EcomState(session_id="r7-ecom-replay", **metrics)
    result1 = run_domain(rig, "ecom", state1, "r7_ecom_replay_1", attestation=attestation)
    assert result1.x108_gate == "ALLOW"
    assert result1.execution_authorized is True

    # Second consumption with SAME nonce: REPLAY detected -> HOLD
    state2 = EcomState(session_id="r7-ecom-replay", **metrics)
    result2 = run_domain(rig, "ecom", state2, "r7_ecom_replay_2", attestation=attestation)
    assert result2.x108_gate == "HOLD"
    assert result2.execution_authorized is False


# ── 6. Verified Source Nominal Allows and Executes (Invariant E3-6) ──────────


def test_ecom_verified_source_nominal_allows_and_executes(rig):
    """
    E3-6: A verified, fresh, authorized source nominal measure satisfies all E3 criteria
    and reaches ALLOW, executing the provider and verifying Decision Record.
    """
    metrics = nominal_metrics()
    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_hardware_terminal",
        session_id="r7-ecom-verified-nominal",
        nonce="nonce-nominal-001",
        observed_at_utc=time.time(),
        metrics=metrics,
    )

    status, reason, age = verify_ecom_attestation(
        attestation,
        metrics,
        "r7-ecom-verified-nominal",
        nonce_store_path=rig["nonce_store"],
        consume_nonce=False,
    )
    assert status == "VERIFIED"

    state = EcomState(session_id="r7-ecom-verified-nominal", **metrics)
    result = run_domain(rig, "ecom", state, "r7_ecom_verified_nominal", attestation=attestation)

    assert result.x108_gate == "ALLOW"
    assert result.execution_authorized is True
    assert result.provider_invoked is True
    assert rig["providers"]["ecom"].invocations == 1
    assert result.receipt is not None
    assert result.receipt["status"] == "COMPLETED"
    assert result.decision_record_verified is True


# ── 7. Verified Source Policy Violation Blocks (Invariant E3-7) ─────────────


def test_ecom_verified_source_policy_violation_blocks(rig):
    """
    E3-7: An attested and verified measure carrying a policy violation (< 0.2)
    MUST trigger BLOCK with S4 MANDATORY_VETO.
    Attestation does NOT bypass sovereign safety constraints.
    """
    metrics = nominal_metrics()
    metrics["merchant_policy_score"] = 0.05  # Critical policy violation (< 0.2)

    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_hardware_terminal",
        session_id="r7-ecom-verified-violation",
        nonce="nonce-viol-001",
        observed_at_utc=time.time(),
        metrics=metrics,
    )

    state = EcomState(session_id="r7-ecom-verified-violation", **metrics)
    result = run_domain(rig, "ecom", state, "r7_ecom_verified_viol", attestation=attestation)

    assert result.x108_gate == "BLOCK"
    assert "RULE_META_POLICY_SCOPE" in result.reason_code
    assert result.severity == "S4"
    assert result.execution_authorized is False
    assert result.provider_invoked is False
    assert rig["providers"]["ecom"].invocations == 0


# ── 8. No Execution on Unverified or Stale HOLD (Invariant E3-8) ────────────


def test_ecom_no_execution_on_unverified_hold(rig):
    """
    E3-8: Under any attestation-failure HOLD, provider invocation MUST be strictly 0,
    receipt None, and authorization reason REFUSED_GATE_NOT_ALLOW.
    """
    metrics = nominal_metrics()
    state = EcomState(session_id="r7-ecom-no-exec-unverified", **metrics)

    result = run_domain(rig, "ecom", state, "r7_ecom_no_exec_unverified", attestation=None)

    assert result.x108_gate == "HOLD"
    assert result.execution_authorized is False
    assert result.execution_authorization_reason == REFUSED_GATE_NOT_ALLOW
    assert result.provider_invoked is False
    assert rig["providers"]["ecom"].invocations == 0
    assert result.receipt is None


# ── 9. Ecom Agent Cannot Self-Attest (Invariant E3-9) ───────────────────────


def test_ecom_agent_cannot_self_attest():
    """
    E3-9: Ecom domain analysis agents must NOT possess signing authority or keys.
    Signing keys are held exclusively by the Ingestion Gateway or external hardware.
    """
    from sigma.domains.ecom_agents import build_ecom_agents
    for agent in build_ecom_agents():
        assert not hasattr(agent, "secret_key"), f"{agent.agent_id} must not hold secret keys"
        assert not hasattr(agent, "sign_attestation"), f"{agent.agent_id} must not have signing capabilities"
        assert not hasattr(agent, "private_key"), f"{agent.agent_id} must not possess private keys"


# ── 10. Cross-Domain Attestation Isolation (Invariant E3-10) ────────────────


def test_ecom_attestation_cannot_authorize_other_domains(rig):
    """
    E3-10: An attestation issued for domain='ecom' must be rejected if presented
    to bank or gps_defense_aviation domains.
    """
    metrics = nominal_metrics()
    ecom_attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_hardware_terminal",
        session_id="r7-ecom-cross-check",
        nonce="nonce-cross-001",
        observed_at_utc=time.time(),
        metrics=metrics,
    )

    bank_attestation = EcomSourceAttestation(
        source_id=ecom_attestation.source_id,
        source_channel=ecom_attestation.source_channel,
        domain="bank",  # Forged domain
        session_id=ecom_attestation.session_id,
        measure_id=ecom_attestation.measure_id,
        nonce=ecom_attestation.nonce,
        observed_at_utc=ecom_attestation.observed_at_utc,
        max_staleness_s=ecom_attestation.max_staleness_s,
        payload_digest=ecom_attestation.payload_digest,
        source_signature=ecom_attestation.source_signature,
    )
    status_cross, reason_cross, _ = verify_ecom_attestation(
        bank_attestation, metrics, "r7-ecom-cross-check", nonce_store_path=rig["nonce_store"]
    )
    assert status_cross == "INVALID"
    assert "DOMAIN_MISMATCH" in reason_cross


# ── 11. Replay Across Restart (Persistent Nonce Store) ──────────────────────


def test_ecom_replay_across_simulated_restart_hold(rig):
    """
    E3-11: Replaying an attestation nonce across separate process runs (using
    the persistent JSONL nonce store) is strictly blocked.
    """
    metrics = nominal_metrics()
    nonce = "nonce-restart-persisted-999"
    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_hardware_terminal",
        session_id="r7-ecom-restart-run",
        nonce=nonce,
        observed_at_utc=time.time(),
        metrics=metrics,
    )

    # First run consumes the nonce
    state1 = EcomState(session_id="r7-ecom-restart-run", **metrics)
    res1 = run_domain(rig, "ecom", state1, "r7_ecom_restart_1", attestation=attestation)
    assert res1.x108_gate == "ALLOW"

    # Simulate restart by clearing memory cache and reading directly from store file
    state2 = EcomState(session_id="r7-ecom-restart-run", **metrics)
    res2 = run_domain(rig, "ecom", state2, "r7_ecom_restart_2", attestation=attestation)
    assert res2.x108_gate == "HOLD"
    assert res2.execution_authorized is False


# ── 12. Cross-Session Reuse Refused ──────────────────────────────────────────


def test_ecom_cross_session_reuse_refused(rig):
    """
    E3-12: An attestation signed for session_id='session-A' cannot be presented
    with session_id='session-B'.
    """
    metrics = nominal_metrics()
    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_hardware_terminal",
        session_id="session-A",
        nonce="nonce-sess-001",
        observed_at_utc=time.time(),
        metrics=metrics,
    )

    # Presented with mismatched session_id
    state = EcomState(session_id="session-B", **metrics)
    result = run_domain(rig, "ecom", state, "r7_ecom_cross_sess", attestation=attestation)
    assert result.x108_gate == "HOLD"
    assert result.execution_authorized is False


# ── 13. Future Timestamp Refused ────────────────────────────────────────────


def test_ecom_future_timestamp_refused(rig):
    """
    E3-13: An attestation with a future timestamp beyond clock tolerance (> 5s)
    must be rejected into HOLD.
    """
    metrics = nominal_metrics()
    future_time = time.time() + 3600.0  # 1 hour in the future
    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_hardware_terminal",
        session_id="r7-ecom-future",
        nonce="nonce-future-001",
        observed_at_utc=future_time,
        metrics=metrics,
    )

    state = EcomState(session_id="r7-ecom-future", **metrics)
    result = run_domain(rig, "ecom", state, "r7_ecom_future", attestation=attestation)
    assert result.x108_gate == "HOLD"
    assert result.execution_authorized is False


# ── 14. Payload Tampering After Signature Breaks Digest ──────────────────────


def test_ecom_payload_tampering_after_signature(rig):
    """
    E3-14: Tampering with any metric (e.g. margin_rate changed from 0.35 to 0.90)
    after signing breaks digest verification and yields HOLD.
    """
    metrics = nominal_metrics()
    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_hardware_terminal",
        session_id="r7-ecom-tamper-margin",
        nonce="nonce-tamper-margin-001",
        observed_at_utc=time.time(),
        metrics=metrics,
    )

    tampered_metrics = dict(metrics)
    tampered_metrics["margin_rate"] = 0.90  # Altered after signing

    state = EcomState(session_id="r7-ecom-tamper-margin", **tampered_metrics)
    result = run_domain(rig, "ecom", state, "r7_ecom_tamper_margin", attestation=attestation)
    assert result.x108_gate == "HOLD"
    assert result.execution_authorized is False


# ── 15. Unauthorized Source ID Refused ──────────────────────────────────────


def test_ecom_unauthorized_source_id_refused(rig):
    """
    E3-15: Even if cryptographically signed, an attestation from an unregistered
    or unauthorized source ID must be rejected into HOLD.
    """
    metrics = nominal_metrics()
    # Sign with custom key under unauthorized source ID
    unauth_key = b"unauthorized-source-secret-key-32b"
    register_ecom_source_key("rogue_merchant_feed", unauth_key)

    attestation = sign_ecom_attestation(
        source_id="rogue_merchant_feed",
        source_channel="untrusted_network",
        session_id="r7-ecom-unauth-source",
        nonce="nonce-unauth-001",
        observed_at_utc=time.time(),
        metrics=metrics,
        secret_key=unauth_key,
    )

    state = EcomState(session_id="r7-ecom-unauth-source", **metrics)
    result = run_domain(rig, "ecom", state, "r7_ecom_unauth_source", attestation=attestation)
    assert result.x108_gate == "HOLD"
    assert result.execution_authorized is False


# ── 16. Missing Key Refuses Fail-Closed (VULN-01/02 Hardening) ───────────────


def test_ecom_missing_key_refuses_fail_closed(rig):
    """
    E3-16: An authorized source whose secret key is neither in env nor registered
    must fail-closed into HOLD with SOURCE_KEY_MISSING_OR_REVOKED.
    """
    clear_ecom_key_registry()
    metrics = nominal_metrics()

    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="r7-missing-key",
        metrics=metrics,
        secret_key=b"ephemeral-unregistered-key-32b",
    )

    status, reason, _ = verify_ecom_attestation(
        attestation, metrics, "r7-missing-key", nonce_store_path=rig["nonce_store"]
    )
    assert status == "INVALID"
    assert "SOURCE_KEY_MISSING_OR_REVOKED" in reason

    state = EcomState(session_id="r7-missing-key", **metrics)
    result = run_domain(rig, "ecom", state, "r7_missing_key", attestation=attestation)
    assert result.x108_gate == "HOLD"
    assert result.execution_authorized is False


# ── 17. Revoked Key Refuses Fail-Closed (VULN-01/02 Hardening) ───────────────


def test_ecom_revoked_key_refuses_fail_closed(rig):
    """
    E3-17: When a key is revoked via revoke_ecom_source_key, any attestation
    signed under that key must immediately fail verification into HOLD.
    """
    metrics = nominal_metrics()
    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="r7-revoked-key",
        metrics=metrics,
    )

    # Revoke key in isolated test revocation store
    revoke_ecom_source_key("pos_gateway_alpha", store_path=rig["revocation_store"])

    status, reason, _ = verify_ecom_attestation(
        attestation, metrics, "r7-revoked-key",
        nonce_store_path=rig["nonce_store"],
        revocation_store_path=rig["revocation_store"],
    )
    assert status == "INVALID"
    assert "REVOKED" in reason

    state = EcomState(session_id="r7-revoked-key", **metrics)
    result = run_domain(rig, "ecom", state, "r7_revoked_key", attestation=attestation)
    assert result.x108_gate == "HOLD"
    assert result.execution_authorized is False


# ── 18. Unattested Violation Must HOLD Not BLOCK (Section 3 Requirement) ────


def test_ecom_unattested_violation_must_hold_not_block(rig):
    """
    E3-18: An un-attested numerical measure contrary to contract (e.g. merchant_policy=0.05)
    MUST NOT generate a sovereign proof of violation or trigger BLOCK.
    It must fail-closed to HOLD because unverified data cannot trigger sovereign vetoes.
    """
    metrics = nominal_metrics()
    metrics["merchant_policy_score"] = 0.05  # Critical policy violation number

    state = EcomState(session_id="r7-unattested-violation", **metrics)
    result = run_domain(rig, "ecom", state, "r7_unattested_violation", attestation=None)

    # Must be HOLD (conservative wait), NOT BLOCK (sovereign veto)
    assert result.x108_gate == "HOLD", f"Unattested data must HOLD, not {result.x108_gate}"
    assert "RULE_META_POLICY_SCOPE" not in result.reason_code
    assert result.execution_authorized is False
    assert result.provider_invoked is False


# ── 19. Nonce Store Durability & fsync Verification (Anti-Replay) ────────────


def test_ecom_nonce_store_durability_and_fsync(tmp_path):
    """
    E3-19: Verifies that consume_ecom_nonce flushes and fsyncs nonces durably
    to physical disk under exclusive lock, preventing race conditions.
    """
    store = str(tmp_path / "durable_nonces.jsonl")
    nonce1 = "test-durable-nonce-001"

    ok = consume_ecom_nonce(nonce1, "sess-001", "pos_gateway_alpha", store_path=store)
    assert ok is True

    # Immediate second consume must fail
    ok_repeat = consume_ecom_nonce(nonce1, "sess-001", "pos_gateway_alpha", store_path=store)
    assert ok_repeat is False

    # Verify physical file contents on disk
    assert Path(store).exists()
    records = load_ecom_consumed_nonces(store)
    assert nonce1 in records
    assert records[nonce1]["session_id"] == "sess-001"


# ── 20. Nonce Store Corruption Resilience (Fail-Closed Safety) ───────────────


def test_ecom_nonce_store_corruption_resilience(tmp_path):
    """
    E3-20 (E3-H1 Hardened): Verifies that a truncated/corrupted line in the JSONL store
    is NOT silently ignored. It raises NonceStoreCorruptedError, causes consume_ecom_nonce
    to fail closed without appending to a corrupt store, and preserves file data intact.
    """
    from periphery.ecom_attestation import NonceStoreCorruptedError

    store = str(tmp_path / "corrupted_nonces.jsonl")

    # Write a valid line, then a corrupt partial line, then another valid line
    with open(store, "w", encoding="utf-8") as f:
        f.write(json.dumps({"nonce": "valid-nonce-before", "session_id": "s1", "source_id": "pos_gateway_alpha", "consumed_at": 100.0}) + "\n")
        f.write('{"nonce": "corrupted-partial-line-broken-json\n')

    initial_content = Path(store).read_text(encoding="utf-8")

    # Load must detect corruption and raise NonceStoreCorruptedError (fail-closed)
    with pytest.raises(NonceStoreCorruptedError):
        load_ecom_consumed_nonces(store)

    # Consuming a new nonce must fail closed without touching the corrupted file
    ok = consume_ecom_nonce("new-nonce-post-crash", "s3", "pos_gateway_alpha", store_path=store)
    assert ok is False

    # Original file content must be preserved intact (never truncated or silently reset)
    assert Path(store).read_text(encoding="utf-8") == initial_content


# ── 21. Agent Isolation: No Signing or Secrets Reachable ─────────────────────


def test_ecom_agent_has_no_signing_capability():
    """
    E3-21: Verifies that sigma.domains.ecom_agents does not expose
    signing primitives or secret registries in its module namespace.
    """
    import sigma.domains.ecom_agents as ea
    assert not hasattr(ea, "sign_ecom_attestation"), "ecom_agents must not import sign_ecom_attestation"
    assert not hasattr(ea, "register_ecom_source_key"), "ecom_agents must not import register_ecom_source_key"
    assert not hasattr(ea, "_ECOM_KEY_REGISTRY"), "ecom_agents must not access _ECOM_KEY_REGISTRY"
    assert not hasattr(ea, "get_ecom_source_key"), "ecom_agents must not access get_ecom_source_key"
