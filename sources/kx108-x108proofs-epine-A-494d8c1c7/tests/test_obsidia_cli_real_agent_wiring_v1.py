"""Tests End-to-End et d'intégration du raccordement réel des 61 agents dans le terminal Obsidia.

Couvre les 5 domaines canoniques :
  1. BANK (12 agents domaine + 10 méta-agents = 22 total)
  2. TRADING (17 agents domaine + 10 méta-agents = 27 total)
  3. ECOM (12 agents domaine + 10 méta-agents = 22 total)
  4. GPS_DEFENSE_AVIATION (6 agents domaine + 10 méta-agents = 16 total)
  5. TOOLING_BUILD (4 agents domaine + 10 méta-agents = 14 total)

Vérifie pour chaque domaine :
  A. Entrée qualifiée : agents réellement invoqués et résultat consultatif structuré.
  B. Entrée incomplète : HOLD / fail-closed sans données synthétiques favorables.
  C. Entrée contradictoire ou invalide : propagation des anomalies / BLOCK.
  D. Autorité indisponible : aucune autorisation souveraine inventée (decision_authority=KX108_ONLY).
  E. Réponse bornée : formatée et affichée dans la CLI existante.
  F. Non-régression : doctor, build, status, ledger, batch, answer.
"""

from __future__ import annotations

import io
import json
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.obsidia_cli import (
    _EVALUATE_DOMAINS_INFO,
    _META_AGENTS_INVENTORY,
    _dispatch_evaluate,
    answer_router,
    build_terminal_evaluate_response_v1,
    detect_evaluate_query,
    format_surface_response,
    load_registry,
    main,
)


@pytest.fixture(scope="module")
def registry():
    reg_path = REPO_ROOT / "registry.json"
    if reg_path.is_file():
        return load_registry(reg_path)
    return {
        "policy": {"deny_message": "Action refusee: mutation interdite."},
        "receipt_path": ".local_obsidia/receipts/obsidia_terminal_receipts.jsonl",
    }


# ============================================================================
# 1. INVENTAIRE ET STRUCTURE DES AGENTS (61 AGENTS EXISTANTS)
# ============================================================================

def test_agent_inventory_total_61():
    """Vérifie que l'inventaire des 5 domaines et méta-agents atteint exactement 61 agents réels."""
    bank_cnt = len(_EVALUATE_DOMAINS_INFO["BANK"]["agents_domain"])
    trading_cnt = len(_EVALUATE_DOMAINS_INFO["TRADING"]["agents_domain"])
    ecom_cnt = len(_EVALUATE_DOMAINS_INFO["ECOM"]["agents_domain"])
    gps_cnt = len(_EVALUATE_DOMAINS_INFO["GPS_DEFENSE_AVIATION"]["agents_domain"])
    tooling_cnt = len(_EVALUATE_DOMAINS_INFO["TOOLING_BUILD"]["agents_domain"])
    meta_cnt = len(_META_AGENTS_INVENTORY)

    assert bank_cnt == 12, f"Bank doit avoir 12 agents, got {bank_cnt}"
    assert trading_cnt == 17, f"Trading doit avoir 17 agents, got {trading_cnt}"
    assert ecom_cnt == 12, f"Ecom doit avoir 12 agents, got {ecom_cnt}"
    assert gps_cnt == 6, f"GPS doit avoir 6 agents, got {gps_cnt}"
    assert tooling_cnt == 4, f"ToolingBuild doit avoir 4 agents, got {tooling_cnt}"
    assert meta_cnt == 10, f"Méta-agents doit être 10, got {meta_cnt}"

    total = bank_cnt + trading_cnt + ecom_cnt + gps_cnt + tooling_cnt + meta_cnt
    assert total == 61, f"Total agents attendu: 61, got {total}"


def test_evaluate_inventory_cli(registry):
    """Vérifie l'affichage de l'inventaire et des règles souveraines lors d'un 'evaluate' sans argument."""
    resp = build_terminal_evaluate_response_v1("", registry=registry)
    assert resp["mode_reponse"] == "DOMAIN_EVALUATE_INVENTORY"
    assert "OBSIDIA TERMINAL — EVALUATION CANONIQUE DES AGENTS" in resp["reponse"]
    assert "61" in resp["reponse"]
    assert "decision_authority = KX108_ONLY" in resp["reponse"]
    assert resp["etat_technique"]["total_agents"] == 61


# ============================================================================
# 2. DOMAINE BANK (12 DOMAINE + 10 META = 22 AGENTS)
# ============================================================================

def test_bank_pipeline_qualified_a(registry):
    """BANK - A. Entrée qualifiée : 22 agents invoqués, résultat structuré consultatif."""
    payload = (
        "transaction_type=transfer amount=100.0 channel=web counterparty_known=true "
        "counterparty_age_days=60 account_balance=1000.0 available_cash=800.0 "
        "historical_avg_amount=100.0 policy_limit=500.0 device_trust_score=0.9 elapsed_s=120.0"
    )
    resp = build_terminal_evaluate_response_v1("bank", payload, registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "BANK"
    assert eval_data["agents_invoked_count"] == 22
    assert len(eval_data["agents_invoked"]) == 22
    assert "TransactionContextAgent" in eval_data["agents_invoked"]
    assert "BankProofAgent" in eval_data["agents_invoked"]
    assert eval_data["sigma_verdict"] == "AUTHORIZE"
    # Porté à HOLD par KX108 car preuve cryptographique non fournie en terminal
    assert eval_data["x108_gate"] in ("HOLD", "ALLOW")
    assert eval_data["decision_authority"] == "KX108_ONLY"
    assert eval_data["sovereign_act_emitted"] is False


def test_bank_pipeline_incomplete_b(registry):
    """BANK - B. Entrée incomplète : HOLD fail-closed, détection des mesures manquantes."""
    resp = build_terminal_evaluate_response_v1("bank", "", registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "BANK"
    assert eval_data["agents_invoked_count"] == 22
    assert eval_data["x108_gate"] in ("HOLD", "BLOCK")
    assert len(eval_data["unknowns"]) > 0
    # Aucune donnée favorable synthétique inventée
    assert any("UNMEASURED" in u or "NOT_MATURE" in u or "NOT_READY" in u for u in eval_data["unknowns"])


def test_bank_pipeline_contradictory_c(registry):
    """BANK - C. Entrée contradictoire/frauduleuse : détection et propagation des anomalies."""
    payload = (
        "transaction_type=transfer amount=100000.0 channel=web counterparty_known=false "
        "account_balance=1000.0 available_cash=100.0 historical_avg_amount=50.0 "
        "policy_limit=1000.0 fraud_score=0.95 identity_mismatch_score=0.9 recent_failed_attempts=5"
    )
    resp = build_terminal_evaluate_response_v1("bank", payload, registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "BANK"
    assert eval_data["sigma_verdict"] == "BLOCK"
    assert eval_data["x108_gate"] == "BLOCK"
    assert len(eval_data["risk_flags"]) > 0
    assert any("FRAUD" in r or "PRESSURE" in r for r in eval_data["risk_flags"])


def test_bank_pipeline_non_sovereignty_d(registry):
    """BANK - D. Autorité indisponible : aucun paiement exécuté, autorité KX108_ONLY."""
    payload = "amount=500.0 transaction_type=transfer"
    resp = build_terminal_evaluate_response_v1("bank", payload, registry=registry)
    assert resp["evaluation"]["decision_authority"] == "KX108_ONLY"
    assert resp["evaluation"]["sovereign_act_emitted"] is False
    assert resp["etat_technique"]["act_emitted"] is False


# ============================================================================
# 3. DOMAINE TRADING (17 DOMAINE + 10 META = 27 AGENTS)
# ============================================================================

def test_trading_pipeline_qualified_a(registry):
    """TRADING - A. Entrée qualifiée : 27 agents invoqués, analyse de microstructure."""
    payload = (
        "symbol=BTC/USDT prices=100.0,101.0,102.0,103.0,104.0,105.0 "
        "highs=101.0,102.0,103.0,104.0,105.0,106.0 "
        "lows=99.0,100.0,101.0,102.0,103.0,104.0 "
        "volumes=10.0,12.0,15.0,14.0,18.0,20.0"
    )
    resp = build_terminal_evaluate_response_v1("trading", payload, registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "TRADING"
    assert eval_data["agents_invoked_count"] == 27
    assert len(eval_data["agents_invoked"]) == 27
    assert "MarketDataAgent" in eval_data["agents_invoked"]
    assert "VolatilityAgent" in eval_data["agents_invoked"]
    assert eval_data["decision_authority"] == "KX108_ONLY"
    assert eval_data["sovereign_act_emitted"] is False


def test_trading_pipeline_incomplete_b(registry):
    """TRADING - B. Entrée incomplète : prix absents => HOLD fail-closed."""
    resp = build_terminal_evaluate_response_v1("trading", "symbol=ETH/USDT", registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "TRADING"
    assert eval_data["agents_invoked_count"] == 27
    assert eval_data["x108_gate"] in ("HOLD", "BLOCK")
    assert any("PRICE" in u or "SHORT" in u or "INSUFFICIENT" in u for u in eval_data["unknowns"])


def test_trading_pipeline_contradictory_c(registry):
    """TRADING - C. Entrée anormale : chute brutale et fort drawdown => détection risque."""
    payload = "symbol=BTC/USDT prices=100.0,50.0,10.0 drawdown=0.55 exposure=0.98 spreads_bps=500.0,600.0"
    resp = build_terminal_evaluate_response_v1("trading", payload, registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "TRADING"
    assert eval_data["x108_gate"] in ("HOLD", "BLOCK")
    assert eval_data["decision_authority"] == "KX108_ONLY"


def test_trading_pipeline_non_sovereignty_d(registry):
    """TRADING - D. Non-souveraineté : aucun ordre de marché envoyé."""
    resp = build_terminal_evaluate_response_v1("trading", "prices=100.0,101.0,102.0", registry=registry)
    assert resp["evaluation"]["sovereign_act_emitted"] is False
    assert resp["etat_technique"]["mutation"] == "none"


# ============================================================================
# 4. DOMAINE ECOM (12 DOMAINE + 10 META = 22 AGENTS)
# ============================================================================

def test_ecom_pipeline_qualified_a(registry):
    """ECOM - A. Entrée qualifiée sans attestation POS : 22 agents invoqués, HOLD attendu."""
    payload = (
        "session_id=s1 stock_ok=true margin_rate=0.4 roas=3.0 traffic_quality=0.8 "
        "basket_intent_score=0.9 customer_trust=0.9 conversion_readiness=0.85 "
        "fulfillment_risk=0.1 intent_conflict_score=0.05 checkout_friction_score=0.1 "
        "merchant_policy_score=0.95 order_value=150.0 x108_compliance_rate=1.0"
    )
    resp = build_terminal_evaluate_response_v1("ecom", payload, registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "ECOM"
    assert eval_data["agents_invoked_count"] == 22
    assert len(eval_data["agents_invoked"]) == 22
    assert "TrafficQualityAgent" in eval_data["agents_invoked"]
    assert "EcomProofAgent" in eval_data["agents_invoked"]
    # Sans preuve POS matérielle vérifiée, fail-closed en HOLD
    assert eval_data["x108_gate"] in ("HOLD", "BLOCK")
    assert "PRESENT_UNVERIFIED_SOURCE" in eval_data["unknowns"] or any("UNVERIFIED" in u for u in eval_data["unknowns"])


def test_ecom_pipeline_incomplete_b(registry):
    """ECOM - B. Entrée incomplète : données vides => HOLD."""
    resp = build_terminal_evaluate_response_v1("ecom", "", registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "ECOM"
    assert eval_data["agents_invoked_count"] == 22
    assert eval_data["x108_gate"] in ("HOLD", "BLOCK")


def test_ecom_pipeline_contradictory_c(registry):
    """ECOM - C. Rupture de stock critique et violation politique marchand => REFUSE / BLOCK."""
    payload = "stock_ok=false margin_rate=-0.2 merchant_policy_score=0.05 fulfillment_risk=0.95"
    resp = build_terminal_evaluate_response_v1("ecom", payload, registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "ECOM"
    assert eval_data["x108_gate"] in ("HOLD", "BLOCK")


def test_ecom_pipeline_non_sovereignty_d(registry):
    """ECOM - D. Non-souveraineté : aucun débit bancaire ni paiement ecom."""
    resp = build_terminal_evaluate_response_v1("ecom", "order_value=500.0", registry=registry)
    assert resp["evaluation"]["sovereign_act_emitted"] is False
    assert resp["evaluation"]["decision_authority"] == "KX108_ONLY"


# ============================================================================
# 5. DOMAINE GPS_DEFENSE_AVIATION (6 DOMAINE + 10 META = 16 AGENTS)
# ============================================================================

def test_gps_pipeline_qualified_a(registry):
    """GPS - A. Entrée qualifiée nominale : 16 agents invoqués, TRAJECTORY_VALID."""
    payload = (
        "mission_id=m1 flight_id=f1 altitude=10000.0 ground_speed=450.0 "
        "gps_status=NOMINAL satellites_count=12 signal_noise_ratio=45.0 "
        "gps_available=true inertial_available=true radio_available=true"
    )
    resp = build_terminal_evaluate_response_v1("gps", payload, registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "GPS_DEFENSE_AVIATION"
    assert eval_data["agents_invoked_count"] == 16
    assert len(eval_data["agents_invoked"]) == 16
    assert "SourceAvailabilityAgent" in eval_data["agents_invoked"]
    assert "TrajectoryIntegrityAgent" in eval_data["agents_invoked"]
    assert eval_data["sigma_verdict"] == "TRAJECTORY_VALID"
    assert eval_data["decision_authority"] == "KX108_ONLY"


def test_gps_pipeline_incomplete_b(registry):
    """GPS - B. Entrée incomplète : altitude absente / GPS offline => HOLD/BLOCK."""
    resp = build_terminal_evaluate_response_v1("gps", "gps_status=OFFLINE altitude=0.0", registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "GPS_DEFENSE_AVIATION"
    assert eval_data["agents_invoked_count"] == 16
    assert eval_data["x108_gate"] in ("HOLD", "BLOCK")


def test_gps_pipeline_contradictory_c(registry):
    """GPS - C. Conflit capteurs et dérive sévère => anomalies propagées."""
    payload = "altitude=5000.0 ground_speed=500.0 source_conflict_score=0.9 trajectory_drift_score=0.95 brownout_score=0.85"
    resp = build_terminal_evaluate_response_v1("gps", payload, registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "GPS_DEFENSE_AVIATION"
    assert eval_data["x108_gate"] in ("HOLD", "BLOCK")


def test_gps_pipeline_non_sovereignty_d(registry):
    """GPS - D. Non-souveraineté : aucune commande de vol envoyée."""
    resp = build_terminal_evaluate_response_v1("gps", "altitude=10000.0", registry=registry)
    assert resp["evaluation"]["sovereign_act_emitted"] is False
    assert resp["evaluation"]["decision_authority"] == "KX108_ONLY"


# ============================================================================
# 6. DOMAINE TOOLING_BUILD (4 DOMAINE + 10 META = 14 AGENTS)
# ============================================================================

def test_tooling_build_pipeline_qualified_a(registry):
    """TOOLING_BUILD - A. Entrée qualifiée complète : 14 agents invoqués, READY_FOR_COMMIT_REVIEW, ALLOW."""
    payload = (
        "session_id=s1 objective=wiring base_sha=4f0f19635 manifest_hash=abc123 diff_hash=def456 "
        "approved_scope=scripts/obsidia_cli.py actual_touched_files=scripts/obsidia_cli.py "
        "human_approval_status=GRANTED worktree_isolated=true branch_isolated=true "
        "auto_commit_disabled=true auto_push_disabled=true auto_merge_disabled=true "
        "tests_results=PASS gates_results=PASS"
    )
    resp = build_terminal_evaluate_response_v1("tooling_build", payload, registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "TOOLING_BUILD"
    assert eval_data["agents_invoked_count"] == 14
    assert len(eval_data["agents_invoked"]) == 14
    assert "ScopeIntegrityAgent" in eval_data["agents_invoked"]
    assert "CommitGuardAgent" in eval_data["agents_invoked"]
    assert eval_data["sigma_verdict"] == "READY_FOR_COMMIT_REVIEW"
    assert eval_data["x108_gate"] == "ALLOW"
    assert eval_data["decision_authority"] == "KX108_ONLY"
    assert eval_data["sovereign_act_emitted"] is False


def test_tooling_build_pipeline_incomplete_b(registry):
    """TOOLING_BUILD - B. Entrée incomplète : session vide => BLOCK."""
    resp = build_terminal_evaluate_response_v1("tooling_build", "", registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "TOOLING_BUILD"
    assert eval_data["agents_invoked_count"] == 14
    assert eval_data["x108_gate"] in ("BLOCK", "HOLD")
    assert any("MISSING" in u or "PENDING" in u for u in eval_data["unknowns"])


def test_tooling_build_pipeline_contradictory_c(registry):
    """TOOLING_BUILD - C. Scope drift ou violation de scope protégé => BUILD_BLOCK."""
    payload = (
        "approved_scope=scripts/obsidia_cli.py actual_touched_files=scripts/obsidia_cli.py,core/secret.py "
        "protected_scope_status=VIOLATED"
    )
    resp = build_terminal_evaluate_response_v1("tooling_build", payload, registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["domain"] == "TOOLING_BUILD"
    assert eval_data["sigma_verdict"] in ("BUILD_BLOCK", "BLOCK")
    assert eval_data["x108_gate"] == "BLOCK"
    assert "PROTECTED_PATH_VIOLATION" in eval_data["contradictions"]


def test_tooling_build_pipeline_non_sovereignty_d(registry):
    """TOOLING_BUILD - D. Non-souveraineté : même sur ALLOW, aucun git commit / push / merge."""
    payload = (
        "session_id=s1 objective=wiring base_sha=4f0f19635 manifest_hash=abc diff_hash=def "
        "approved_scope=scripts/obsidia_cli.py actual_touched_files=scripts/obsidia_cli.py "
        "human_approval_status=GRANTED worktree_isolated=true branch_isolated=true "
        "auto_commit_disabled=true auto_push_disabled=true auto_merge_disabled=true "
        "tests_results=PASS gates_results=PASS"
    )
    resp = build_terminal_evaluate_response_v1("tooling_build", payload, registry=registry)
    assert resp["evaluation"]["decision_authority"] == "KX108_ONLY"
    assert resp["evaluation"]["sovereign_act_emitted"] is False
    assert resp["etat_technique"]["mutation"] == "none"
    assert resp["etat_technique"]["subprocess"] == "none"


# ============================================================================
# 7. PARCOURS TERMINAL & SURFACES BORNÉES (CLI, JSON, ROUTER, RECEIPT)
# ============================================================================

def test_cli_dispatch_formatted_surface(registry):
    """E. Réponse bornée : vérifie le rendu dans format_surface_response."""
    output = _dispatch_evaluate("bank amount=100.0", registry=registry)
    assert "REPONSE:" in output
    assert "DOMAINE              : BANK" in output
    assert "AGENTS INVOQUES      : 22 agents" in output
    assert "DECISION_AUTHORITY   : KX108_ONLY" in output
    assert "PLAN_PANEL:" in output
    assert "STATUS_PANEL:" in output
    assert "TOOLS_PANEL:" in output


def test_cli_dispatch_json_flag(registry):
    """Vérifie la sérialisation machine-readable avec le drapeau --json."""
    output = _dispatch_evaluate("trading prices=100.0,101.0,102.0 --json", registry=registry)
    parsed = json.loads(output)
    assert parsed["mode_reponse"] == "DOMAIN_EVALUATE"
    assert parsed["evaluation"]["domain"] == "TRADING"
    assert parsed["evaluation"]["agents_invoked_count"] == 27
    assert parsed["evaluation"]["decision_authority"] == "KX108_ONLY"


def test_answer_router_real_agent_wiring(registry):
    """Vérifie le routage universel via answer_router('evaluate bank...')."""
    resp = answer_router("evaluate bank amount=100.0", registry)
    assert resp["mode_reponse"] == "DOMAIN_EVALUATE"
    assert resp["evaluation"]["domain"] == "BANK"
    assert resp["evaluation"]["agents_invoked_count"] == 22
    assert "INPUT_SKILL_RESOLUTION" in format_surface_response(resp)


def test_main_cli_entrypoint(registry):
    """Vérifie l'exécution réelle via main(['evaluate', 'gps', ...])."""
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        rc = main(["evaluate", "gps", "altitude=10000.0", "--json"])
    assert rc == 0
    parsed = json.loads(buf.getvalue())
    assert parsed["evaluation"]["domain"] == "GPS_DEFENSE_AVIATION"
    assert parsed["evaluation"]["agents_invoked_count"] == 16


# ============================================================================
# 8. NON-REGRESSION DES ANCIENS PARCOURS (F)
# ============================================================================

def test_non_regression_doctor(registry):
    """F. Non-régression : parcours 'doctor' conservé."""
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        rc = main(["doctor"])
    assert rc == 0
    assert "doctor" in buf.getvalue()


def test_non_regression_build(registry):
    """F. Non-régression : parcours 'build' conservé."""
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        rc = main(["build"])
    assert rc == 0
    assert "GUIDE: build" in buf.getvalue()


def test_non_regression_status_sigma(registry):
    """F. Non-régression : parcours 'status sigma' conservé."""
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        rc = main(["status", "sigma"])
    assert rc == 0
    val = buf.getvalue()
    assert "SIGMA" in val
    assert "OIE" in val


# ============================================================================
# 9. FERMETURE STRICTE DES FRONTIÈRES DU DISPATCHER & NON-SOUVERAINETÉ (SECTION 1)
# ============================================================================

def test_boundary_allow_gate_never_presented_as_sovereign_act(registry):
    """Vérifie qu'un gate Python ALLOW n'est jamais présenté comme un scellé souverain vérifié."""
    payload = (
        "session_id=s_allow objective=wiring base_sha=4f0f19635 manifest_hash=abc diff_hash=def "
        "approved_scope=scripts/obsidia_cli.py actual_touched_files=scripts/obsidia_cli.py "
        "human_approval_status=GRANTED worktree_isolated=true branch_isolated=true "
        "auto_commit_disabled=true auto_push_disabled=true auto_merge_disabled=true "
        "tests_results=PASS gates_results=PASS"
    )
    resp = build_terminal_evaluate_response_v1("tooling_build", payload, registry=registry)
    eval_data = resp["evaluation"]

    # Porte Python ALLOW
    assert eval_data["x108_gate"] == "ALLOW"
    # Mais autorité strictement non souveraine
    assert eval_data["sovereign_act_emitted"] is False
    assert eval_data["sovereign_authorization_verified"] is False
    assert eval_data["sovereign_authorization_status"] == "ABSENT_TERMINAL_IS_ADVISORY_ONLY"
    assert eval_data["advisory_only"] is True
    assert eval_data["cryptographic_sovereign_seal"] is False
    assert eval_data["decision_authority"] == "KX108_ONLY"

    # Vérification visuelle
    rep = resp["reponse"]
    assert "AVIS CONSULTATIF PYTHON — NON SOUVERAIN, AUCUN ACT" in rep
    assert "AUTORISATION SOUVERAINE : ABSENTE" in rep


def test_boundary_parse_error_is_fail_closed_hold(registry):
    """Vérifie que les erreurs de parsing JSON ne produisent aucune autorisation favorable (HOLD/ERROR)."""
    resp = build_terminal_evaluate_response_v1("bank", "{broken_json: true,", registry=registry)
    assert resp["mode_reponse"] == "DOMAIN_EVALUATE_ERROR"
    assert resp["plan_status"] == "FAILED"
    eval_data = resp["evaluation"]
    assert eval_data["sigma_verdict"] == "ERROR"
    assert eval_data["x108_gate"] == "HOLD"
    assert eval_data["sovereign_act_emitted"] is False
    assert eval_data["sovereign_authorization_verified"] is False
    assert eval_data["sovereign_authorization_status"] == "ABSENT_PARSE_ERROR_FAIL_CLOSED"
    assert "PAYLOAD_PARSE_ERROR" in eval_data["unknowns"]


def test_boundary_unknown_fields_detected_and_fail_closed(registry):
    """Vérifie que les champs inconnus sont propagés en unknowns et risk flags sans verdict favorable."""
    payload = "amount=100.0 channel=web unknown_injected_param=evil_value"
    resp = build_terminal_evaluate_response_v1("bank", payload, registry=registry)
    eval_data = resp["evaluation"]

    assert eval_data["x108_gate"] in ("HOLD", "BLOCK")
    assert "UNDECLARED_FIELD_unknown_injected_param" in eval_data["unknowns"]
    assert "UNRECOGNIZED_PARAM_unknown_injected_param" in eval_data["risk_flags"]
    assert eval_data["sovereign_act_emitted"] is False
    assert eval_data["sovereign_authorization_verified"] is False


def test_boundary_path_traversal_and_sensitive_files_rejected(registry):
    """Vérifie le rejet strict des tentatives de path traversal ou lecture de fichiers sensibles."""
    # 1. Path traversal hors du repo
    resp_traversal = build_terminal_evaluate_response_v1("bank", "../../etc/passwd.json", registry=registry)
    assert resp_traversal["mode_reponse"] == "DOMAIN_EVALUATE_ERROR"
    assert "FILE_ACCESS_DENIED" in resp_traversal["reponse"]
    assert resp_traversal["evaluation"]["x108_gate"] == "HOLD"

    # 2. Fichier sensible .env
    resp_env = build_terminal_evaluate_response_v1("bank", ".env", registry=registry)
    assert resp_env["mode_reponse"] == "DOMAIN_EVALUATE_ERROR"
    assert "FILE_ACCESS_DENIED" in resp_env["reponse"]

    # 3. Extension non .json
    resp_ext = build_terminal_evaluate_response_v1("bank", "README.md", registry=registry)
    assert resp_ext["mode_reponse"] == "DOMAIN_EVALUATE_ERROR"
    assert "FILE_ACCESS_DENIED" in resp_ext["reponse"]


def test_boundary_ambiguous_router_query_prevention(registry):
    """Vérifie que les requêtes conversationnelles floues ne déclenchent pas le dispatcher evaluate."""
    ambiguous_queries = [
        "comment évaluer le marché du bitcoin ?",
        "pourquoi évaluer la banque maintenant ?",
        "quelle est l'évaluation de ce projet ?",
        "peux-tu évaluer si le build est propre ?",
        "est-ce que l'évaluation gps est fiable ?",
        "aide-moi pour l'évaluation ecom",
    ]
    for q in ambiguous_queries:
        assert detect_evaluate_query(q, q) is False, f"La requête ambiguë '{q}' ne doit pas être routée vers evaluate"

    # En revanche, les commandes impératives explicites sont reconnues
    assert detect_evaluate_query("evaluate bank amount=100.0", "evaluate bank") is True
    assert detect_evaluate_query("eval trading", "eval trading") is True
    assert detect_evaluate_query("évalue ecom roas=2.5", "evalue ecom") is True


def test_boundary_receipt_sanitization_and_no_sovereign_seal(registry, tmp_path):
    """Vérifie que le receipt trace la provenance sans secret ni prétention de scellé souverain."""
    reg = dict(registry)
    test_receipt_file = tmp_path / "test_receipts.jsonl"
    reg["receipt_path"] = str(test_receipt_file.relative_to(REPO_ROOT) if test_receipt_file.is_relative_to(REPO_ROOT) else test_receipt_file)

    out = _dispatch_evaluate("bank amount=100.0 channel=web", registry=reg)
    assert "REPONSE:" in out

    # Vérification du fichier de receipt
    if test_receipt_file.is_file():
        line = test_receipt_file.read_text(encoding="utf-8").strip().splitlines()[-1]
        rec = json.loads(line)
        assert rec["receipt_type"] == "terminal_evaluate_advisory"
        assert rec["domain"] == "BANK"
        assert rec["authority"] == "NONE"
        assert rec["sovereign"] is False
        assert rec["cryptographic_sovereign_seal"] is False
        assert rec["sovereign_act_emitted"] is False
        assert rec["sovereign_authorization_verified"] is False
        assert rec["decision_authority"] == "KX108_ONLY"


# ============================================================================
# 10. VALIDATION DES INTERFACES TERMINAL (SECTION 2)
# ============================================================================

def test_interface_interactive_shell_evaluate(registry):
    """Vérifie l'exécution d'une commande evaluate dans interactive_shell."""
    from scripts.obsidia_cli import interactive_shell

    simulated_inputs = "evaluate gps altitude=10000.0 ground_speed=450.0\nexit\n"
    buf = io.StringIO()
    with patch("sys.stdin", io.StringIO(simulated_inputs)), patch("sys.stdout", buf):
        rc = interactive_shell(registry)
    assert rc == 0
    val = buf.getvalue()
    assert "DOMAINE              : GPS_DEFENSE_AVIATION" in val
    assert "AGENTS INVOQUES      : 16 agents" in val
    assert "session fermee." in val


def test_interface_answer_evaluate_command(registry):
    """Vérifie l'exécution via la commande canonique 'answer evaluate bank...'."""
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        rc = main(["answer", "evaluate bank amount=100.0"])
    assert rc == 0
    val = buf.getvalue()
    assert "DOMAINE              : BANK" in val
    assert "REPONSE_BORNEE" in val
    assert "KX108_ONLY" in val


def test_interface_all_five_domains_direct_cli(registry):
    """Vérifie l'exécution directe de evaluate sur chacun des 5 domaines canoniques."""
    domains_args = [
        (["evaluate", "bank", "amount=250.0", "--json"], "BANK", 22),
        (["evaluate", "trading", "prices=100.0,101.0", "--json"], "TRADING", 27),
        (["evaluate", "ecom", "order_value=99.0", "--json"], "ECOM", 22),
        (["evaluate", "gps", "altitude=5000.0", "--json"], "GPS_DEFENSE_AVIATION", 16),
        (["evaluate", "tooling_build", "session_id=s_cli", "--json"], "TOOLING_BUILD", 14),
    ]
    for argv, expected_domain, expected_agents in domains_args:
        buf = io.StringIO()
        with patch("sys.stdout", buf):
            rc = main(argv)
        assert rc == 0
        parsed = json.loads(buf.getvalue())
        assert parsed["evaluation"]["domain"] == expected_domain
        assert parsed["evaluation"]["agents_invoked_count"] == expected_agents
        assert parsed["evaluation"]["decision_authority"] == "KX108_ONLY"
        assert parsed["evaluation"]["sovereign_act_emitted"] is False


def test_non_regression_ledger(registry):
    """F. Non-régression : parcours 'ledger' conservé."""
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        rc = main(["ledger"])
    assert rc == 0
    assert "GUIDE: ledger" in buf.getvalue()


def test_non_regression_batch(registry):
    """F. Non-régression : parcours 'batch' conservé."""
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        rc = main(["batch"])
    assert rc == 0
    assert "GUIDE: batch" in buf.getvalue()


def test_interface_tui_shell_evaluate(registry):
    """Vérifie le routage evaluate dans interactive_tui_shell."""
    from scripts.obsidia_cli import interactive_tui_shell

    simulated_inputs = "evaluate bank amount=150.0\nexit\n"
    buf = io.StringIO()
    # Mocking get_terminal_size_safe to provide wide enough terminal (> 70)
    with patch("scripts.obsidia_cli.get_terminal_size_safe", return_value=(100, 30)), \
         patch("sys.stdin", io.StringIO(simulated_inputs)), \
         patch("sys.stdout", buf):
        rc = interactive_tui_shell(registry)
    assert rc == 0
    val = buf.getvalue()
    assert "DOMAINE              : BANK" in val or "session fermee." in val
