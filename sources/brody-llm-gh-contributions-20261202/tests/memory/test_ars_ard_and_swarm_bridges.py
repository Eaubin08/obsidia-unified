"""tests/memory/test_ars_ard_and_swarm_bridges.py — Tests des ponts ARS/ARD, Swarm, SRL et Fractal."""
from __future__ import annotations

import hashlib
import pytest

from brody.memory.ars_ard import (
    validate_and_project_ars_ard,
    build_candidate_ars_ard_snapshot,
    ARS_ARD_SCHEMA_VERSION,
)
from brody.memory.swarm import (
    validate_and_project_swarm,
    build_candidate_swarm_snapshot,
    SWARM_GRAPH_SCHEMA,
    SWARM_MEMORY_SCHEMA,
)
from brody.memory.srl import (
    canonical_zone,
    is_active_session_candidate,
    is_alert_zone,
    validate_srl_boundary,
    SRL_ZONES,
    SRL_BOUNDARY,
)
from brody.memory.fractal import (
    StructuredFractalLink,
    validate_and_filter_fractal_links,
)


def _valid_hash(name: str) -> str:
    return hashlib.sha256(name.encode("utf-8")).hexdigest()


# ── Tests ARS / ARD ──────────────────────────────────────────────────────────

def test_ars_ard_valid_projection():
    r1 = _valid_hash("relation_1")
    r2 = _valid_hash("relation_2")

    temporal = [
        {"relation_id": r1, "kind": "PRECEDES", "source_id": "step_1", "target_id": "step_2"}
    ]
    symbolic = [
        {"relation_id": r2, "kind": "SYMBOLIZES", "fidelity_status": "UNVERIFIED"}
    ]

    snapshot = build_candidate_ars_ard_snapshot(temporal, symbolic)
    items, refs = validate_and_project_ars_ard(snapshot)

    assert len(items) == 2
    assert f"ARD_TEMPORAL:PRECEDES:{r1}" in items
    assert f"ARS_SYMBOLIC:SYMBOLIZES:{r2}" in items
    assert f"obsidia:ard_temporal:{r1}" in refs
    assert f"obsidia:ars_symbolic:{r2}" in refs


def test_ars_ard_inconsistent_fails_closed():
    r1 = _valid_hash("relation_1")
    snapshot = build_candidate_ars_ard_snapshot([], [])
    # Injection d'une incohérence entre dynamic et temporal
    snapshot["ard_dynamic_path_candidates"] = [{"relation_id": r1, "kind": "PRECEDES"}]

    with pytest.raises(ValueError, match="P2P_ARD_TEMPORAL_INCONSISTENT"):
        validate_and_project_ars_ard(snapshot)


def test_ars_ard_authority_tamper_fails_closed():
    snapshot = build_candidate_ars_ard_snapshot([], [])
    snapshot["decision_authority"] = "TAMPERED_AUTHORITY"

    with pytest.raises(ValueError, match="P2P_AUTHORITY_CONTRACT_INVALID"):
        validate_and_project_ars_ard(snapshot)


# ── Tests Swarm / Stigmergie ─────────────────────────────────────────────────

def test_swarm_valid_projection():
    r1 = _valid_hash("swarm_edge_1")
    candidate = {
        "relation_id": r1,
        "candidate_status": "OBSERVED_NOT_PROMOTED",
        "ant_distinct_explorers": 3,
        "bee_distinct_foragers": 2,
        "bee_distinct_observers_not_confirmed": 0,
    }

    snapshot = build_candidate_swarm_snapshot([candidate], evidence_events=5)
    items, refs = validate_and_project_swarm(snapshot)

    assert len(items) == 1
    assert items[0] == f"SWARM_LOCAL_OBSERVATION:{r1}:3:2:0"
    assert refs[0] == f"obsidia:swarm_observation:{r1}"


def test_swarm_averaging_algorithm_rejected():
    r1 = _valid_hash("swarm_edge_1")
    candidate = {
        "relation_id": r1,
        "candidate_status": "OBSERVED_NOT_PROMOTED",
        "ant_distinct_explorers": 3,
        "bee_distinct_foragers": 2,
        "bee_distinct_observers_not_confirmed": 0,
    }
    snapshot = build_candidate_swarm_snapshot([candidate], evidence_events=5)
    # Remplacement frauduleux par un algorithme d'approximation probabiliste
    snapshot["swarm_signal_snapshot"]["algorithm"] = "PROBABILISTIC_AVERAGING"

    with pytest.raises(ValueError, match="P2P_SWARM_CONTRACT_INVALID|P2S_SWARM_CONTRACT_INVALID"):
        validate_and_project_swarm(snapshot)


# ── Tests SRL (Session Registry Layer) ───────────────────────────────────────

def test_srl_taxonomy_and_mapping():
    assert canonical_zone("ACTIVE") == "ACTIVE"
    assert canonical_zone("CRISTAL") == "ACTIVE"
    assert canonical_zone("NEANT") == "GHOST"
    assert canonical_zone("MANDATORY_HOLD") == "BOUNDARY_ALERT"
    assert is_active_session_candidate("CRISTAL") is True
    assert is_active_session_candidate("GHOST") is False
    assert is_alert_zone("BOUNDARY_ALERT") is True


def test_srl_boundary_validation():
    clean_boundary = dict(SRL_BOUNDARY)
    val = validate_srl_boundary(clean_boundary)
    assert val["ok"] is True

    tampered_boundary = dict(SRL_BOUNDARY, memory_write=True)
    val_tamper = validate_srl_boundary(tampered_boundary)
    assert val_tamper["ok"] is False
    assert any("memory_write=True" in v for v in val_tamper["violations"])


# ── Tests Mémoire Fractale ───────────────────────────────────────────────────

def test_fractal_link_validation_and_rejection():
    valid_raw = {
        "source": "brody/memory/fractal.py",
        "target": "brody/context/context_assembly.py",
        "type": "DIRECT",
        "strength": "STRONG",
        "direction": "->",
        "evidence": "file:line:42",
        "governance": "KX108_ONLY",
    }
    invalid_no_evidence = {
        "source": "concept_A",
        "target": "concept_B",
        "type": "ANALOGICAL",
        "strength": "WEAK",
        "direction": "->",
        "evidence": "none",
    }

    valid_links, pruned = validate_and_filter_fractal_links([valid_raw, invalid_no_evidence])
    assert len(valid_links) == 1
    assert valid_links[0].source == "brody/memory/fractal.py"
    assert len(pruned) == 1
    assert "FRACTAL_LINK_REJECTED_NO_EVIDENCE" in pruned[0]["reason"]
