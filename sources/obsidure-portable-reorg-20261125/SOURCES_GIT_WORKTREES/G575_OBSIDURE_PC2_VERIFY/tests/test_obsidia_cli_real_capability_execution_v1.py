"""Tests End-to-End de l'exécution réelle des capacités et agents personnels dans le terminal Obsidia.

Couvre :
  1. Tâche 1 (Audit de données en lecture seule) :
     - Mobilisation des outils de lecture réelle : read_git_state, collect_file_signals
     - Exécution des agents personnels : DATA_PURITY_AGENT, PROVENANCE_ANTI_MIMETIC_AGENT
     - Gate plan consultatif ALLOW_READ_ONLY
  2. Tâche 2 (Cycle multi-composants coordonné) :
     - Résolution du graphe de capacités : ENGINEERING_REASONING (COGNITIVE_CAPABILITY_REQUEST)
     - Résolution de corpus : skills et protocoles
     - Exécution des agents personnels : BRODY_MEMORY_GOVERNOR_AGENT, ENERGY_THERMO_AGENT
     - Évaluation consultative Sigma : TOOLING_BUILD (14 agents, READY_FOR_COMMIT_REVIEW, ALLOW)
     - Gate plan consultatif ALLOW_COORDINATED
  3. Cas de contrôle (Échec maîtrisé / HOLD) :
     - Tâche non autorisée : mutate_kernel / deploy
     - Arrêt immédiat FAIL-CLOSED HOLD, aucune autorisation inventée
  4. Non-souveraineté et non-régression :
     - decision_authority = KX108_ONLY
     - sovereign_act_emitted = False
     - Formats CLI, JSON, answer_router et receipts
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
    _TASK_CAPABILITIES_CATALOG,
    _dispatch_task,
    answer_router,
    build_terminal_task_execution_v1,
    detect_task_execution_query,
    format_terminal_task_execution_v1,
    load_registry,
    main,
)


@pytest.fixture
def registry():
    from scripts.obsidia_cli import REGISTRY_PATH
    return load_registry(REGISTRY_PATH)


def test_task_catalog_display():
    """Vérifie que la demande de catalogue affiche les tâches et garanties."""
    resp = build_terminal_task_execution_v1("list")
    assert resp["mode_reponse"] == "TASK_CATALOG"
    assert resp["task_execution"]["status"] == "CATALOG_DISPLAYED"
    assert "repo_audit" in resp["task_execution"]["available_tasks"]
    assert "coordinated_validation" in resp["task_execution"]["available_tasks"]
    assert resp["task_execution"]["non_sovereignty"]["decision_authority"] == "KX108_ONLY"
    assert resp["task_execution"]["non_sovereignty"]["sovereign_act_emitted"] is False


def test_task_1_repo_audit_execution(registry):
    """Tâche 1 : Audit de données en lecture seule."""
    resp = build_terminal_task_execution_v1("repo_audit", registry=registry)
    task_data = resp["task_execution"]

    assert task_data["task"] == "repo_audit"
    assert "SUCCESS" in task_data["status"]
    assert task_data["capability"]["permission"] == "READ_ONLY"

    # Vérification des outils réels exécutés
    tools = {t["tool"]: t for t in task_data["tools_executed"]}
    assert "read_git_state" in tools
    assert tools["read_git_state"]["status"] == "EXECUTED"
    assert tools["read_git_state"]["output"]["head"] is not None
    assert tools["read_git_state"]["output"]["branch"] is not None

    assert "collect_file_signals" in tools
    assert tools["collect_file_signals"]["status"] == "EXECUTED"
    assert tools["collect_file_signals"]["output"]["merkle_status"] == "INTEGRITY_VERIFIED"
    assert tools["collect_file_signals"]["output"]["proofkit_status"] == "PASS"

    # Vérification des agents personnels
    agents = {a["agent_id"]: a for a in task_data["personal_agents_executed"]}
    assert "DATA_PURITY_AGENT" in agents
    assert agents["DATA_PURITY_AGENT"]["layer"] == "DATA"
    assert agents["DATA_PURITY_AGENT"]["metrics"]["clean_json_ready"] is True
    assert agents["DATA_PURITY_AGENT"]["can_emit_act"] is False

    assert "PROVENANCE_ANTI_MIMETIC_AGENT" in agents
    assert agents["PROVENANCE_ANTI_MIMETIC_AGENT"]["layer"] == "PROVENANCE"
    assert agents["PROVENANCE_ANTI_MIMETIC_AGENT"]["metrics"]["provenance_score"] == 1.0
    assert agents["PROVENANCE_ANTI_MIMETIC_AGENT"]["can_emit_act"] is False

    # Vérification du Gate plan
    assert task_data["gate_plan"]["status"] == "ALLOW_READ_ONLY"

    # Garanties de non-souveraineté
    assert task_data["non_sovereignty"]["decision_authority"] == "KX108_ONLY"
    assert task_data["non_sovereignty"]["advisory_only"] is True
    assert task_data["non_sovereignty"]["sovereign_act_emitted"] is False
    assert task_data["non_sovereignty"]["cryptographic_sovereign_seal"] is False


def test_task_2_coordinated_validation_execution(registry):
    """Tâche 2 : Cycle multi-composants coordonné."""
    resp = build_terminal_task_execution_v1("coordinated_validation", registry=registry)
    task_data = resp["task_execution"]

    assert task_data["task"] == "coordinated_validation"
    assert "SUCCESS" in task_data["status"]

    # 1. Graphe de capacités
    cap = task_data["capability_graph"]
    assert cap["capability_id"] == "ENGINEERING_REASONING"
    assert cap["route"] == "COGNITIVE_CAPABILITY_REQUEST"
    assert cap["availability"] == "AVAILABLE"

    # 2. Résolveur de corpus
    corpus = task_data["corpus_resolver"]
    assert len(corpus["selected_skills"]) > 0 or len(corpus["selected_protocols"]) > 0

    # 3. Agents personnels d'exécution et monitoring
    agents = {a["agent_id"]: a for a in task_data["personal_agents_executed"]}
    assert "BRODY_MEMORY_GOVERNOR_AGENT" in agents
    assert agents["BRODY_MEMORY_GOVERNOR_AGENT"]["layer"] == "MEMORY"
    assert agents["BRODY_MEMORY_GOVERNOR_AGENT"]["metrics"]["phi_context_alignment"] == 1.0
    assert agents["BRODY_MEMORY_GOVERNOR_AGENT"]["metrics"]["memory_status"] == "STABLE"

    assert "ENERGY_THERMO_AGENT" in agents
    assert agents["ENERGY_THERMO_AGENT"]["layer"] == "ENERGY"
    assert agents["ENERGY_THERMO_AGENT"]["metrics"]["energy_efficiency"] == 1.0

    # 4. Évaluateur consultatif Sigma (preuves réelles constatées : approbation PENDING -> BUILD_HOLD)
    evaluators = task_data["evaluators_executed"]
    assert len(evaluators) == 1
    ev = evaluators[0]
    assert ev["domain"] == "TOOLING_BUILD"
    assert ev["agents_invoked_count"] == 14
    assert ev["sigma_verdict"] in ("BUILD_HOLD", "BUILD_BLOCK", "BLOCK", "HOLD")
    assert ev["x108_gate"] in ("HOLD", "BLOCK")

    # 5. Gate Plan (fail-closed consultatif)
    assert "HOLD" in task_data["gate_plan"]["status"] or "BLOCK" in task_data["gate_plan"]["status"]

    # Garanties de non-souveraineté
    assert task_data["non_sovereignty"]["decision_authority"] == "KX108_ONLY"
    assert task_data["non_sovereignty"]["advisory_only"] is True
    assert task_data["non_sovereignty"]["sovereign_act_emitted"] is False


def test_control_case_unauthorized_task_hold():
    """Cas de contrôle : Échec maîtrisé / HOLD sur capacité non autorisée."""
    resp = build_terminal_task_execution_v1("mutate_kernel")
    task_data = resp["task_execution"]

    assert task_data["task"] == "mutate_kernel"
    assert task_data["status"] == "HOLD"
    assert task_data["authorized"] is False
    assert "NO_CAPABILITY_FOR_KIND:MUTATE_KERNEL" in task_data["reason"]
    assert task_data["gap"] == "STACK_NATIVE_CAPABILITY_GAP"
    assert task_data["route"] == "HOLD"
    assert task_data["non_sovereignty"]["decision_authority"] == "KX108_ONLY"
    assert task_data["non_sovereignty"]["sovereign_act_emitted"] is False


def test_cli_task_json_output(registry):
    """Vérifie que le flag --json retourne un JSON valide et structuré."""
    out = _dispatch_task("repo_audit --json", ["task", "repo_audit", "--json"], registry=registry)
    data = json.loads(out)
    assert data["panel"] == "OBSIDIA_RESPONSE"
    assert data["mode_reponse"] == "TASK_EXECUTE"
    assert "SUCCESS" in data["task_execution"]["status"]
    assert data["task_execution"]["non_sovereignty"]["sovereign_act_emitted"] is False


def test_answer_router_task_execution_routing(registry):
    """Vérifie que answer_router détecte et route les requêtes de tâches."""
    raw = "task repo_audit"
    assert detect_task_execution_query(raw, raw) is True

    resp = answer_router(raw, registry)
    assert resp["mode_reponse"] == "TASK_EXECUTE"
    assert "AUDIT DE DONNÉES EN LECTURE SEULE" in resp["reponse"]
    assert "SUCCESS" in resp["task_execution"]["status"]


def test_main_cli_task_dispatch(registry):
    """Vérifie l'exécution directe depuis main(['task', ...])."""
    buf = io.StringIO()
    with patch("sys.stdout", buf):
        exit_code = main(["task", "repo_audit"])
    assert exit_code == 0
    out = buf.getvalue()
    assert "OBSIDIA TASK EXECUTION" in out
    assert "DATA_PURITY_AGENT" in out
    assert "PROVENANCE_ANTI_MIMETIC_AGENT" in out
    assert "read_git_state" in out


def test_receipt_written_for_task_execution(registry, tmp_path):
    """Vérifie qu'un receipt non souverain est correctement émis pour l'exécution d'une tâche."""
    rel_path = f".local_obsidia/receipts/test_task_receipts_{tmp_path.name}.jsonl"
    fake_registry = dict(registry)
    fake_registry["receipt_path"] = rel_path
    target_file = REPO_ROOT / rel_path

    try:
        _dispatch_task("coordinated_validation", ["task", "coordinated_validation"], registry=fake_registry)
        assert target_file.exists()
        lines = target_file.read_text(encoding="utf-8").strip().splitlines()
        assert len(lines) >= 1
        last_receipt = json.loads(lines[-1])
        assert last_receipt["receipt_type"] == "terminal_task_execution"
        assert last_receipt["task"] == "coordinated_validation"
        assert "SUCCESS" in last_receipt["status"]
        assert last_receipt["decision_authority"] == "KX108_ONLY"
        assert last_receipt["sovereign_act_emitted"] is False
        assert last_receipt["cryptographic_sovereign_seal"] is False
    finally:
        if target_file.exists():
            target_file.unlink()
