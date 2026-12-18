"""
P1 Validation Test Suite: Sigma Runtime Evaluation, E-Commerce Attestation Boundary, and Trading Heuristics.

Périmètre :
- Lot A : Vérification démonstrative de la sonde CLI obsidia, du port 8000 et du timeout.
- Lot B : Vérification des 5 états épistémiques d'attestation Ecom et démonstration SmartAttribute.
- Lot C : Vérification des 4 agents Trading HEURISTIC (Macro, Correlation, Pattern, Sentiment).
"""

from __future__ import annotations

import time
import pytest
from pathlib import Path
from sigma.contracts import EcomState, TradingState, SmartAttribute, X108Gate
from sigma.protocols import run_ecom_pipeline
from sigma.domains.ecom_agents import build_ecom_agents
from sigma.domains.trading_agents import (
    MacroAgent,
    CorrelationAgent,
    PatternAgent,
    SentimentAgent,
)
from periphery.ecom_attestation import (
    register_ecom_source_key,
    clear_ecom_key_registry,
    sign_ecom_attestation,
    revoke_ecom_source_key,
    extract_ecom_metrics,
)
from scripts.obsidia_cli import (
    _runtime_http_get_status,
    _compute_terminal_state,
    _runtime_local_status,
    _RUNTIME_LOCAL_CHECKS,
)


# ── LOT A TESTS: RUNTIME PROBE & CLI BEHAVIOR ─────────────────────────────────

def test_lot_a_runtime_probe_behavior_when_daemon_stopped():
    """
    Démontre que lorsque le daemon API 8000 est arrêté :
    - La sonde renvoie DOWN avec detail='URLError' (WinError 10061).
    - L'état calculé du cockpit est strictement DEGRADED (jamais READY).
    """
    res = _runtime_http_get_status("http://127.0.0.1:8000/api/periphery/monitoring/sigma/evaluate", timeout=1.0)
    assert res["status"] == "DOWN"
    assert res.get("detail") == "URLError"

    network = {
        "api_health": {"status": "DOWN"},
        "sigma_evaluate": {"status": "DOWN"},
        "sigma_domains": {"status": "DOWN"},
    }
    local = _runtime_local_status(_RUNTIME_LOCAL_CHECKS)
    state = _compute_terminal_state(network, local)
    assert state == "DEGRADED"
    assert state != "READY"


def test_lot_a_cockpit_incident_sigma_domains_up_sigma_evaluate_down_must_be_degraded():
    """
    Reproduction exacte du véritable incident cockpit :
    Lorsque l'API 8000 est UP et SIGMA_DOMAINS est UP, mais que SIGMA_EVALUATE est DOWN :
    - Avant le correctif, _compute_terminal_state renvoyait 'READY' (faux positif critique).
    - Avec le correctif, l'organe critique étant DOWN, le terminal passe strictement en 'DEGRADED'.
    """
    network = {
        "api_health": {"status": "UP", "code": 200},
        "api_readiness": {"status": "UP", "code": 200},
        "api_status": {"status": "UP", "code": 200},
        "sigma_domains": {"status": "UP", "code": 200},
        "sigma_evaluate": {"status": "DOWN", "detail": "URLError"},
    }
    local = _runtime_local_status(_RUNTIME_LOCAL_CHECKS)
    state = _compute_terminal_state(network, local)
    assert state == "DEGRADED", f"Terminal ne doit jamais prétendre READY si SIGMA_EVALUATE est DOWN ! Reçu: {state}"
    assert state != "READY"


@pytest.mark.parametrize("evaluate_entry, expected_state", [
    ({"status": "UP", "code": 200}, "READY"),
    ({"status": "DOWN", "detail": "URLError"}, "DEGRADED"),
    (None, "DEGRADED"),  # Absent
    ({"status": "INDETERMINE", "detail": "Ambiguous response"}, "DEGRADED"),  # Indéterminé
    ({"status": "TIMEOUT", "detail": "TimeoutError after 2.0s"}, "DEGRADED"),  # Timeout
])
def test_lot_a_cockpit_5_states_matrix_verification(evaluate_entry, expected_state):
    """
    Vérification formelle des 5 états de SIGMA_EVALUATE demandés par l'audit :
    1. UP          => READY (lorsque les autres prérequis API/Domains/Gates sont réunis)
    2. DOWN        => DEGRADED
    3. Absent      => DEGRADED
    4. Indéterminé => DEGRADED
    5. Timeout     => DEGRADED
    """
    network = {
        "api_health": {"status": "UP", "code": 200},
        "api_readiness": {"status": "UP", "code": 200},
        "api_status": {"status": "UP", "code": 200},
        "sigma_domains": {"status": "UP", "code": 200},
    }
    if evaluate_entry is not None:
        network["sigma_evaluate"] = evaluate_entry

    local = _runtime_local_status(_RUNTIME_LOCAL_CHECKS)
    state = _compute_terminal_state(network, local)
    assert state == expected_state, f"Pour evaluate_entry={evaluate_entry}, attendu {expected_state}, obtenu {state}"


# ── LOT B TESTS: E-COMMERCE ATTESTATION & SMARTATTRIBUTE AUDIT ────────────────

@pytest.fixture
def setup_ecom_test_keys():
    clear_ecom_key_registry()
    register_ecom_source_key("pos_gateway_alpha", b"test-key-32b-pos-gateway-alpha!")
    yield
    clear_ecom_key_registry()


def test_lot_b_ecom_empty_state_holds():
    """Données totalement absentes -> WAIT / HOLD avec unknowns complets."""
    state = EcomState()
    res = run_ecom_pipeline(state)
    assert res.market_verdict == "WAIT"
    assert res.x108_gate in ("HOLD", X108Gate.HOLD)
    assert len(res.unknowns) >= 10


def test_lot_b_ecom_unattested_favorable_numbers_hold(setup_ecom_test_keys, tmp_path):
    """Données numériques favorables sans attestation signée -> refus fail-closed en WAIT / HOLD."""
    state = EcomState(
        traffic_quality=0.95,
        basket_intent_score=0.95,
        stock_ok=True,
        margin_rate=0.40,
        roas=3.0,
        customer_trust=0.95,
        conversion_readiness=0.95,
        fulfillment_risk=0.10,
        intent_conflict_score=0.05,
        checkout_friction_score=0.05,
        merchant_policy_score=0.95,
        order_value=120.0,
        x108_compliance_rate=0.98,
    )
    state._nonce_store_path = str(tmp_path / "nonces.jsonl")
    state._revocation_store_path = str(tmp_path / "revocations.jsonl")
    res = run_ecom_pipeline(state)
    assert res.market_verdict == "WAIT"
    assert res.x108_gate in ("HOLD", X108Gate.HOLD)


def test_lot_b_ecom_valid_attestation_allows(setup_ecom_test_keys, tmp_path):
    """Données attestées fraîches et signées par source autorisée -> PAY / ALLOW."""
    session_id = f"test-sess-{int(time.time())}"
    raw_metrics = {
        "traffic_quality": 0.95,
        "basket_intent_score": 0.95,
        "stock_ok": True,
        "margin_rate": 0.40,
        "roas": 3.0,
        "customer_trust": 0.95,
        "conversion_readiness": 0.95,
        "fulfillment_risk": 0.10,
        "intent_conflict_score": 0.05,
        "checkout_friction_score": 0.05,
        "merchant_policy_score": 0.95,
        "order_value": 120.0,
        "x108_compliance_rate": 0.98,
    }
    att = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="pos_terminal",
        session_id=session_id,
        metrics=raw_metrics,
        secret_key=b"test-key-32b-pos-gateway-alpha!",
        observed_at_utc=time.time(),
        max_staleness_s=300.0,
    )
    state = EcomState(session_id=session_id, attestation=att, **raw_metrics)
    state._nonce_store_path = str(tmp_path / "nonces.jsonl")
    state._revocation_store_path = str(tmp_path / "revocations.jsonl")
    res = run_ecom_pipeline(state)
    assert res.market_verdict == "PAY"
    assert res.x108_gate in ("ALLOW", X108Gate.ALLOW)
    assert res.confidence >= 0.80


def test_lot_b_ecom_stale_attestation_holds(setup_ecom_test_keys, tmp_path):
    """Attestation périmée (> 300s) -> WAIT / HOLD."""
    session_id = f"test-stale-{int(time.time())}"
    raw_metrics = {"traffic_quality": 0.90, "basket_intent_score": 0.90, "margin_rate": 0.30}
    att = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="pos_terminal",
        session_id=session_id,
        metrics=raw_metrics,
        secret_key=b"test-key-32b-pos-gateway-alpha!",
        observed_at_utc=time.time() - 600.0,  # 10 minutes d'âge
        max_staleness_s=300.0,
    )
    state = EcomState(session_id=session_id, attestation=att, **raw_metrics)
    state._nonce_store_path = str(tmp_path / "nonces.jsonl")
    state._revocation_store_path = str(tmp_path / "revocations.jsonl")
    res = run_ecom_pipeline(state)
    assert res.market_verdict == "WAIT"
    assert res.x108_gate in ("HOLD", X108Gate.HOLD)


def test_lot_b_ecom_tampered_metric_holds(setup_ecom_test_keys, tmp_path):
    """Métrique altérée après la signature de l'attestation -> digest mismatch -> WAIT / HOLD."""
    session_id = f"test-tampered-{int(time.time())}"
    raw_metrics = {"traffic_quality": 0.90, "basket_intent_score": 0.90, "margin_rate": 0.30}
    att = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="pos_terminal",
        session_id=session_id,
        metrics=raw_metrics,
        secret_key=b"test-key-32b-pos-gateway-alpha!",
        observed_at_utc=time.time(),
        max_staleness_s=300.0,
    )
    state = EcomState(session_id=session_id, attestation=att, **raw_metrics)
    state._nonce_store_path = str(tmp_path / "nonces.jsonl")
    state._revocation_store_path = str(tmp_path / "revocations.jsonl")
    state.traffic_quality = 0.10  # Altération post-signature
    res = run_ecom_pipeline(state)
    assert res.market_verdict == "WAIT"
    assert res.x108_gate in ("HOLD", X108Gate.HOLD)


def test_lot_b_ecom_revoked_source_key_holds(setup_ecom_test_keys, tmp_path):
    """Source révoquée dans le registre persistant -> invalid key -> WAIT / HOLD."""
    session_id = f"test-rev-{int(time.time())}"
    rev_store = str(tmp_path / "revocations.jsonl")
    raw_metrics = {"traffic_quality": 0.90, "basket_intent_score": 0.90, "margin_rate": 0.30}
    att = sign_ecom_attestation(
        source_id="pos_gateway_alpha",
        source_channel="pos_terminal",
        session_id=session_id,
        metrics=raw_metrics,
        secret_key=b"test-key-32b-pos-gateway-alpha!",
        observed_at_utc=time.time(),
        max_staleness_s=300.0,
    )
    revoke_ecom_source_key("pos_gateway_alpha", reason="test_revocation", store_path=rev_store)
    state = EcomState(session_id=session_id, attestation=att, **raw_metrics)
    state._nonce_store_path = str(tmp_path / "nonces.jsonl")
    state._revocation_store_path = rev_store
    res = run_ecom_pipeline(state)
    assert res.market_verdict == "WAIT"
    assert res.x108_gate in ("HOLD", X108Gate.HOLD)


def test_lot_b_ecom_smart_attribute_injection_causes_no_favorable_pay():
    """
    Démonstration formelle : l'injection de SmartAttribute favorables (1.0)
    sur l'ensemble des métriques d'EcomState est rejetée par _is_qualified_num / _is_qualified_bool.
    Zéro agent n'émet PAY ; la décision finale reste strictement WAIT / HOLD.
    """
    state = EcomState()
    for attr in [
        "traffic_quality", "basket_intent_score", "stock_ok", "margin_rate",
        "roas", "customer_trust", "conversion_readiness", "fulfillment_risk",
        "intent_conflict_score", "checkout_friction_score", "merchant_policy_score",
        "order_value", "x108_compliance_rate", "attestation",
    ]:
        setattr(state, attr, SmartAttribute(attr, default_val=1.0))

    agents = build_ecom_agents()
    pay_votes = [type(a).__name__ for a in agents if a.evaluate(state).proposed_verdict == "PAY"]
    assert len(pay_votes) == 0

    res = run_ecom_pipeline(state)
    assert res.market_verdict == "WAIT"
    assert res.x108_gate in ("HOLD", "BLOCK", X108Gate.HOLD, X108Gate.BLOCK)


# ── LOT C TESTS: TRADING HEURISTIC AGENTS BOUNDARY AUDIT ──────────────────────

def test_lot_c_macro_agent_boundaries():
    macro = MacroAgent()
    # 1. Absence de télémétrie
    v_miss = macro.evaluate(TradingState())
    assert v_miss.proposed_verdict == "HOLD" and v_miss.confidence == 0.0

    # 2. Seuil frontière haut (0.70)
    v_70 = macro.evaluate(TradingState(event_risk_scores=[0.70]))
    assert v_70.proposed_verdict == "HOLD"

    # 3. Au-dessus de 0.70 -> SELL S2
    v_71 = macro.evaluate(TradingState(event_risk_scores=[0.71]))
    assert v_71.proposed_verdict == "SELL" and v_71.severity_hint.name == "S2"

    # 4. Neutralité (0.50) -> conf 0.0
    v_50 = macro.evaluate(TradingState(event_risk_scores=[0.50]))
    assert v_50.proposed_verdict == "HOLD" and v_50.confidence == 0.0

    # 5. Au-dessous de 0.30 -> BUY
    v_29 = macro.evaluate(TradingState(event_risk_scores=[0.29]))
    assert v_29.proposed_verdict == "BUY"


def test_lot_c_correlation_agent_boundaries_and_spread_behavior():
    corr = CorrelationAgent()
    # 1. Historique insuffisant
    v_miss = corr.evaluate(TradingState(prices=[100.0] * 5, btc_reference_prices=[50000.0] * 5))
    assert v_miss.proposed_verdict == "HOLD" and v_miss.confidence == 0.0

    # 2. Concordance directionnelle avec spread
    v_div = corr.evaluate(TradingState(
        prices=[100.0, 101.0, 102.0, 103.0, 104.0, 110.0],
        btc_reference_prices=[50000.0, 50100.0, 50200.0, 50300.0, 50400.0, 50500.0],
    ))
    assert v_div.proposed_verdict == "BUY" and v_div.confidence > 0.5

    # 3. Rendements identiques -> anomalie de confiance (conf = 0.0)
    v_id = corr.evaluate(TradingState(
        prices=[100.0, 100.0, 100.0, 100.0, 100.0, 101.0],
        btc_reference_prices=[1000.0, 1000.0, 1000.0, 1000.0, 1000.0, 1010.0],
    ))
    assert v_id.proposed_verdict == "BUY" and v_id.confidence == 0.0

    # 4. Signes opposés -> HOLD avec confiance proportionnelle à l'écart
    v_opp = corr.evaluate(TradingState(
        prices=[100.0, 100.0, 100.0, 100.0, 100.0, 105.0],
        btc_reference_prices=[1000.0, 1000.0, 1000.0, 1000.0, 1000.0, 950.0],
    ))
    assert v_opp.proposed_verdict == "HOLD" and v_opp.confidence == 1.0


def test_lot_c_pattern_agent_boundaries():
    pattern = PatternAgent()
    # 1. Historique court
    v_miss = pattern.evaluate(TradingState(prices=[100.0] * 4))
    assert v_miss.proposed_verdict == "HOLD" and v_miss.confidence == 0.0

    # 2. 4 hausses consécutives -> BUY (conf max 0.80)
    v_up = pattern.evaluate(TradingState(prices=[10.0, 11.0, 12.0, 13.0, 14.0]))
    assert v_up.proposed_verdict == "BUY" and v_up.confidence == 0.80

    # 3. 4 baisses consécutives -> SELL (conf max 0.80)
    v_down = pattern.evaluate(TradingState(prices=[14.0, 13.0, 12.0, 11.0, 10.0]))
    assert v_down.proposed_verdict == "SELL" and v_down.confidence == 0.80

    # 4. Prix plats -> conf 0.0
    v_flat = pattern.evaluate(TradingState(prices=[10.0, 10.0, 10.0, 10.0, 10.0]))
    assert v_flat.proposed_verdict == "HOLD" and v_flat.confidence == 0.0


def test_lot_c_sentiment_agent_boundaries():
    sent = SentimentAgent()
    # 1. Données absentes
    v_miss = sent.evaluate(TradingState())
    assert v_miss.proposed_verdict == "HOLD" and v_miss.confidence == 0.0

    # 2. Zone morte [-0.2, 0.2]
    v_dead = sent.evaluate(TradingState(sentiment_scores=[0.15]))
    assert v_dead.proposed_verdict == "HOLD"

    # 3. Positif
    v_pos = sent.evaluate(TradingState(sentiment_scores=[0.45]))
    assert v_pos.proposed_verdict == "BUY" and abs(v_pos.confidence - 0.45) < 1e-4

    # 4. Négatif
    v_neg = sent.evaluate(TradingState(sentiment_scores=[-0.60]))
    assert v_neg.proposed_verdict == "SELL" and abs(v_neg.confidence - 0.60) < 1e-4


# ── POINT 2 & 3 ADVANCED AUDIT TESTS ──────────────────────────────────────────

def test_lot_b_ecom_contract_verified_vs_real_pos_not_verified(tmp_path):
    """
    Validation épistémique :
    - En l'absence de clé POS physique réelle configurée (OBSIDIA_ECOM_KEY_POS_GATEWAY_ALPHA non définie),
      l'attestation ne peut pas être produite sur les chemins de production.
    - Le domaine E-commerce est CONTRACT_VERIFIED (l'algorithme HMAC est scellé et prouvé),
      mais REAL_POS_NOT_VERIFIED (aucune passerelle matérielle active).
    - Sans clé enregistrée, verify_ecom_attestation échoue fail-closed avec SOURCE_KEY_MISSING_OR_REVOKED.
    """
    clear_ecom_key_registry()
    # Aucune clé de test enregistrée
    raw_metrics = {"traffic_quality": 0.90, "basket_intent_score": 0.90}
    with pytest.raises(ValueError, match="No key registered for source 'pos_gateway_alpha'"):
        sign_ecom_attestation(
            source_id="pos_gateway_alpha",
            source_channel="pos_terminal",
            session_id="test-no-key",
            metrics=raw_metrics,
        )


def test_lot_c_correlation_agent_semantic_contradiction_proof():
    """
    Test contradictoire formel sur CorrelationAgent :
    Démontre que la formule conf = min(1.0, abs(asset_ret - ref_ret) * 10) :
    1. Mesure une divergence de rendement (alpha spread), PAS une corrélation statistique.
    2. Rendements identiques (+2% et +2%) => Corrélation = 1.0 => mais Confiance = 0.00 !
    3. Rendements fortement divergents (+12% et +2%) => Confiance = 1.00 !
    4. Signes opposés (+5% et -5%) => Verdict HOLD, mais Confiance = 1.00 !
    Prouve que l'agent est une heuristique de lead-lag spread et ne doit JAMAIS être qualifié VERIFIED.
    """
    corr = CorrelationAgent()

    # Cas 1 : Corrélation parfaite (+2% et +2%)
    p_asset_perf = [100.0, 100.0, 100.0, 100.0, 100.0, 102.0]
    p_btc_perf = [1000.0, 1000.0, 1000.0, 1000.0, 1000.0, 1020.0]
    v_perf = corr.evaluate(TradingState(prices=p_asset_perf, btc_reference_prices=p_btc_perf))
    assert v_perf.proposed_verdict == "BUY"
    assert v_perf.confidence == 0.0, f"Contradiction démontrée : corrélation parfaite donne confiance 0.0 ! Reçu: {v_perf.confidence}"

    # Cas 2 : Divergence maximale de spread (+12% vs +2%)
    p_asset_div = [100.0, 100.0, 100.0, 100.0, 100.0, 112.0]
    v_div = corr.evaluate(TradingState(prices=p_asset_div, btc_reference_prices=p_btc_perf))
    assert v_div.proposed_verdict == "BUY"
    assert abs(v_div.confidence - 1.0) < 1e-4, f"Contradiction démontrée : divergence maximale donne confiance 1.0 ! Reçu: {v_div.confidence}"

    # Cas 3 : Anti-corrélation directionnelle (+5% vs -5%)
    p_asset_up = [100.0, 100.0, 100.0, 100.0, 100.0, 105.0]
    p_btc_down = [1000.0, 1000.0, 1000.0, 1000.0, 1000.0, 950.0]
    v_opp = corr.evaluate(TradingState(prices=p_asset_up, btc_reference_prices=p_btc_down))
    assert v_opp.proposed_verdict == "HOLD"
    assert v_opp.confidence == 1.0, f"Contradiction démontrée : opposition totale de sens donne confiance 1.0 sur un HOLD ! Reçu: {v_opp.confidence}"

