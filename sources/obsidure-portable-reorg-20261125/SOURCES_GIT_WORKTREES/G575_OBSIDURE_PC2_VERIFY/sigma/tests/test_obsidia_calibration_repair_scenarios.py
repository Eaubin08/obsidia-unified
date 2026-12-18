"""
Formal Verification Suite for Obsidia Agent Calibration and Aggregation Repair.
Scenarios A through J as defined in Mission AGY 1 specification.
"""
import pytest
from datetime import datetime, timezone, timedelta

from sigma.contracts import (
    AgentVote,
    Domain,
    Layer,
    Severity,
    DomainAggregate,
    X108Gate,
    AuthorityLevel,
    RuleContract,
    RULE_CONTRACT_REGISTRY,
    BankState,
    GpsDefenseAviationState,
    compute_readiness_confidence,
)
from sigma.aggregation import (
    aggregate_bank,
    aggregate_gps_defense_aviation,
    aggregate_ecom,
    aggregate_trading,
    aggregate_tooling_build,
    _calibrate_confidence,
)
from sigma.domains.bank_agents import (
    FraudPatternAgent,
    AffordabilityAgent,
    BehaviorShiftAgent,
    build_bank_agents,
)
from sigma.domains.gps_defense_aviation_agents import (
    TrajectoryIntegrityAgent,
    SourceConflictAgent,
    build_gps_defense_aviation_agents,
)
from sigma.domains.trading_agents import (
    MeanReversionAgent,
    TradingState,
    build_trading_agents,
)
from sigma.guard import GuardX108, GuardConfig
from sigma.protocols import run_bank_pipeline, run_gps_defense_aviation_pipeline


def test_scenario_a_confidence_inflation():
    """
    Scenario A: Confidence inflation test.
    When multiple weak agents (e.g. confidence=0.35) agree, the aggregate confidence
    MUST NOT inflate or saturate to 0.98. It must reflect the weak underlying confidence.
    """
    v1 = AgentVote(
        "agent_1",
        Domain.BANK,
        Layer.OBSERVATION,
        "weak signal a",
        0.35,
        Severity.S0,
        proposed_verdict="AUTHORIZE",
        measure_provenance="sensor.a",
    )
    v2 = AgentVote(
        "agent_2",
        Domain.BANK,
        Layer.INTERPRETATION,
        "weak signal b",
        0.35,
        Severity.S0,
        proposed_verdict="AUTHORIZE",
        measure_provenance="sensor.b",
    )
    v3 = AgentVote(
        "agent_3",
        Domain.BANK,
        Layer.CONTRADICTION,
        "weak signal c",
        0.35,
        Severity.S0,
        proposed_verdict="AUTHORIZE",
        measure_provenance="sensor.c",
    )

    agg = aggregate_bank([v1, v2, v3])
    assert agg.market_verdict == "AUTHORIZE"
    # Legacy code produced min(0.98, 0.35 + 0.35 + 0.35) = 0.98 (false saturation).
    # Calibrated code: mean(0.35) * consensus(1.0) = 0.35
    assert agg.confidence <= 0.40, f"Confidence inflated to {agg.confidence}, expected <= 0.40"
    assert agg.confidence >= 0.30


def test_scenario_b_duplicate_source_independence():
    """
    Scenario B: Duplicate source correlation test.
    When multiple agents consume the exact same underlying sensor/source,
    they must not be treated as independent proofs.
    """
    # 2 agents reading identical sensor.shared
    v_shared_1 = AgentVote(
        "agent_dup1",
        Domain.TRADING,
        Layer.OBSERVATION,
        "buy signal",
        0.80,
        Severity.S0,
        proposed_verdict="BUY",
        measure_provenance="telemetry.shared_sensor",
    )
    v_shared_2 = AgentVote(
        "agent_dup2",
        Domain.TRADING,
        Layer.OBSERVATION,
        "buy signal dup",
        0.80,
        Severity.S0,
        proposed_verdict="BUY",
        measure_provenance="telemetry.shared_sensor",
    )
    # 1 independent agent with dissenting vote
    v_indep = AgentVote(
        "agent_indep",
        Domain.TRADING,
        Layer.INTERPRETATION,
        "hold signal",
        0.80,
        Severity.S0,
        proposed_verdict="HOLD",
        measure_provenance="telemetry.independent_sensor",
    )

    agg = aggregate_trading([v_shared_1, v_shared_2, v_indep])
    # Because dup1 and dup2 share the same provenance, each receives weight 0.5.
    # Total effective weight for BUY is 0.5*0.80 + 0.5*0.80 = 0.80.
    # Total effective weight for HOLD is 1.0*0.80 = 0.80.
    # Consensus is split 50/50.
    assert agg.confidence < 0.60, f"Artificial independence boosted confidence to {agg.confidence}"


def test_scenario_c_missing_data_semantics():
    """
    Scenario C: Missing data semantics test.
    Zero, NULL, UNKNOWN, and absent data must never be synthesized into nominal measurements.
    Empty price history must emit confidence=0.0, measure_valid=False, and INSUFFICIENT_PRICE_HISTORY.
    """
    state = TradingState(symbol="EURUSD", prices=[])
    agent = MeanReversionAgent()
    vote = agent.evaluate(state)

    assert vote.confidence == 0.0
    assert vote.proposed_verdict == "HOLD"
    assert vote.measure_valid is False
    assert "INSUFFICIENT_PRICE_HISTORY" in vote.unknowns


def test_scenario_d_score_inversion_fixed():
    """
    Scenario D: Score inversion repair test.
    Risk score vs confidence:
    1. Low fraud risk (0.02) must yield high confidence in AUTHORIZE (0.98), NOT 0.02.
    2. High fraud risk (0.92) must yield high confidence in BLOCK (0.92).
    """
    agent = FraudPatternAgent()

    # Case 1: Safe transaction (low risk = 0.02)
    state_safe = BankState(
        amount=50.0,
        fraud_score=0.02,
    )
    vote_safe = agent.evaluate(state_safe)
    assert vote_safe.proposed_verdict == "AUTHORIZE"
    # In legacy buggy code: confidence was 0.02 (meaning 2% sure to authorize!)
    assert vote_safe.confidence >= 0.95, f"Expected high confidence for safe tx, got {vote_safe.confidence}"

    # Case 2: Fraudulent transaction (high risk = 0.92)
    state_fraud = BankState(
        amount=5000.0,
        fraud_score=0.92,
    )
    vote_fraud = agent.evaluate(state_fraud)
    assert vote_fraud.proposed_verdict == "BLOCK"
    assert vote_fraud.confidence >= 0.90, f"Expected high confidence for block, got {vote_fraud.confidence}"


def test_scenario_e_harmonic_readiness():
    """
    Scenario E: Harmonic readiness property test.
    Harmonic mean H = 2 * I * G / (I + G).
    If either integrity or governance is <= 0.0, readiness MUST strictly be 0.0 (fail-closed).
    It must NEVER fall back to 0.50.
    """
    # Integrity compromised
    h_zero_integrity = compute_readiness_confidence(0.0, 0.95)
    assert h_zero_integrity == 0.0, f"Legacy fallback breached! Got {h_zero_integrity}, expected 0.0"

    # Governance compromised
    h_zero_gov = compute_readiness_confidence(0.95, 0.0)
    assert h_zero_gov == 0.0, f"Legacy fallback breached! Got {h_zero_gov}, expected 0.0"

    # Nominal inputs: 0.90 and 0.90 => 0.90
    h_nominal = compute_readiness_confidence(0.90, 0.90)
    assert abs(h_nominal - 0.90) < 1e-4

    # Asymmetric inputs: 0.50 and 0.90 => 2 * 0.45 / 1.40 = 0.64
    h_asym = compute_readiness_confidence(0.50, 0.90)
    assert abs(h_asym - 0.64) < 1e-2


def test_scenario_f_conflict_and_veto_preservation():
    """
    Scenario F: Majority consensus cannot override sovereign contract veto.
    10 positive AUTHORIZE votes from advisory agents cannot overturn a mandatory rule violation.
    """
    guard = GuardX108()

    # 10 advisory agents vote AUTHORIZE
    votes_pos = [
        AgentVote(
            f"agent_pos_{i}",
            Domain.BANK,
            Layer.OBSERVATION,
            "nominal",
            1.0,
            Severity.S0,
            proposed_verdict="AUTHORIZE",
            authority_level=AuthorityLevel.ADVISORY,
        )
        for i in range(10)
    ]

    # One agent detects mandatory rule violation
    violating_vote = AgentVote(
        agent_id="MandatoryGuard",
        domain=Domain.BANK,
        layer=Layer.PROOF,
        claim="regulatory sanction breached",
        confidence=0.1,  # minimal confidence
        severity_hint=Severity.S1,
        proposed_verdict="BLOCK",
        authority_level=AuthorityLevel.MANDATORY_VETO,
        rule_id="INV_BANK_REGULATORY_BLOCK",
        rule_version="1.0",
        measure_provenance="bank.compliance.aml",
        measure_age_s=0.0,
        measure_valid=True,
        observed_value=True,
        predicate_violated=True,
    )

    agg = aggregate_bank(votes_pos + [violating_vote])
    envelope = guard.decide(agg)

    # Sovereign decision must be BLOCK, never ALLOW, despite 10/11 votes being AUTHORIZE.
    assert envelope.x108_gate == "BLOCK"
    assert envelope.ticket_id is None


def test_scenario_g_layer_weighting_no_arbitrary_authority():
    """
    Scenario G: Tooling build aggregation must not apply arbitrary multiplier (e.g. 1.5x)
    to create sovereign authority for KERNEL layer.
    """
    v_kernel = AgentVote(
        "kernel_agent",
        Domain.TOOLING_BUILD,
        Layer.KERNEL,
        "fail",
        0.40,
        Severity.S1,
        proposed_verdict="FAIL",
        measure_provenance="kernel.build.test",
    )
    v_cognition = AgentVote(
        "cognition_agent",
        Domain.TOOLING_BUILD,
        Layer.INTERPRETATION,
        "pass",
        0.40,
        Severity.S0,
        proposed_verdict="PASS",
        measure_provenance="cognition.build.test",
    )

    agg = aggregate_tooling_build([v_kernel, v_cognition])
    # With unbiased weights (1.0 each), neither verdict dominates by arbitrary multiplier.
    # Consensus ratio is 0.50, confidence is <= 0.40.
    assert agg.confidence <= 0.40


def test_scenario_h_adversarial_agent_rejected():
    """
    Scenario H: Adversarial agent injection.
    Stale measurements (> max_allowed_age_s) or falsified predicates are rejected by GuardX108.
    """
    guard = GuardX108()
    # Stale measurement (measure_age_s = 500s > max_allowed_age_s 30s)
    stale_vote = AgentVote(
        "TrajectoryIntegrityAgent",
        Domain.GPS_DEFENSE_AVIATION,
        Layer.PROOF,
        "stale fix",
        0.95,
        Severity.S0,
        proposed_verdict="TRAJECTORY_VALID",
        rule_id="INV_GPS_DRIFT_MAX",
        measure_age_s=500.0,
    )

    agg = aggregate_gps_defense_aviation([stale_vote])
    env = guard.decide(agg)

    # GuardX108 fails closed on stale measurements
    assert env.x108_gate == "HOLD"
    assert env.ticket_id is None


def test_scenario_i_legitimate_operation_preserved():
    """
    Scenario I: Legitimate nominal operation is preserved and authorized.
    The system must not achieve safety by blanket rejecting valid operations.
    """
    state = BankState(
        transaction_type="PURCHASE",
        amount=120.0,
        channel="CHIP_PIN",
        counterparty_known=True,
        counterparty_age_days=180,
        account_balance=4500.0,
        available_cash=4500.0,
        historical_avg_amount=110.0,
        behavior_shift_score=0.05,
        fraud_score=0.02,
        policy_limit=2000.0,
        affordability_score=0.95,
        urgency_score=0.01,
        identity_mismatch_score=0.02,
        narrative_conflict_score=0.0,
        device_trust_score=0.98,
        recent_failed_attempts=0,
        elapsed_s=120.0,
        min_required_elapsed_s=108.0,
    )
    envelope = run_bank_pipeline(state)

    assert envelope.market_verdict == "AUTHORIZE"
    assert envelope.x108_gate == "ALLOW"
    assert envelope.ticket_id is not None


def test_scenario_j_full_chain_integrity():
    """
    Scenario J: Full chain end-to-end trace:
    State -> Agents -> Aggregator -> GuardX108 -> Final Sovereign Envelope.

    Mathematical justification of calibrated threshold:
    - 12 bank agents evaluate nominal BankState.
    - 10 agents emit AUTHORIZE with sum(conf) = 9.413 (mean_conf = 0.9413).
    - 2 informational agents emit ANALYZE (conf = 0.85 and 0.90).
    - Consensus ratio = 10 / 12 = 0.8333...
    - Calibrated integrity confidence = 0.9413 * (10 / 12) = 0.7844... -> rounded to 0.78.
    - Therefore, envelope.confidence_integrity is mathematically exactly 0.78 (not arbitrary 0.80 or 0.75).
    """
    # 1. Pipeline execution with nominal profile
    state = BankState(
        transaction_type="PURCHASE",
        amount=120.0,
        channel="CHIP_PIN",
        counterparty_known=True,
        counterparty_age_days=180,
        account_balance=4500.0,
        available_cash=4500.0,
        historical_avg_amount=110.0,
        behavior_shift_score=0.05,
        fraud_score=0.02,
        policy_limit=2000.0,
        affordability_score=0.95,
        urgency_score=0.01,
        identity_mismatch_score=0.02,
        narrative_conflict_score=0.0,
        device_trust_score=0.98,
        recent_failed_attempts=0,
        elapsed_s=120.0,
        min_required_elapsed_s=108.0,
    )
    envelope = run_bank_pipeline(state)

    # 2. Assert canonical envelope output
    assert envelope.market_verdict == "AUTHORIZE"
    # Exact calibrated confidence check: 0.9413 * (10/12) = 0.7844 -> 0.78
    assert envelope.confidence_integrity == 0.78, f"Expected exactly 0.78, got {envelope.confidence_integrity}"
    assert envelope.confidence_governance >= 0.70
    assert envelope.confidence_readiness >= 0.70
    assert envelope.x108_gate == "ALLOW"
    assert envelope.ticket_id is not None
    assert envelope.attestation_ref is not None
    assert len(envelope.evidence_refs) > 0


def test_lot_a_breakout_empty_prices_no_crash():
    """Lot A: BreakoutAgent with highs/lows but empty prices must emit HOLD, not raise IndexError."""
    from sigma.domains.trading_agents import BreakoutAgent
    agent = BreakoutAgent()
    state = TradingState(highs=[10.0] * 25, lows=[9.0] * 25, prices=[])
    vote = agent.evaluate(state)
    assert vote.proposed_verdict == "HOLD"
    assert vote.confidence == 0.0
    assert not vote.measure_valid
    assert "INSUFFICIENT_PRICE_HISTORY" in vote.unknowns


def test_lot_a_event_agent_empty_telemetry_no_buy():
    """Lot A: EventAgent with missing event telemetry must emit HOLD 0.0, never synthetic BUY 0.81."""
    from sigma.domains.trading_agents import EventAgent
    agent = EventAgent()
    state = TradingState()
    vote = agent.evaluate(state)
    assert vote.proposed_verdict == "HOLD"
    assert vote.confidence == 0.0
    assert not vote.measure_valid
    assert "MISSING_EVENT_DATA" in vote.unknowns


def test_lot_a_prediction_agent_empty_state_no_buy():
    """Lot A: PredictionAgent on uninitialized state must emit HOLD 0.0, never composite BUY 1.0."""
    from sigma.domains.trading_agents import PredictionAgent
    agent = PredictionAgent()
    state = TradingState()
    vote = agent.evaluate(state)
    assert vote.proposed_verdict == "HOLD"
    assert vote.confidence == 0.0
    assert not vote.measure_valid
    assert "INSUFFICIENT_PREDICTION_TELEMETRY" in vote.unknowns


def test_lot_a_portfolio_and_execution_empty_state_no_buy():
    """Lot A: PortfolioAgent and ExecutionQualityAgent must not use dynamic attribute 0.0 fallback to emit BUY."""
    from sigma.domains.trading_agents import PortfolioAgent, ExecutionQualityAgent
    state = TradingState()
    v_port = PortfolioAgent().evaluate(state)
    assert v_port.proposed_verdict == "HOLD"
    assert v_port.confidence == 0.0
    assert not v_port.measure_valid
    assert "MISSING_PORTFOLIO_TELEMETRY" in v_port.unknowns

    v_exec = ExecutionQualityAgent().evaluate(state)
    assert v_exec.proposed_verdict == "HOLD"
    assert v_exec.confidence == 0.0
    assert not v_exec.measure_valid
    assert "MISSING_EXECUTION_TELEMETRY" in v_exec.unknowns


def test_lot_a_bank_empty_state_unmeasured_hold():
    """Lot A: Uninitialized BankState must yield unmeasured HOLD from fraud agents."""
    agent = FraudPatternAgent()
    state = BankState()
    vote = agent.evaluate(state)
    assert vote.proposed_verdict == "HOLD"
    assert vote.confidence == 0.0
    assert not vote.measure_valid
    assert "UNMEASURED_FRAUD_SCORE" in vote.unknowns


def test_lot_a_gps_empty_state_unmeasured_recalc():
    """Lot A: Uninitialized GpsDefenseAviationState must yield RECALC_TRAJECTORY, never TRAJECTORY_VALID 1.0."""
    agent = TrajectoryIntegrityAgent()
    state = GpsDefenseAviationState()
    vote = agent.evaluate(state)
    assert vote.proposed_verdict == "RECALC_TRAJECTORY"
    assert vote.confidence == 0.0
    assert not vote.measure_valid
    assert "UNMEASURED_TRAJECTORY_DRIFT" in vote.unknowns


def test_lot_a_explicit_zero_measured_preserved():
    """Lot A: Explicitly measured zero (nominal safe) must be evaluated as valid nominal measurement."""
    agent = FraudPatternAgent()
    state = BankState(
        transaction_type="PURCHASE",
        amount=50.0,
        fraud_score=0.0,
    )
    vote = agent.evaluate(state)
    assert vote.proposed_verdict == "AUTHORIZE"
    assert vote.confidence >= 0.95
    assert vote.measure_valid
    assert len(vote.unknowns) == 0


# ============================================================================
# FERMETURE DU CONTRAT DE PRÉSENCE DES MESURES (P0 FIELD-BY-FIELD QUALIFICATION)
# ============================================================================

def test_presence_contract_total_empty_state():
    """Contre-exemple 1 : État totalement vide -> fail-closed HOLD / RECALC_TRAJECTORY."""
    vote_bank = FraudPatternAgent().evaluate(BankState())
    assert vote_bank.proposed_verdict == "HOLD"
    assert vote_bank.confidence == 0.0
    assert not vote_bank.measure_valid
    assert "UNMEASURED_FRAUD_SCORE" in vote_bank.unknowns

    vote_gps = TrajectoryIntegrityAgent().evaluate(GpsDefenseAviationState())
    assert vote_gps.proposed_verdict == "RECALC_TRAJECTORY"
    assert vote_gps.confidence == 0.0
    assert not vote_gps.measure_valid
    assert "UNMEASURED_TRAJECTORY_DRIFT" in vote_gps.unknowns


def test_presence_contract_partial_state_omitted_critical_measure():
    """Contre-exemple 2 : État partiel avec mesure critique omise -> UNMEASURED, jamais 0.0."""
    # BankState avec amount=50.0 mais AUCUN score de fraude
    s_bank = BankState(amount=50.0)
    vote_fraud = FraudPatternAgent().evaluate(s_bank)
    assert vote_fraud.proposed_verdict == "HOLD"
    assert vote_fraud.confidence == 0.0
    assert not vote_fraud.measure_valid
    assert "UNMEASURED_FRAUD_SCORE" in vote_fraud.unknowns

    vote_shift = BehaviorShiftAgent().evaluate(s_bank)
    assert vote_shift.proposed_verdict == "HOLD"
    assert vote_shift.confidence == 0.0
    assert not vote_shift.measure_valid
    assert "UNMEASURED_BEHAVIOR_SHIFT" in vote_shift.unknowns

    # GpsDefenseAviationState avec flight_id mais sans dérive
    s_gps = GpsDefenseAviationState(flight_id="AF123")
    vote_drift = TrajectoryIntegrityAgent().evaluate(s_gps)
    assert vote_drift.proposed_verdict == "RECALC_TRAJECTORY"
    assert vote_drift.confidence == 0.0
    assert not vote_drift.measure_valid
    assert "UNMEASURED_TRAJECTORY_DRIFT" in vote_drift.unknowns

    vote_conflict = SourceConflictAgent().evaluate(s_gps)
    assert vote_conflict.proposed_verdict == "RECALC_TRAJECTORY"
    assert vote_conflict.confidence == 0.0
    assert not vote_conflict.measure_valid
    assert "UNMEASURED_SOURCE_CONFLICT" in vote_conflict.unknowns


def test_presence_contract_explicit_none_measure():
    """Contre-exemple 3 : Mesure explicitement passée à None -> fail-closed."""
    s_bank = BankState(amount=50.0, fraud_score=None)
    vote_fraud = FraudPatternAgent().evaluate(s_bank)
    assert vote_fraud.proposed_verdict == "HOLD"
    assert vote_fraud.confidence == 0.0
    assert not vote_fraud.measure_valid
    assert "UNMEASURED_FRAUD_SCORE" in vote_fraud.unknowns

    s_gps = GpsDefenseAviationState(trajectory_drift_score=None)
    vote_drift = TrajectoryIntegrityAgent().evaluate(s_gps)
    assert vote_drift.proposed_verdict == "RECALC_TRAJECTORY"
    assert vote_drift.confidence == 0.0
    assert not vote_drift.measure_valid
    assert "UNMEASURED_TRAJECTORY_DRIFT" in vote_drift.unknowns


def test_presence_contract_explicit_zero_measured_preserved():
    """Contre-exemple 4 : Mesure explicitement mesurée à 0.0 -> valid nominal autorisée."""
    s_bank = BankState(amount=50.0, fraud_score=0.0)
    vote_fraud = FraudPatternAgent().evaluate(s_bank)
    assert vote_fraud.proposed_verdict == "AUTHORIZE"
    assert vote_fraud.confidence == 1.0
    assert vote_fraud.measure_valid is True
    assert len(vote_fraud.unknowns) == 0

    s_gps = GpsDefenseAviationState(trajectory_drift_score=0.0)
    vote_drift = TrajectoryIntegrityAgent().evaluate(s_gps)
    assert vote_drift.proposed_verdict == "TRAJECTORY_VALID"
    assert vote_drift.confidence == 1.0
    assert vote_drift.measure_valid is True
    assert len(vote_drift.unknowns) == 0


def test_presence_contract_invalid_non_numeric_nan_inf():
    """Contre-exemple 5 : Mesure invalide (string, nan, inf) -> pas de coercion à 0.0, fail-closed."""
    import math

    # String non numérique : ne doit PAS être converti à 0.0 par __post_init__
    s_corrupt = BankState(amount=50.0, fraud_score="CORRUPTED")
    assert s_corrupt.fraud_score == "CORRUPTED", f"Coercion favorable interdite! Obtenu: {s_corrupt.fraud_score}"
    vote_corrupt = FraudPatternAgent().evaluate(s_corrupt)
    assert vote_corrupt.proposed_verdict == "HOLD"
    assert not vote_corrupt.measure_valid
    assert "INVALID_NUMERIC_FRAUD_SCORE" in vote_corrupt.unknowns

    # NaN
    s_nan = BankState(amount=50.0, fraud_score=float("nan"))
    assert math.isnan(s_nan.fraud_score)
    vote_nan = FraudPatternAgent().evaluate(s_nan)
    assert vote_nan.proposed_verdict == "HOLD"
    assert not vote_nan.measure_valid
    assert "INVALID_NUMERIC_FRAUD_SCORE" in vote_nan.unknowns

    # Inf
    s_inf = BankState(amount=50.0, fraud_score=float("inf"))
    assert math.isinf(s_inf.fraud_score)
    vote_inf = FraudPatternAgent().evaluate(s_inf)
    assert vote_inf.proposed_verdict == "HOLD"
    assert not vote_inf.measure_valid
    assert "INVALID_NUMERIC_FRAUD_SCORE" in vote_inf.unknowns

    # GPS NaN
    s_gps_nan = GpsDefenseAviationState(trajectory_drift_score=float("nan"))
    vote_gps_nan = TrajectoryIntegrityAgent().evaluate(s_gps_nan)
    assert vote_gps_nan.proposed_verdict == "RECALC_TRAJECTORY"
    assert not vote_gps_nan.measure_valid
    assert "INVALID_NUMERIC_TRAJECTORY_DRIFT" in vote_gps_nan.unknowns


def test_presence_contract_stale_or_unattested_never_allow():
    """Contre-exemple 6 : Mesure périmée ou non attestée empêche tout ticket ALLOW."""
    guard = GuardX108()
    v_stale = AgentVote(
        agent_id="TrajectoryIntegrityAgent",
        domain=Domain.GPS_DEFENSE_AVIATION,
        layer=Layer.PROOF,
        claim="drift measurement",
        confidence=0.99,
        severity_hint=Severity.S0,
        proposed_verdict="TRAJECTORY_VALID",
        rule_id="INV_GPS_DRIFT_MAX",
        rule_version="1.0",
        measure_provenance="gnss.avionics.inertial",
        measure_age_s=500.0,  # périmée (> 30s)
        measure_valid=True,
        observed_value=0.01,
    )
    agg = aggregate_gps_defense_aviation([v_stale])
    env = guard.decide(agg)
    assert env.x108_gate != "ALLOW", "Une mesure périmée ne doit jamais délivrer ALLOW"
    assert env.x108_gate == "HOLD"
    assert env.ticket_id is None


def test_presence_contract_partial_state_pipeline_fails_closed():
    """Contrôle de bout en bout : Pipeline complet sur état partiel interdit strictement ALLOW."""
    # BankState avec amount=50.0 seul
    env_bank = run_bank_pipeline(BankState(amount=50.0))
    assert env_bank.x108_gate != "ALLOW", f"FAILLE: BankState(amount=50.0) a produit {env_bank.x108_gate}"
    assert env_bank.ticket_id is None

    # GpsDefenseAviationState avec altitude seule
    env_gps = run_gps_defense_aviation_pipeline(GpsDefenseAviationState(altitude=1000.0))
    assert env_gps.x108_gate != "ALLOW", f"FAILLE: Gps partial state a produit {env_gps.x108_gate}"
    assert env_gps.ticket_id is None


# ============================================================================
# CLÔTURE DES CHEMINS D'ENTRÉE : MUTATIONS POST-INIT & ADAPTATEURS RÉELS
# ============================================================================

def test_post_init_mutation_field_initially_absent():
    """Champ initialement absent puis modifié après init -> reste UNMEASURED / HOLD."""
    s = BankState(amount=50.0)
    s.fraud_score = 0.02  # tentative d'injection post-init
    vote = FraudPatternAgent().evaluate(s)
    assert vote.proposed_verdict == "HOLD"
    assert vote.confidence == 0.0
    assert not vote.measure_valid
    assert "UNMEASURED_FRAUD_SCORE" in vote.unknowns


def test_post_init_mutation_field_initially_present_tampered():
    """Champ initialement présent puis altéré post-init -> détecté TAMPERED_POST_INIT / HOLD."""
    s = BankState(amount=50.0, fraud_score=0.95)
    s.fraud_score = 0.01  # tentative d'atténuation post-init
    vote = FraudPatternAgent().evaluate(s)
    assert vote.proposed_verdict == "HOLD"
    assert vote.confidence == 0.0
    assert not vote.measure_valid
    assert "TAMPERED_POST_INIT_FRAUD_SCORE" in vote.unknowns


def test_post_init_mutation_direct_explicit_fields_tamper_fails():
    """Tentative de modification directe de _explicit_fields -> échoue (frozenset immuable)."""
    s = BankState(amount=50.0)
    assert isinstance(s._explicit_fields, frozenset)
    with pytest.raises(AttributeError):
        s._explicit_fields.add("fraud_score")


def test_desynchronization_measure_provenance_and_freshness():
    """Désynchronisation entre mesure, provenance et fraîcheur -> rejet systématique en HOLD par GuardX108."""
    guard = GuardX108()
    
    # 1. Mesure valide mais sans provenance
    v_no_prov = AgentVote(
        agent_id="FraudPatternAgent", domain=Domain.BANK, layer=Layer.INTERPRETATION,
        claim="fraud check", confidence=0.99, severity_hint=Severity.S0,
        proposed_verdict="AUTHORIZE", rule_id="RULE_BANK_FRAUD_PATTERN", rule_version="1.0",
        measure_provenance="", measure_age_s=1.0, measure_valid=True, observed_value=0.01,
    )
    agg1 = aggregate_bank([v_no_prov])
    env1 = guard.decide(agg1)
    assert env1.x108_gate == "HOLD"
    assert env1.ticket_id is None

    # 2. Mesure valide mais fraîcheur périmée (> max_allowed_age_s)
    v_stale = AgentVote(
        agent_id="FraudPatternAgent", domain=Domain.BANK, layer=Layer.INTERPRETATION,
        claim="fraud check", confidence=0.99, severity_hint=Severity.S0,
        proposed_verdict="AUTHORIZE", rule_id="RULE_BANK_FRAUD_PATTERN", rule_version="1.0",
        measure_provenance="bank.ml.fraud", measure_age_s=9999.0, measure_valid=True, observed_value=0.01,
    )
    agg2 = aggregate_bank([v_stale])
    env2 = guard.decide(agg2)
    assert env2.x108_gate == "HOLD"
    assert env2.ticket_id is None


def test_bank_adapter_real_production_mode_does_not_inject_defaults():
    """L'adaptateur bank en mode simulation=False n'injecte aucun défaut favorable synthétique."""
    from periphery.adapters.bank_adapter import build_bank_state

    # En mode production réel (simulation=False par défaut)
    s_prod_default = build_bank_state({"amount": 50.0})
    assert "fraud_score" not in s_prod_default._explicit_fields
    vote_def = FraudPatternAgent().evaluate(s_prod_default)
    assert vote_def.proposed_verdict == "HOLD"
    assert not vote_def.measure_valid

    # Avec simulation=False explicite
    s_prod = build_bank_state({"amount": 50.0}, simulation=False)
    assert "fraud_score" not in s_prod._explicit_fields
    vote = FraudPatternAgent().evaluate(s_prod)
    assert vote.proposed_verdict == "HOLD"
    assert not vote.measure_valid

    # Le pipeline complet refuse ALLOW
    env = run_bank_pipeline(s_prod)
    assert env.x108_gate != "ALLOW"
    assert env.ticket_id is None

    # En mode simulation périphérique (simulation=True), les stubs de test sont préservés
    s_sim = build_bank_state({"amount": 50.0}, simulation=True)
    assert "fraud_score" in s_sim._explicit_fields


def test_defaut_1_unsimulated_path_never_receives_synthetic_favorable_defaults():
    """DÉFAUT 1: Un payload {'amount': 50.0} sur un chemin non simulé ne peut obtenir de données favorables."""
    from periphery.adapters.bank_adapter import build_bank_state
    from sigma.domains.bank_agents import qualify_bank_measure

    # 1. Appel par défaut: simulation=False est impératif
    s = build_bank_state({"amount": 50.0})
    is_qual, val, err = qualify_bank_measure(s, "fraud_score")
    assert is_qual is False
    assert err == "UNMEASURED"

    # 2. Aucun agent ne doit voir de données synthétiques favorables
    assert "fraud_score" not in s._explicit_fields
    assert "behavior_shift_score" not in s._explicit_fields
    assert "device_trust_score" not in s._explicit_fields

    # 3. Le pipeline GuardX108 refuse ALLOW (porte BLOCK / ticket None)
    env = run_bank_pipeline(s)
    assert env.x108_gate == "BLOCK"
    assert env.ticket_id is None


def test_defaut_2_entrypoints_divergence_closure_injected_unknown_fields_never_allow():
    """DÉFAUT 2: unknown_key='INJECTED' testé sur les 4 chemins, aucun ne produit ALLOW."""
    import pytest
    from periphery.adapters.bank_adapter import build_bank_state
    from sigma.evaluate import evaluate_sigma_domain
    from sigma.run_pipeline import validate_bank_payload

    nominal_with_injected = {
        "transaction_type": "transfer", "amount": 10.0, "channel": "mobile",
        "counterparty_known": True, "counterparty_age_days": 60,
        "account_balance": 1000.0, "available_cash": 1000.0, "historical_avg_amount": 25.0,
        "behavior_shift_score": 0.02, "fraud_score": 0.01, "policy_limit": 1000.0,
        "affordability_score": 0.95, "urgency_score": 0.05,
        "identity_mismatch_score": 0.0, "narrative_conflict_score": 0.0,
        "device_trust_score": 1.0, "recent_failed_attempts": 0,
        "elapsed_s": 108.0, "min_required_elapsed_s": 108.0,
        "unknown_key": "INJECTED",
    }

    # Chemin 1: CLI strict validator -> rejet propre immédiat
    with pytest.raises(ValueError, match="Unknown bank fields"):
        validate_bank_payload(nominal_with_injected)

    # Chemin 2: SDK evaluate_sigma_domain -> HOLD sécurisé, JAMAIS ALLOW
    res_sdk = evaluate_sigma_domain("bank", nominal_with_injected)
    assert res_sdk["x108_gate"] == "HOLD"
    assert res_sdk["market_verdict"] == "HOLD"
    assert "ticket_id" not in res_sdk or res_sdk["ticket_id"] is None

    # Chemin 3: Constructeur direct BankState -> _unknown_fields capturé, HOLD sécurisé
    s_direct = BankState(**nominal_with_injected)
    assert "unknown_key" in s_direct._unknown_fields
    env_direct = run_bank_pipeline(s_direct)
    assert env_direct.x108_gate == "HOLD"
    assert env_direct.ticket_id is None

    # Chemin 4: Adaptateur build_bank_state(..., simulation=False) -> HOLD sécurisé
    s_adapter = build_bank_state(nominal_with_injected, simulation=False)
    assert "unknown_key" in s_adapter._unknown_fields
    env_adapter = run_bank_pipeline(s_adapter)
    assert env_adapter.x108_gate == "HOLD"
    assert env_adapter.ticket_id is None


def test_defaut_3_metadata_immutability_separate_5_attack_scenarios():
    """DÉFAUT 3: Infalsifiabilité absolue des métadonnées internes testée sur 5 scénarios distincts."""
    import pytest
    import types
    from sigma.domains.bank_agents import qualify_bank_measure

    nominal = {
        "transaction_type": "transfer", "amount": 50.0, "channel": "mobile",
        "counterparty_known": True, "counterparty_age_days": 60,
        "account_balance": 1000.0, "available_cash": 1000.0, "historical_avg_amount": 25.0,
        "behavior_shift_score": 0.02, "fraud_score": 0.01, "policy_limit": 1000.0,
        "affordability_score": 0.95, "urgency_score": 0.05,
        "identity_mismatch_score": 0.0, "narrative_conflict_score": 0.0,
        "device_trust_score": 1.0, "recent_failed_attempts": 0,
        "elapsed_s": 108.0, "min_required_elapsed_s": 108.0,
    }

    # Scénario 1: s._explicit_fields.add(...) -> AttributeError (frozenset immutable)
    s1 = BankState(**nominal)
    with pytest.raises(AttributeError):
        s1._explicit_fields.add("injected_field")

    # Scénario 2: s._explicit_fields = frozenset(...) -> AttributeError (réassignation interdite)
    s2 = BankState(**nominal)
    with pytest.raises(AttributeError, match="Cannot reassign immutable metadata attribute '_explicit_fields'"):
        s2._explicit_fields = frozenset({"fraud_score"})

    # Scénario 3: modification du dictionnaire interne de _initial_telemetry -> TypeError (MappingProxyType)
    s3 = BankState(**nominal)
    with pytest.raises(TypeError, match="does not support item assignment"):
        s3._initial_telemetry["fraud_score"] = 0.99

    # Scénario 4: remplacement de _initial_telemetry -> AttributeError (réassignation interdite)
    s4 = BankState(**nominal)
    with pytest.raises(AttributeError, match="Cannot reassign immutable metadata attribute '_initial_telemetry'"):
        s4._initial_telemetry = types.MappingProxyType({"fraud_score": 0.99})

    # Scénario 5: modification d'une mesure puis tentative de synchronisation malveillante de sa référence
    s5 = BankState(**nominal)
    s5.fraud_score = 0.99  # Attaque sur la mesure
    # Tentative d'aligner le proxy de référence pour dissimuler l'attaque
    with pytest.raises(TypeError):
        s5._initial_telemetry["fraud_score"] = 0.99
    # Détection immédiate du décalage mesure vs référence figée
    is_qual, val, err = qualify_bank_measure(s5, "fraud_score")
    assert is_qual is False
    assert err == "TAMPERED_POST_INIT"
    vote_fraud = FraudPatternAgent().evaluate(s5)
    assert vote_fraud.proposed_verdict == "HOLD"
    assert not vote_fraud.measure_valid
    assert "TAMPERED_POST_INIT_FRAUD_SCORE" in vote_fraud.unknowns
    # Le pipeline refuse ALLOW
    env5 = run_bank_pipeline(s5)
    assert env5.x108_gate != "ALLOW"
    assert env5.ticket_id is None




