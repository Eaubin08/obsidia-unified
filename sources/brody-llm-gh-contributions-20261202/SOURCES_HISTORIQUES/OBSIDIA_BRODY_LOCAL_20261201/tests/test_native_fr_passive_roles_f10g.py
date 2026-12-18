"""F10g RED tests: source-bound passive patient/agent role candidates."""

from app.semantic.lattice.french_grammar import parse_utterance


def _frame(text):
    return parse_utterance(text, language="fr")


def _passive(frame):
    rows = [item for item in frame.structural_analysis["alternatives"]
            if item.get("kind") == "PASSIVE_EVENT_OR_RESULT_STATE"]
    assert len(rows) == 1
    return next(item for item in rows[0]["interpretations"]
                if item["kind"] == "PASSIVE_EVENT_CANDIDATE")


def _group(frame, group_ref):
    return next(group for group in frame.structural_analysis["groups"]
                if group["id"] == group_ref)


def test_explicit_par_name_links_patient_agent_pp_and_complement_np_without_selection():
    text = "Le colis a été livré par Nora."
    frame = _frame(text)
    passive = _passive(frame)
    patient = _group(frame, passive["patient_group_ref"])
    assert patient["raw"] == "Le colis"
    assert passive["patient_role_selected"] is False
    assert len(passive["agent_candidates"]) == 1
    candidate = passive["agent_candidates"][0]
    pp = _group(frame, candidate["pp_group_ref"])
    complement = _group(frame, candidate["complement_group_ref"])
    assert pp["raw"] == "par Nora"
    assert complement["raw"] == "Nora"
    assert candidate["role"] == "AGENT"
    assert candidate["role_selected"] is False
    assert candidate["verified_fact"] is False


def test_plural_patient_and_agent_linkage_preserves_source_spans():
    text = "Les lettres ont été écrites par Marie."
    frame = _frame(text)
    passive = _passive(frame)
    patient = _group(frame, passive["patient_group_ref"])
    assert patient["raw"] == "Les lettres"
    candidate = passive["agent_candidates"][0]
    assert _group(frame, candidate["pp_group_ref"])["raw"] == "par Marie"
    assert _group(frame, candidate["complement_group_ref"])["raw"] == "Marie"
    assert candidate["role_selected"] is False


def test_absent_agent_does_not_create_a_candidate():
    frame = _frame("Le colis a été livré.")
    passive = _passive(frame)
    assert passive["agent_candidates"] == []
    assert passive["unresolved_par_complements"] == []


def test_par_bateau_is_not_promoted_to_an_agent_candidate():
    frame = _frame("Le colis a été transporté par bateau.")
    passive = _passive(frame)
    assert passive["agent_candidates"] == []
    assert passive["agent_pp_candidate_refs"] == []
    assert len(passive["unresolved_par_complements"]) == 1
    unresolved = passive["unresolved_par_complements"][0]
    assert _group(frame, unresolved["pp_group_ref"])["raw"] == "par bateau"
    assert _group(frame, unresolved["complement_group_ref"])["raw"] == "bateau"
    assert unresolved["role_candidates"] == ["AGENT", "INSTRUMENT"]
    assert unresolved["selected_role"] is None
    assert unresolved["verified_fact"] is False


def test_active_delivery_does_not_create_passive_role_candidates():
    frame = _frame("Marie a livré le colis.")
    assert [unit.lemma for unit in frame.units] == ["livrer"]
    assert [item for item in frame.structural_analysis["alternatives"]
            if item.get("kind") == "PASSIVE_EVENT_OR_RESULT_STATE"] == []


def test_simple_etre_attribute_and_rester_attribute_remain_unselected():
    for text in ("Les fenêtres sont fermées.", "Les fenêtres restent fermées."):
        frame = _frame(text)
        alts = frame.structural_analysis["alternatives"]
        assert not [item for item in alts
                    if item.get("kind") == "PASSIVE_EVENT_OR_RESULT_STATE"]
        relevant = [item for item in alts if item.get("selected") is None]
        assert relevant
        assert all(item.get("verified_fact") is False for item in relevant
                   if "verified_fact" in item)
