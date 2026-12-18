"""Tests RED / GREEN pour la fermeture des écarts de preuve de l'exécution réelle.

Vérifie :
  1. Fraîcheur des preuves :
     - Propagation explicite des statuts de fraîcheur (STALE, age_days)
     - Séparation stricte : validité historique, fraîcheur, intégrité recontrôlée, état non vérifiable
     - Aucune attestation de validité actuelle sur preuve STALE
  2. Provenance des scores :
     - Les scores contractuels par défaut non calculés depuis les preuves disques sont marqués UNQUALIFIED_FOR_THIS_EVIDENCE
     - Préservation des contrats d'agents sur données altérées / périmées
  3. Suppression des preuves favorables artificielles :
     - human_approval_status != GRANTED (doit être PENDING)
     - tests_results != PASS (doit être UNKNOWN)
     - manifest_hash et diff_hash non inventés
     - Statut Sigma = BUILD_BLOCK / gate = BLOCK (fail-closed honnête)
  4. Compatibilité du terminal :
     - task repo_audit et task coordinated_validation conservées
     - task <texte opérateur> et task-card / operator routés vers format_obsidure_operator_task_card_v1
     - Non-régression sur answer, evaluate, batch, ledger, build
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
scripts_dir = str(REPO_ROOT / "scripts")
if scripts_dir not in sys.path:
    sys.path.insert(0, scripts_dir)

from scripts.obsidia_cli import (
    build_terminal_task_execution_v1,
    format_terminal_task_execution_v1,
    load_registry,
    main,
    _dispatch_task,
)


@pytest.fixture
def registry():
    from scripts.obsidia_cli import REGISTRY_PATH
    return load_registry(REGISTRY_PATH)


# --- 1. FRAÎCHEUR DES PREUVES ---

def test_repo_audit_freshness_separation(registry):
    """Vérifie la séparation stricte : validité historique, fraîcheur, intégrité recontrôlée, état non vérifiable."""
    resp = build_terminal_task_execution_v1("repo_audit", registry=registry)
    task_data = resp["task_execution"]

    # Doit contenir les 4 catégories distinctes
    evidence = task_data.get("evidence_qualification", {})
    assert "historical_validity" in evidence
    assert "freshness" in evidence
    assert "live_rechecked_integrity" in evidence
    assert "unverifiable_state" in evidence

    # Validité historique
    assert evidence["historical_validity"]["merkle_seal"] == "INTEGRITY_VERIFIED"
    assert evidence["historical_validity"]["proofkit_status"] == "PASS"

    # Fraîcheur : STALE
    assert evidence["freshness"]["merkle_age_status"] == "STALE"
    assert evidence["freshness"]["proofkit_age_status"] == "STALE"
    assert evidence["freshness"]["merkle_age_days"] >= 120
    assert evidence["freshness"]["current_validity_certified"] is False

    # Intégrité recontrôlée
    assert evidence["live_rechecked_integrity"]["git_head"] is not None
    assert evidence["live_rechecked_integrity"]["rechecked_live_in_session"] is True

    # État non vérifiable
    assert evidence["unverifiable_state"]["obsidure_readable"] is False


# --- 2. PROVENANCE DES SCORES ---

def test_agents_score_provenance_unqualified_marking(registry):
    """Vérifie que les scores génériques contractuels par défaut sont marqués UNQUALIFIED_FOR_THIS_EVIDENCE."""
    resp = build_terminal_task_execution_v1("repo_audit", registry=registry)
    task_data = resp["task_execution"]

    for ag in task_data["personal_agents_executed"]:
        assert ag.get("evidence_binding") == "UNQUALIFIED_FOR_THIS_EVIDENCE"
        assert "qualification_note" in ag


def test_agent_contracts_preserved_on_altered_data():
    """Vérifie que les contrats d'agents continuent de bloquer les anomalies réelles."""
    from periphery.common import ActionCandidate
    from periphery.agent_registry import run_registered_agent

    # Donnée périmée
    cand_stale = ActionCandidate(
        action_id="test_stale",
        domain="SYSTEM",
        actor_id="test",
        intent="TEST",
        action_type="INSPECT",
        irreversible=False,
        timestamp_plan="2026-11-11T00:00:00Z",
        payload={"freshness_score": 0.2}
    )
    res_data = run_registered_agent("DATA_PURITY_AGENT", cand_stale)
    assert res_data.packet.recommended_gate == "HOLD"
    assert "STALE_DATA" in res_data.packet.unknowns

    # Provenance falsifiée
    cand_fake = ActionCandidate(
        action_id="test_fake",
        domain="SYSTEM",
        actor_id="test",
        intent="TEST",
        action_type="INSPECT",
        irreversible=False,
        timestamp_plan="2026-11-11T00:00:00Z",
        payload={"fake_provenance_detected": True}
    )
    res_prov = run_registered_agent("PROVENANCE_ANTI_MIMETIC_AGENT", cand_fake)
    assert res_prov.packet.recommended_gate == "BLOCK_CANDIDATE"
    assert "FAKE_PROVENANCE" in res_prov.packet.contradictions


# --- 3. SUPPRESSION DES PREUVES FAVORABLES ARTIFICIELLES ---

def test_coordinated_validation_no_artificial_evidence(registry):
    """Vérifie qu'aucune valeur favorable artificielle n'est injectée dans ToolingBuildState."""
    resp = build_terminal_task_execution_v1("coordinated_validation", registry=registry)
    task_data = resp["task_execution"]

    evaluators = task_data["evaluators_executed"]
    assert len(evaluators) == 1
    ev = evaluators[0]

    # Preuves honnêtes constatées
    evidence_inputs = ev.get("evidence_inputs", {})
    assert evidence_inputs.get("human_approval_status") == "PENDING"
    assert evidence_inputs.get("tests_results") == "UNKNOWN"
    assert evidence_inputs.get("manifest_hash") in ("", "UNVERIFIED")
    assert evidence_inputs.get("diff_hash") in ("", "UNVERIFIED")

    # La porte doit être HOLD / BLOCK (fail-closed) car approbation humaine PENDING
    assert ev["sigma_verdict"] in ("BUILD_HOLD", "BUILD_BLOCK", "BLOCK", "HOLD")
    assert ev["x108_gate"] in ("HOLD", "BLOCK")
    assert task_data["non_sovereignty"]["decision_authority"] == "KX108_ONLY"
    assert task_data["non_sovereignty"]["sovereign_act_emitted"] is False


# --- 4. COMPATIBILITÉ DU TERMINAL ---

def test_legacy_task_command_operator_routing():
    """Vérifie que 'task <texte opérateur>' route vers la carte opérateur Obsidure."""
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        exit_code = main(["task", "préparer une task card pour corriger le bug"])
    assert exit_code == 0
    out = buf.getvalue()
    assert "OBSIDIA OPERATOR TASK CARD" in out
    assert "corriger le bug" in out


def test_command_compatibility_all_entrypoints(registry):
    """Vérifie la non-régression sur task-card, operator, answer, evaluate, batch, ledger, build."""
    # task-card
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        assert main(["task-card", "patching core"]) == 0
    assert "OBSIDIA OPERATOR TASK CARD" in buf.getvalue()

    # operator
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        assert main(["operator", "operator goal"]) == 0
    assert "OBSIDIA OPERATOR TASK CARD" in buf.getvalue()

    # task repo_audit
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        assert main(["task", "repo_audit"]) == 0
    assert "OBSIDIA TASK EXECUTION" in buf.getvalue()

    # task coordinated_validation
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        assert main(["task", "coordinated_validation"]) == 0
    assert "OBSIDIA TASK EXECUTION" in buf.getvalue()

    # answer
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        assert main(["answer", "statut du kernel"]) == 0
    assert "REPONSE:" in buf.getvalue()

    # evaluate
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        assert main(["evaluate", "bank"]) == 0
    assert "EVALUATION DU DOMAINE BANK" in buf.getvalue() or "BANK" in buf.getvalue()

    # batch list
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        assert main(["batch", "list"]) == 0
    assert "BATCH" in buf.getvalue() or "aucun lot" in buf.getvalue().lower() or "GUIDE" in buf.getvalue()

    # ledger list
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        assert main(["ledger", "list"]) == 0
    assert "LEDGER" in buf.getvalue() or "branches" in buf.getvalue().lower() or "GUIDE" in buf.getvalue()

    # build status
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        assert main(["build", "status"]) == 0
    assert "GUIDE" in buf.getvalue() or "BUILD" in buf.getvalue()
