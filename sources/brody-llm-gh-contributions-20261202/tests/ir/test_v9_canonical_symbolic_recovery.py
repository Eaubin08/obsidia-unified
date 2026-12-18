"""V9 canonical symbolic recovery tests: 50 Hanzi, obsidia_os0 AST, canonical LTCU+, HexaFlux."""
from __future__ import annotations

from brody.cognition.hexaflux_transitions import map_hexaflux_transition
from brody.cognition.ltcu_plus import build_ltcu_plus_signal, compute_ltcu_plus
from brody.ir.hanzi_canon import get_hanzi_canon_summary, lookup_hanzi_concepts
from brody.ir.obsidia_os0_ir import (
    EVENT,
    FLOW,
    RETURN,
    extract_os0_primitive_names,
    serialize_os0_node,
    text_to_event,
    utterance_to_os0_flow,
)
from brody.ir.os_trad_ir import compile_os_trad_ir


def test_50_hanzi_canon_and_non_truth_boundary():
    summary = get_hanzi_canon_summary()
    assert summary["concepts_count"] == 50
    assert summary["hanzi_is_source_of_truth"] is False
    assert summary["decision_authority"] == "KX108_ONLY"
    assert len(summary["ir_alphabet"]) == 12

    matches = lookup_hanzi_concepts("Explique la balance fractale et le blocage structurel")
    assert any(m["id"] == "balance_fractale" and m["hanzi"] == "平衡系" for m in matches)
    assert all(m["hanzi_is_source_of_truth"] is False for m in matches)


def test_obsidia_os0_typed_ast_and_roundtrip():
    ev = text_to_event("test", t=3)
    assert isinstance(ev, EVENT)
    flow = utterance_to_os0_flow("Si le moteur change, solliciter Sigma.", intent="question", flags=[])
    assert isinstance(flow, FLOW)
    assert isinstance(flow.steps[-1], RETURN)
    names = extract_os0_primitive_names(flow)
    assert "FLOW" in names and "EVENT" in names and "STATE" in names and "CALL" in names
    ser = serialize_os0_node(flow)
    assert ser["node"] == "FLOW"

    ir = compile_os_trad_ir("Balance fractale à 14 h", language="fr")
    assert ir["hanzi_canon_summary"]["concepts_count"] == 50
    assert ir["obsidia_os0_flow"]["node"] == "FLOW"
    assert "STATE" in ir["obsidia_os0_primitives"]


def test_canonical_ltcu_plus_formula_and_phases():
    sig_stable = compute_ltcu_plus("s1", context_drift=0.1, temporal_coherence=0.95, elapsed_steps=1)
    assert sig_stable.phase == "COHERENT_STABLE"
    assert sig_stable.update_weight == round((1.0 - 0.1) * 0.95 / 1, 4)
    assert sig_stable.advisory_only is True
    assert sig_stable.authorizes is False

    sig_drift = compute_ltcu_plus("s2", context_drift=0.8, temporal_coherence=0.5, elapsed_steps=1)
    assert sig_drift.phase == "DRIFT_HIGH"

    sig_decay = build_ltcu_plus_signal(signal_id="s3", turn_index=2, prior_topic="A", current_topic="B")
    assert sig_decay.phase == "DRIFT_HIGH"


def test_hexaflux_6_phase_transition_without_fake_64_hexagrams():
    tr = map_hexaflux_transition("t1", "LATENT", "IGNITION")
    assert tr.transition_type == "ACTIVATION_TRIGGER"
    assert tr.is_valid is True
    assert tr.advisory_only is True
    assert tr.authorizes is False

    bad = map_hexaflux_transition("t2", "LATENT", "DISSOLUTION")
    assert bad.transition_type == "UNKNOWN_TRANSITION"
    assert bad.is_valid is False
