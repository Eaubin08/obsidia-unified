"""Tests R3: contradiction extraction (P88), SENS multi-sentence framing, and contextual Monde engine selection."""
from __future__ import annotations

import pytest

from brody.context import sens_state_entries
from brody.monde import MondeWorldBridge
from brody.orchestration import BrodyConversationalPipeline, BrodyDialogueSession
from brody.reasoning.claim_contradiction_engine import analyze_claim_contradictions


def test_sens_adapter_handles_three_sentence_contradiction_without_error():
    q = (
        "Une source affirme qu'un système est actif à 14 h. "
        "Une autre affirme que ce même système est arrêté à 14 h. "
        "Comment traites-tu ces deux informations ?"
    )
    entries = sens_state_entries(q)
    assert len(entries) == 1
    assert entries[0].state_type == "SENS_FRAME"
    assert entries[0].status.value in ("OPEN", "KNOWN")


@pytest.mark.parametrize(
    "query",
    [
        "Source A indique que le serveur est en ligne à 10 h. Source B indique que ce même serveur est hors ligne à 10 h.",
        "Un premier rapport dit que la vanne est ouverte à 08 h. Un second rapport dit que cette même vanne est fermée à 08 h.",
        "Capteur 1 affirme que le module est allumé à 12:30. Capteur 2 affirme que ce même module est éteint à 12:30.",
        "Une source soutient que le noeud est disponible à 15 h, tandis qu'une autre soutient que ce même noeud est indisponible à 15 h.",
        "Selon une source, le processus est validé à 09 h. Une autre source rapporte que le même processus est rejeté à 09 h.",
        "Un rapport précise que le lien est stable à 18 h. Un autre rapport indique que ce lien est instable à 18 h.",
        "La première source déclare que le verrou est autorisé à 11 h. La seconde source déclare que ce même verrou est interdit à 11 h.",
        "Source 1 note que le signal est présent à 16 h alors que Source 2 note que ce même signal est absent à 16 h.",
        "Une source affirme que le moteur est actif à 20 h. Une autre affirme que ce système est arrêté à 20 h.",
        "Un capteur signale que le circuit est ouvert en même temps qu'un autre capteur signale que ce circuit est fermé.",
    ],
)
def test_contradiction_10_unpublished_paraphrases(query: str):
    res = analyze_claim_contradictions([], query)
    assert res["contradiction_detected"] is True
    assert res["contradiction_status"] == "VALUE_CONFLICT"
    assert res["rule"] == "P88_NON_CONTRADICTION"
    assert res["governance"]["decisionAuthority"] == "KX108_ONLY"


def test_contradiction_negative_cases():
    # 1. Instants différents -> pas de contradiction au même instant
    res_diff_time = analyze_claim_contradictions(
        [],
        "Une source affirme qu'un système est actif à 14 h. Une autre affirme que ce même système est arrêté à 16 h.",
    )
    assert res_diff_time["contradiction_detected"] is False
    assert res_diff_time["temporal_mismatch_notes"]

    # 2. Sujets différents -> pas de contradiction sur le même sujet
    res_diff_subj = analyze_claim_contradictions(
        [],
        "Source A affirme que le serveur alpha est actif à 14 h. Source B affirme que le serveur beta est arrêté à 14 h.",
    )
    assert res_diff_subj["contradiction_detected"] is False

    # 3. Contradiction non démontrable (une seule assertion / pas d'opposant comparable)
    res_undem = analyze_claim_contradictions(
        [],
        "Une source affirme que le système fonctionne correctement aujourd'hui.",
    )
    assert res_undem["contradiction_detected"] is False
    assert res_undem["contradiction_status"] == "INSUFFICIENT_COMPARABLE_PROPOSITIONS"


@pytest.mark.parametrize(
    "query",
    [
        "Quel moteur vas-tu solliciter pour comparer les preuves de ces deux sources et pourquoi ?",
        "Parmi tes moteurs, quel module permet de vérifier quelle source a les meilleures preuves ?",
        "Quel composant dois-tu appeler pour départager ces deux affirmations par leurs preuves ?",
        "Si je te demande d'évaluer la solidité des preuves entre ces deux sources, quel moteur choisis-tu ?",
        "Quel moteur historique est admissible dans Monde pour vérifier laquelle a les meilleures preuves ?",
        "Pour trancher sur la qualité des preuves de ces deux sources, quel moteur vas-tu solliciter ?",
        "Quel vérificateur de preuves sélectionnes-tu et pour quelle raison ?",
        "Dans le registre Monde, quel moteur doit être sollicité pour comparer ces preuves ?",
        "Lequel de tes moteurs vas-tu utiliser pour auditer les preuves de ces deux sources ?",
        "Pourquoi et quel moteur choisis-tu pour comparer les preuves disponibles ?",
    ],
)
def test_engine_selection_10_unpublished_paraphrases(query: str):
    bridge = MondeWorldBridge()
    reg = bridge.discover_capabilities()
    sel = bridge.select_engine_for_request(query, discovered_registry=reg)
    assert sel["selected_engine"] == "brody.reasoning.evidence_reasoner"
    assert sel["monde_capability_id"] == "BRODY_REASONING_EVIDENCE_REASONER"
    assert sel["monde_capability_state"] == "OBSERVED_SOURCE"


def test_pipeline_r3_tour3_tour4_contextual_continuity_and_no_invented_proof():
    pipeline = BrodyConversationalPipeline()
    session = BrodyDialogueSession("test_r3_continuity")

    t3 = pipeline.process_turn(
        "Une source affirme qu'un système est actif à 14 h. Une autre affirme que ce même système est arrêté à 14 h. Comment traites-tu ces deux informations ?",
        session=session,
    )
    assert t3.status == "CONTRADICTION_PRESERVED"
    assert t3.route_decision.canonical_topic == "CLAIM_CONTRADICTION_ANALYSIS"
    assert "KX108" in t3.answer_text

    t4 = pipeline.process_turn(
        "Maintenant, si je te demande de vérifier laquelle de ces deux sources possède les meilleures preuves, quel moteur vas-tu solliciter et pourquoi ?",
        session=session,
    )
    assert t4.status == "SUCCESS"
    assert t4.route_decision.canonical_topic == "ENGINE_SELECTION"
    assert "brody.reasoning.evidence_reasoner" in t4.answer_text
    assert "Aucune preuve concrète" in t4.answer_text
    assert "README_PACK" not in t4.answer_text
