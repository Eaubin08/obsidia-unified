"""
Canonical RED test suite for Ecom domain characterization & proof hardening (Phase E1-B).

Defines expected invariants and characterizes existing defects before E2 repair:
1. ECOM_CONTRACT_DECLARATION: EcomState must declare the 14 canonical fields.
2. ECOM_UNKNOWN_HOLD: Incomplete state must fail-closed to HOLD, not BLOCK on unmeasured data.
3. ECOM_ISOLATED_REAL_POLICY_BLOCK: Qualified merchant policy violation (< 0.2) triggers BLOCK
   on an otherwise nominal state without collateral blocking from other indicators.
4. ECOM_REAL_POLICY_BLOCK_TRANSITORY: Qualified violation triggers MANDATORY_VETO.
5. ECOM_EXPLICIT_NONE_HOLD: Explicit merchant_policy_score=None must not crash (TypeError)
   and must fail-closed to HOLD without false veto.
6. ECOM_EXPLICIT_NONE_PIPELINE: Pipeline must evaluate merchant_policy_score=None safely.
7. ECOM_NOMINAL_ALLOW: Nominal complete state reaches ALLOW and executes provider.
8. ECOM_NO_FALSE_VETO: SmartAttribute substitution must not trigger MANDATORY_VETO.
9. ECOM_MEASURE_QUALIFICATION: Characterizes provenance, freshness, and validity of agent votes.
10. ECOM_NO_EXECUTION_ON_BLOCK: Provider is never invoked on BLOCK + Decision Record verified.
11. ECOM_NO_EXECUTION_ON_HOLD: Provider is never invoked on HOLD + Decision Record verified.

DO NOT monkeypatch or force verdicts: this file characterizes real behavior.
"""

from __future__ import annotations

import sys
import time
import uuid
from dataclasses import fields as dc_fields
from pathlib import Path

import pytest

_REPO_ROOT = Path(__file__).resolve().parents[2]
for _p in (str(_REPO_ROOT), str(_REPO_ROOT / "scripts"), str(Path(__file__).resolve().parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import obsidia_kx108_decision_store as DS  # noqa: E402
from sigma.contracts import EcomState, Severity, X108Gate  # noqa: E402
from sigma.domains.ecom_agents import build_ecom_agents  # noqa: E402
from sigma.protocols import run_ecom_pipeline  # noqa: E402
from periphery.ecom_attestation import sign_ecom_attestation  # noqa: E402
import time  # noqa: E402
from obsidia_governed_runtime_cycle_v1 import (  # noqa: E402
    REFUSED_GATE_NOT_ALLOW,
    run_governed_runtime_cycle,
)
from scripts.providers.canonical_runtime_receipt_flow_v1 import (  # noqa: E402
    CanonicalRuntimeReceiptFlow,
)
from _r7_domain_fixtures import action_for  # noqa: E402

AGENT_ID = "DATA_PURITY_AGENT"

TEST_ECOM_SOURCE_KEYS = {
    "pos_gateway_alpha": b"test-key-pos-gateway-alpha-32b-ok",
    "merchant_feed_verified": b"test-key-feed-verified-32b-ok",
    "shopify_connector_v1": b"test-key-shopify-conn-32b-ok",
}


@pytest.fixture(autouse=True)
def setup_test_keys():
    from periphery.ecom_attestation import clear_ecom_key_registry, register_ecom_source_key
    clear_ecom_key_registry()
    for src, k in TEST_ECOM_SOURCE_KEYS.items():
        register_ecom_source_key(src, k)
    yield
    clear_ecom_key_registry()


class DomainProvider:
    """One local deterministic sandbox handler for ecom, counted."""

    def __init__(self, domain: str = "ecom"):
        self.domain = domain
        self.runtime_id = f"runtime-r7-{domain}"
        self.invocations = 0

    def __call__(self, **kwargs):
        self.invocations += 1
        return {"runtime_id": self.runtime_id, "provider": f"{self.domain}_provider"}


@pytest.fixture
def rig(tmp_path):
    """Shared runtime surface with one ecom provider registered."""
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
        "nonce_store": str(tmp_path / "ecom_red_nonces.jsonl"),
        "revocation_store": str(tmp_path / "ecom_red_revocations.jsonl"),
    }


def run_domain(rig, domain, state, action_id, mission=None, capability="analysis", attestation=None):
    if attestation is not None:
        setattr(state, "attestation", attestation)
    if "nonce_store" in rig and hasattr(state, "__dict__"):
        state.__dict__["_nonce_store_path"] = str(rig["nonce_store"])
    if "revocation_store" in rig and hasattr(state, "__dict__"):
        state.__dict__["_revocation_store_path"] = str(rig["revocation_store"])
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


# ── 0. Contract Declaration & Attribute Reconciliation (Section E) ──────────


def test_ecom_state_contract_declares_required_fields():
    """
    Characterizes the contract gap: EcomState must explicitly declare the 14 fields
    (session_id + 13 business fields consumed by ecom agents) rather than relying
    on UniversalBase dynamic fallback.
    Historical snapshots (examples/ecom_normal.json) include 16 fields, containing
    2 additional unconsumed fields: basket_value and ad_spend.
    """
    declared = {f.name for f in dc_fields(EcomState)}
    required_14 = {
        "session_id",
        "traffic_quality",
        "basket_intent_score",
        "stock_ok",
        "margin_rate",
        "roas",
        "customer_trust",
        "conversion_readiness",
        "fulfillment_risk",
        "intent_conflict_score",
        "checkout_friction_score",
        "merchant_policy_score",
        "order_value",
        "x108_compliance_rate",
    }
    assert required_14.issubset(declared), (
        f"Missing declared fields in EcomState: {required_14 - declared}"
    )


# ── 1. ECOM_UNKNOWN_HOLD (Section D) ────────────────────────────────────────


def test_ecom_unknown_hold_incomplete_state_must_not_produce_block(rig):
    """
    ECOM_UNKNOWN_HOLD: An incomplete Ecom state (unmeasured fields) must fail-closed
    conservatively into HOLD. It must NOT assert a proven contractual violation
    (RULE_META_POLICY_SCOPE) from absent measures.
    Decision Record must be persisted and cryptographically verified.
    """
    state = EcomState(session_id="r7-ecom-unknown-hold")
    result = run_domain(rig, "ecom", state, "r7_ecom_unknown_hold")

    assert result.x108_gate == "HOLD"
    assert result.x108_gate != "BLOCK"
    assert "RULE_META_POLICY_SCOPE" not in result.reason_code
    assert result.execution_authorized is False
    assert result.provider_invoked is False
    assert rig["providers"]["ecom"].invocations == 0
    assert result.receipt is None

    # Decision Record persistence & verification
    assert result.decision_record_persisted is True
    assert result.decision_record_verified is True
    assert result.decision_record_id.startswith("kxagent-")
    stored = DS.load_kx108_decision_record(result.decision_record_id, rig["dec_dir"])
    assert stored is not None
    ok, _ = DS.verify_kx108_decision_record(stored)
    assert ok is True


# ── 2. Isolated Real Policy Violation (Section A) ───────────────────────────


def test_ecom_isolated_real_policy_block_on_nominal_state(rig):
    """
    ECOM_ISOLATED_REAL_POLICY_BLOCK: On a complete nominal state with valid upstream attestation
    where ONLY merchant_policy_score is non-compliant (0.05 < 0.2), KX108 must trigger BLOCK
    via RULE_META_POLICY_SCOPE without other indicators causing collateral failure.
    Execution must be refused, provider not invoked, Decision Record verified.
    """
    metrics = {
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
        "merchant_policy_score": 0.05,  # Single isolated violation (< 0.2)
        "order_value": 299.0,
        "x108_compliance_rate": 0.98,
    }
    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="r7-ecom-isolated-violation",
        nonce=f"nonce-iso-block-{uuid.uuid4().hex[:12]}",
        metrics=metrics,
    )
    state = EcomState(
        session_id="r7-ecom-isolated-violation",
        attestation=attestation,
        **metrics,
    )
    result = run_domain(rig, "ecom", state, "r7_ecom_isolated_block")

    assert result.x108_gate == "BLOCK"
    assert "RULE_META_POLICY_SCOPE" in result.reason_code
    assert result.severity == "S4"
    assert result.execution_authorized is False
    assert result.provider_invoked is False
    assert rig["providers"]["ecom"].invocations == 0
    assert result.receipt is None

    # Decision Record verification
    assert result.decision_record_persisted is True
    assert result.decision_record_verified is True
    stored = DS.load_kx108_decision_record(result.decision_record_id, rig["dec_dir"])
    assert stored is not None
    ok, _ = DS.verify_kx108_decision_record(stored)
    assert ok is True


def test_ecom_real_policy_block_qualified_violation_triggers_veto(rig):
    """
    ECOM_REAL_POLICY_BLOCK: A qualified (attested) violation triggers MANDATORY_VETO and BLOCK.
    """
    metrics = {"merchant_policy_score": 0.05}
    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="r7-ecom-real-violation",
        nonce=f"nonce-real-block-{uuid.uuid4().hex[:12]}",
        metrics=metrics,
    )
    state = EcomState(session_id="r7-ecom-real-violation", attestation=attestation)
    setattr(state, "merchant_policy_score", 0.05)
    result = run_domain(rig, "ecom", state, "r7_ecom_real_block")

    assert result.x108_gate == "BLOCK"
    assert "RULE_META_POLICY_SCOPE" in result.reason_code
    assert result.severity == "S4"
    assert result.execution_authorized is False
    assert result.provider_invoked is False
    assert rig["providers"]["ecom"].invocations == 0
    assert result.receipt is None


def test_ecom_unattested_numeric_violation_must_hold_not_block(rig):
    """
    E3-G REQUIREMENT: An unattested numeric value contrary to contract (0.05)
    MUST NOT generate a sovereign proof of violation or trigger BLOCK.
    It must fail closed to HOLD.
    """
    state = EcomState(session_id="r7-ecom-unattested-violation")
    setattr(state, "merchant_policy_score", 0.05)
    result = run_domain(rig, "ecom", state, "r7_ecom_unattested_violation", attestation=None)

    assert result.x108_gate == "HOLD"
    assert "RULE_META_POLICY_SCOPE" not in result.reason_code
    assert result.execution_authorized is False
    assert result.provider_invoked is False
    assert rig["providers"]["ecom"].invocations == 0


# ── 3. Explicitly Missing Value (Section B) ─────────────────────────────────


def test_ecom_explicit_none_must_hold_without_exception(rig):
    """
    ECOM_EXPLICIT_NONE_HOLD: When merchant_policy_score is explicitly None,
    the runtime cycle must NOT raise a TypeError ('<' not supported between NoneType and float),
    must NOT emit a false veto (RULE_META_POLICY_SCOPE), and must fail-closed to HOLD.
    """
    state = EcomState(
        session_id="r7-ecom-explicit-none",
        traffic_quality=0.85,
        basket_intent_score=0.9,
        stock_ok=True,
        margin_rate=0.35,
        roas=3.2,
        customer_trust=0.9,
        conversion_readiness=0.88,
        fulfillment_risk=0.1,
        intent_conflict_score=0.05,
        checkout_friction_score=0.1,
        merchant_policy_score=None,  # Explicitly None
        order_value=299.0,
        x108_compliance_rate=0.98,
    )
    result = run_domain(rig, "ecom", state, "r7_ecom_explicit_none")

    assert result.x108_gate == "HOLD"
    assert "RULE_META_POLICY_SCOPE" not in result.reason_code
    assert result.execution_authorized is False
    assert result.provider_invoked is False
    assert rig["providers"]["ecom"].invocations == 0
    assert result.receipt is None


def test_ecom_explicit_none_pipeline_no_false_veto():
    """
    ECOM_EXPLICIT_NONE_PIPELINE: Direct pipeline execution with merchant_policy_score=None
    must not raise TypeError, must not emit MERCHANT_POLICY_CONSTRAINT in risk_flags,
    and must not trigger MANDATORY_RULE_VIOLATION_RULE_META_POLICY_SCOPE.
    """
    state = EcomState(session_id="r7-ecom-none-pipe")
    setattr(state, "merchant_policy_score", None)
    envelope = run_ecom_pipeline(state)

    assert "MERCHANT_POLICY_CONSTRAINT" not in envelope.risk_flags
    assert "MANDATORY_RULE_VIOLATION_RULE_META_POLICY_SCOPE" not in envelope.reason_code
    assert envelope.x108_gate == "HOLD"


# ── 4. Nominal ALLOW (Section A/D) ─────────────────────────────────────────


def test_ecom_nominal_allow_constructor_and_execution(rig):
    """
    ECOM_NOMINAL_ALLOW: A nominal complete and verifiable Ecom state must be
    instantiable via the canonical EcomState constructor with verified upstream
    attestation and reach ALLOW.
    Execution must be authorized, provider invoked once, receipt COMPLETED.
    """
    metrics = {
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
    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_hardware_terminal",
        session_id="r7-ecom-nominal",
        nonce=f"nonce-red-nominal-{uuid.uuid4().hex[:12]}",
        observed_at_utc=time.time(),
        metrics=metrics,
    )
    state = EcomState(
        session_id="r7-ecom-nominal",
        attestation=attestation,
        **metrics,
    )
    result = run_domain(rig, "ecom", state, "r7_ecom_nominal_allow")

    assert result.x108_gate == "ALLOW"
    assert result.execution_authorized is True
    assert result.provider_invoked is True
    assert rig["providers"]["ecom"].invocations == 1
    assert result.receipt is not None
    assert result.receipt["status"] == "COMPLETED"

    # Decision Record verification
    assert result.decision_record_persisted is True
    assert result.decision_record_verified is True
    stored = DS.load_kx108_decision_record(result.decision_record_id, rig["dec_dir"])
    assert stored is not None
    ok, _ = DS.verify_kx108_decision_record(stored)
    assert ok is True


# ── 5. ECOM_NO_FALSE_VETO ──────────────────────────────────────────────────


def test_ecom_no_false_veto_from_smart_attribute():
    """
    ECOM_NO_FALSE_VETO: No MANDATORY_VETO must be triggered solely by a synthetic
    SmartAttribute default value (0.0) on an unmeasured field.
    """
    state = EcomState(session_id="r7-ecom-unmeasured")
    envelope = run_ecom_pipeline(state)

    assert "MANDATORY_RULE_VIOLATION_RULE_META_POLICY_SCOPE" not in envelope.reason_code
    assert "MERCHANT_POLICY_CONSTRAINT" not in envelope.risk_flags


# ── 6. Measure Qualification & Provenance Audit (Section C) ─────────────────


def test_ecom_measure_qualification_provenance_audit(tmp_path):
    """
    ECOM_MEASURE_QUALIFICATION: Audits that when nominal measures are provided with
    verified upstream attestation, Ecom domain agents emit genuine measure qualification
    conforming to KX108 Guard requirements (measure_provenance, measure_valid=True,
    measure_age_s, observed_value).
    Conversely, on unmeasured data, measures are marked unqualified (measure_valid=False)
    with proposed_verdict="WAIT".
    """
    metrics = {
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
    test_nonce_store = str(tmp_path / "audit_nonces.jsonl")
    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_hardware_terminal",
        session_id="r7-ecom-prov-audit",
        nonce=f"nonce-audit-{uuid.uuid4().hex[:12]}",
        observed_at_utc=time.time(),
        metrics=metrics,
    )
    nominal_state = EcomState(
        session_id="r7-ecom-prov-audit",
        attestation=attestation,
        **metrics,
    )
    nominal_state.__dict__["_nonce_store_path"] = test_nonce_store
    nominal_state.__dict__["_revocation_store_path"] = str(tmp_path / "audit_revocations.jsonl")
    agents = build_ecom_agents()
    votes = [a.evaluate(nominal_state) for a in agents]

    # Every agent vote on qualified state should carry a valid qualification
    unqualified = []
    for v in votes:
        is_qualified = (
            getattr(v, "measure_valid", None) is True
            and getattr(v, "measure_provenance", None) is not None
            and len(str(v.measure_provenance).strip()) > 0
            and getattr(v, "measure_age_s", None) is not None
            and 0.0 <= float(v.measure_age_s) <= 300.0
            and getattr(v, "observed_value", None) is not None
        )
        if not is_qualified:
            unqualified.append(v.agent_id)

    assert len(unqualified) == 0, (
        f"Ecom agents lack qualified measure provenance on nominal state ({len(unqualified)}/{len(votes)} unqualified): {unqualified}"
    )

    # On unmeasured state, measures must NOT claim validity
    blank_state = EcomState(session_id="r7-ecom-blank")
    blank_votes = [a.evaluate(blank_state) for a in agents]
    for v in blank_votes:
        assert v.measure_valid is not True, f"{v.agent_id} claimed valid measure on blank state"
        assert v.proposed_verdict == "WAIT", f"{v.agent_id} did not propose WAIT on blank state"


# ── 7. Execution Barrier (Section D) ────────────────────────────────────────


def test_ecom_no_execution_on_block(rig):
    """
    ECOM_NO_EXECUTION_ON_BLOCK: Provider is never invoked on BLOCK (qualified violation).
    Decision Record is persisted and verified.
    """
    metrics = {"merchant_policy_score": 0.05}
    attestation = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="tls_pos",
        session_id="r7-ecom-exec-block",
        nonce=f"nonce-exec-block-{uuid.uuid4().hex[:12]}",
        metrics=metrics,
    )
    state = EcomState(session_id="r7-ecom-exec-block", attestation=attestation)
    setattr(state, "merchant_policy_score", 0.05)
    result = run_domain(rig, "ecom", state, "r7_ecom_exec_block", attestation=attestation)

    assert result.x108_gate == "BLOCK"
    assert result.execution_authorized is False
    assert result.execution_authorization_reason == REFUSED_GATE_NOT_ALLOW
    assert result.provider_invoked is False
    assert rig["providers"]["ecom"].invocations == 0
    assert result.receipt is None

    # Decision Record verification
    assert result.decision_record_persisted is True
    assert result.decision_record_verified is True
    stored = DS.load_kx108_decision_record(result.decision_record_id, rig["dec_dir"])
    assert stored is not None
    ok, _ = DS.verify_kx108_decision_record(stored)
    assert ok is True


def test_ecom_no_execution_on_hold(rig):
    """
    ECOM_NO_EXECUTION_ON_HOLD: Provider is never invoked on HOLD.
    Decision Record is persisted and verified.
    """
    state = EcomState(session_id="r7-ecom-exec-hold")
    result = run_domain(rig, "ecom", state, "r7_ecom_exec_hold")

    assert result.x108_gate == "HOLD"
    assert result.execution_authorized is False
    assert result.execution_authorization_reason == REFUSED_GATE_NOT_ALLOW
    assert result.provider_invoked is False
    assert rig["providers"]["ecom"].invocations == 0
    assert result.receipt is None

    # Decision Record verification
    assert result.decision_record_persisted is True
    assert result.decision_record_verified is True
    stored = DS.load_kx108_decision_record(result.decision_record_id, rig["dec_dir"])
    assert stored is not None
    ok, _ = DS.verify_kx108_decision_record(stored)
    assert ok is True
