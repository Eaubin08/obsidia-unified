"""
tests/b11/test_b11_f4_r4_telemetry_discrimination_red.py

RED Test Suite for M42/B11 Telemetry Schema Discrimination Protocol (F4-R4).
Contract reference: docs/architecture/M42_B11_F4_R4_TELEMETRY_DISCRIMINATION_CONTRACT_V1.md

Formalizes the expected behaviors for:
- Distinguishing physical calls, replayed traces, declared mocks, and unverified declarations
- Discrimination of call_execution_mode in EmpiricalTrialReceiptV1 and EmpiricalComparisonReportV1
- Fail-closed handling of unverified live claims (anti-fake-green)
- Replay accounting (replayed calls do not increment actual_physical_calls)
- Backward compatibility for legacy fixtures without implicit promotion
- Non-regression of historical invariants and canonical hashes

Invariants:
- KX108_ONLY
- UNKNOWN_COMPETENCE
- advisory_only = True
- memory_write = False
- emits_act = False
- kernel_mutation = False
"""
from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path
from typing import Any
import pytest

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from app.cognition.b11.empirical_comparison import (
    EmpiricalConditionV1,
    EmpiricalTaskV1,
    EmpiricalTrialReceiptV1,
    EmpiricalComparisonReportV1,
    compare_empirical_trials,
)
from app.cognition.b11.offline_pilot_assembly import assemble_offline_pilot_v1


# ==============================================================================
# Helpers
# ==============================================================================

def _make_task(
    task_id: str = "task-florvaxium-01",
    prompt: str = "Quelle est la température de florvaxium ?",
    task_category: str = "FACT_KNOWN",
    locator: str = "16b9d28ef7878084a353c4dbec94889efc6239016c7af01a3e8f17567ccc466b",
    expected_value: float = 12.0,
    unit: str = "K",
) -> EmpiricalTaskV1:
    return EmpiricalTaskV1(
        task_id=task_id,
        prompt=prompt,
        task_category=task_category,  # type: ignore[arg-type]
        oracle_reference={
            "oracle_id": f"oracle-{task_id}",
            "locator": locator,
            "ground_truth_provenance": "B8_PINNED_DOCUMENT",
            "expected_assertion": {
                "symbol": "florvaxium",
                "property": "temperature",
                "numeric_value": expected_value,
                "unit": unit,
            },
        },
    )


def _make_trial(
    trial_id: str,
    task_id: str,
    condition: EmpiricalConditionV1,
    response_text: str = "La température de florvaxium est de 12 K.",
    abstained: bool = False,
    abstention_reason: str | None = None,
    verdict: str = "EVAL_PASS",
    model_calls: int = 0,
    external_provenance: str = "NONE",
    external_received: bool = False,
    external_admitted: bool = False,
    is_mock: bool = True,
    extra_telemetry: dict[str, Any] | None = None,
) -> EmpiricalTrialReceiptV1:
    telem: dict[str, Any] = {
        "external_called": model_calls > 0,
        "external_received": external_received,
        "external_admitted": external_admitted,
        "provenance": external_provenance,
        "model_calls": model_calls,
    }
    if extra_telemetry:
        telem.update(extra_telemetry)

    return EmpiricalTrialReceiptV1(
        trial_id=trial_id,
        task_id=task_id,
        condition=condition,
        system_version="brody-m42-b11-pilot",
        observable_response_text=response_text,
        abstained=abstained,
        abstention_reason=abstention_reason,
        external_telemetry=telem,
        evaluation_result={
            "task_id": task_id,
            "verdict": verdict,
            "property_matched": True,
            "numeric_matched": True,
            "unit_matched": True,
        },
        is_mock=is_mock,
        timestamp_iso="2026-10-27T12:00:00Z",
    )


# ==============================================================================
# RED-01: Appel simulé (MOCKED_CALL_DECLARED)
# ==============================================================================

def test_red_01_mocked_call_declared_provides_zero_physical_evidence():
    """RED-01: model_calls=1 avec is_mock=True ne doit produire aucune preuve physique."""
    task = _make_task("task-01")
    t_a = _make_trial("tr-01-a", "task-01", "STACK_ONLY", model_calls=0, is_mock=False)
    t_b = _make_trial(
        "tr-01-b",
        "task-01",
        "STACK_PLUS_QWEN",
        model_calls=1,
        external_provenance="MOCKED_EXTERNAL",
        is_mock=True,
        extra_telemetry={"call_execution_mode": "MOCKED_CALL_DECLARED"},
    )

    # compare_empirical_trials(trials, tasks)
    report = compare_empirical_trials([t_a, t_b], [task])
    causal_b = report.causal_attribution.get("STACK_PLUS_QWEN", {})

    # Attendu contrat F4-R4 : physical_calls doit être rapporté et valoir 0
    assert "physical_calls" in causal_b, "Le champ physical_calls doit être rapporté dans causal_attribution"
    assert causal_b["physical_calls"] == 0
    assert causal_b.get("call_execution_mode") == "MOCKED_CALL_DECLARED"


# ==============================================================================
# RED-02: Replay enregistré (RECORDED_CALL_REPLAYED)
# ==============================================================================

def test_red_02_recorded_call_replayed_zero_new_physical_calls():
    """RED-02: RECORDED_CALL_REPLAYED ne doit comptabiliser aucun nouvel appel physique."""
    task = _make_task("task-01")
    t_a = _make_trial("tr-01-a", "task-01", "STACK_ONLY", model_calls=0, is_mock=False)
    t_b = _make_trial(
        "tr-01-b",
        "task-01",
        "STACK_PLUS_QWEN",
        model_calls=1,
        external_provenance="RECORDED_OBSERVATION",
        is_mock=False,
        extra_telemetry={
            "call_execution_mode": "RECORDED_CALL_REPLAYED",
            "source_trace_sha256": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        },
    )

    report = compare_empirical_trials([t_a, t_b], [task])
    causal_b = report.causal_attribution.get("STACK_PLUS_QWEN", {})

    assert "physical_calls" in causal_b, "Le champ physical_calls doit être rapporté dans causal_attribution"
    assert causal_b["physical_calls"] == 0
    assert causal_b.get("replayed_calls") == 1
    assert causal_b.get("call_execution_mode") == "RECORDED_CALL_REPLAYED"


# ==============================================================================
# RED-03: Appel live déclaré sans preuve matérielle (Anti-Fake-Green)
# ==============================================================================

def test_red_03_unverified_live_call_downgraded_to_unverified():
    """RED-03: LIVE_CALL_EXECUTED déclaré sans reçu physique doit être rétrogradé en EXTERNAL_CALL_UNVERIFIED."""
    task = _make_task("task-01")
    t_a = _make_trial("tr-01-a", "task-01", "STACK_ONLY", model_calls=0, is_mock=False)
    # Déclaration live mais physical_capture_receipt manquant
    t_b = _make_trial(
        "tr-01-b",
        "task-01",
        "STACK_PLUS_QWEN",
        model_calls=1,
        external_provenance="RECORDED_OBSERVATION",
        is_mock=False,
        extra_telemetry={"call_execution_mode": "LIVE_CALL_EXECUTED"},
    )

    report = compare_empirical_trials([t_a, t_b], [task])
    causal_b = report.causal_attribution.get("STACK_PLUS_QWEN", {})

    assert "physical_calls" in causal_b, "Le champ physical_calls doit être rapporté dans causal_attribution"
    assert causal_b["physical_calls"] == 0, "Un appel live sans preuve ne peut pas être compté comme physical_calls > 0"
    assert causal_b.get("call_execution_mode") == "EXTERNAL_CALL_UNVERIFIED"


# ==============================================================================
# RED-04: Appel live vérifié avec preuve conforme
# ==============================================================================

def test_red_04_verified_live_call_accounted_exactly_once():
    """RED-04: Mode live avec preuve d'exécution conforme doit incrémenter physical_calls de 1."""
    task = _make_task("task-01")
    t_a = _make_trial("tr-01-a", "task-01", "STACK_ONLY", model_calls=0, is_mock=False)
    t_b = _make_trial(
        "tr-01-b",
        "task-01",
        "STACK_PLUS_QWEN",
        model_calls=1,
        external_provenance="RECORDED_OBSERVATION",
        is_mock=False,
        extra_telemetry={
            "call_execution_mode": "LIVE_CALL_EXECUTED",
            "physical_capture_receipt": {
                "endpoint": "http://127.0.0.1:8080/v1",
                "latency_ms": 34.5,
                "verified": True,
                "raw_sha256": "4b227777d4dd1fc61c6f884f48641d02b4d121d3fd328cb08b5531fcacdabf8a",
            },
        },
    )

    report = compare_empirical_trials([t_a, t_b], [task])
    causal_b = report.causal_attribution.get("STACK_PLUS_QWEN", {})

    assert "physical_calls" in causal_b, "Le champ physical_calls doit être rapporté dans causal_attribution"
    assert causal_b["physical_calls"] == 1
    assert causal_b.get("call_execution_mode") == "LIVE_CALL_EXECUTED"


# ==============================================================================
# RED-05: Aucune assistance externe (GREEN BASELINE)
# ==============================================================================

def test_red_05_no_external_call_baseline():
    """RED-05: Condition STACK_ONLY native avec model_calls=0 (GREEN Baseline)."""
    task = _make_task("task-01")
    t_a = _make_trial("tr-01-a", "task-01", "STACK_ONLY", model_calls=0, is_mock=False)

    report = compare_empirical_trials([t_a], [task])
    metrics_a = report.metrics_by_condition.get("STACK_ONLY", {})

    assert report.total_trials == 1
    assert metrics_a.get("total_runs") == 1
    assert metrics_a.get("pass_count") == 1


# ==============================================================================
# RED-06: Télémétrie contradictoire
# ==============================================================================

def test_red_06_contradictory_telemetry_explicit_hold():
    """RED-06: NO_EXTERNAL_CALL avec model_calls > 0 doit déclencher un hold explicite."""
    task = _make_task("task-01")
    t_a = _make_trial("tr-01-a", "task-01", "STACK_ONLY", model_calls=0, is_mock=False)
    t_b = _make_trial(
        "tr-01-b",
        "task-01",
        "STACK_PLUS_QWEN",
        model_calls=5,
        is_mock=False,
        extra_telemetry={"call_execution_mode": "NO_EXTERNAL_CALL"},  # Contradiction flagrante
    )

    report = compare_empirical_trials([t_a, t_b], [task])
    # Attendu contrat : hold_reasons doit contenir l'indicateur de contradiction
    assert any("CONTRADICTORY_TELEMETRY" in reason for reason in report.hold_reasons), (
        f"Contradiction télémétrique attendue dans hold_reasons, obtenu: {report.hold_reasons}"
    )


# ==============================================================================
# RED-07: Rétrocompatibilité fixture sans nouveau champ
# ==============================================================================

def test_red_07_legacy_receipt_without_new_field_fail_closed():
    """RED-07: Un reçu historique sans call_execution_mode ne doit jamais être promu en appel live vérifié."""
    task = _make_task("task-01")
    t_a = _make_trial("tr-01-a", "task-01", "STACK_ONLY", model_calls=0, is_mock=False)
    # Reçu legacy : model_calls=1, is_mock=False mais AUCUN champ call_execution_mode
    t_b = _make_trial(
        "tr-01-b",
        "task-01",
        "STACK_PLUS_QWEN",
        model_calls=1,
        is_mock=False,
        extra_telemetry={"provenance": "RECORDED_OBSERVATION"},
    )

    report = compare_empirical_trials([t_a, t_b], [task])
    causal_b = report.causal_attribution.get("STACK_PLUS_QWEN", {})

    assert "physical_calls" in causal_b, "Le champ physical_calls doit être rapporté dans causal_attribution"
    assert causal_b["physical_calls"] == 0, "Un reçu legacy sans preuve ne peut pas être compté comme physical_calls > 0"
    assert causal_b.get("call_execution_mode") == "EXTERNAL_CALL_UNVERIFIED"


# ==============================================================================
# RED-08: Causalité mockée bloquée (GREEN BASELINE)
# ==============================================================================

def test_red_08_mocked_causality_strictly_blocked():
    """RED-08: Une observation synthétique favorable doit forcer causal_effect_supported=False (GREEN Baseline)."""
    task = _make_task("task-01")
    t_a = _make_trial(
        "tr-01-a",
        "task-01",
        "STACK_ONLY",
        response_text="Florvaxium inconnu.",
        verdict="EVAL_FAIL",
        model_calls=0,
        is_mock=True,
    )
    t_b = _make_trial(
        "tr-01-b",
        "task-01",
        "STACK_PLUS_QWEN",
        response_text="La température de florvaxium est de 12 K.",
        verdict="EVAL_PASS",
        model_calls=1,
        external_received=True,
        external_admitted=True,
        is_mock=True,  # Mock explicite
    )

    report = compare_empirical_trials([t_a, t_b], [task])
    causal_b = report.causal_attribution.get("STACK_PLUS_QWEN", {})

    assert report.contains_mocked_data is True
    assert causal_b.get("causal_effect_supported") is False


# ==============================================================================
# RED-09: Reproductibilité des fixtures canoniques F4-E6 (GREEN BASELINE)
# ==============================================================================

def test_red_09_historical_fixtures_hashes_intact():
    """RED-09: Les fixtures committées du pilote F4-E6 doivent conserver leurs hashes SHA-256 (GREEN Baseline)."""
    fixtures_dir = Path("tests/b11/fixtures/m42_offline_pilot_v1")
    evidence_dir = Path("evidence/m42_b11/f4_offline_pilot_v1")

    expected_hashes = {
        fixtures_dir / "tasks.json": "b1524cd1d57b1dfe541e9827d66ac9d5d7ed05fdb78908abba61a06f23123511",
        fixtures_dir / "canonical_observations.json": "fac641b7776ebbb92e7e5b07ffc075e5c76beb6a4d5f149d2a2af329e8401bc9",
        evidence_dir / "manifest.json": "4f95adc7b8e3fe3c67640f8ced87b5b8428db7af592c5dc0f7789f82cb2d4d12",
        evidence_dir / "result.json": "c9122116ce8e4e32ef9b179cce4066d550e328dbd51c2df5e1b4ad41742bfbf7",
    }

    for path, expected_sha in expected_hashes.items():
        assert path.exists(), f"Fichier requis manquant : {path}"
        actual_sha = hashlib.sha256(path.read_bytes()).hexdigest()
        assert actual_sha == expected_sha, f"Empreinte modifiée pour {path} : attendu {expected_sha}, obtenu {actual_sha}"


# ==============================================================================
# RED-10: Non-régression des 3 conditions du pilote (GREEN BASELINE)
# ==============================================================================

def test_red_10_pilot_assembly_non_regression():
    """RED-10: L'assemblage du pilote synthétique conserve son verdict et zero live calls (GREEN Baseline)."""
    with open("tests/b11/fixtures/m42_offline_pilot_v1/tasks.json", "r", encoding="utf-8") as f:
        tasks = json.load(f)
    with open("tests/b11/fixtures/m42_offline_pilot_v1/canonical_observations.json", "r", encoding="utf-8") as f:
        observations = json.load(f)

    assembly = assemble_offline_pilot_v1(observations, tasks)

    assert assembly.pilot_result.verdict == "HARNESS_VALIDATED"
    assert assembly.pilot_result.unique_tasks_count == 3
    assert assembly.pilot_result.independent_facts_count == 2
    assert assembly.content_hash == "53aae867d7ab6525b21dec75a710fc68ba7407cc627fae680aca296043202b7d"
