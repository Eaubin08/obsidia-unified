"""Independent P2 contrasts: source-bound dialogue organization is not resolution.

Synthetic local sessions only. No ledger, model, service or canonical memory.
Assertions concern the public calibrate_session_expressions output, not helpers.
"""
from copy import deepcopy
from dataclasses import asdict
import json

import pytest

from app.semantic.lattice.french_grammar import parse_utterance
from apps.obsidia_api.brody_user_expression_calibration import calibrate_session_expressions

SCOPE = dict(emitter_id="p2-speaker", session_id="p2-session", scope_id="p2-topic")


def turn(text, key, **updates):
    value = dict(id=key, text=text, **SCOPE, perspective_id=None, role="user",
                 source_ref="synthetic:p2:" + key, declarations=[])
    value.update(updates)
    return value


def run(turns, **scope):
    return calibrate_session_expressions(turns, **{**SCOPE, **scope})


def dialogue(result):
    value = result["dialogue_structure"]
    assert value["schema"] == "BRODY_DIALOGUE_STRUCTURE_V0"
    assert all(isinstance(value[k], list) for k in
               ("turns", "mentions", "reference_candidates", "relations"))
    return value


def mentions(value, turn_ref=None, head=None):
    return [m for m in value["mentions"]
            if (turn_ref is None or m["turn_ref"] == turn_ref)
            and (head is None or m["head"].casefold() == head.casefold())]


def refs(value, turn_ref):
    ids = {m["id"] for m in mentions(value, turn_ref)}
    return [r for r in value["reference_candidates"] if r["anaphor_ref"] in ids]


CLIENT = ["Le client attend une réponse.", "Elle doit être plus claire."]


def test_source_bound_turn_order_and_originals_are_preserved():
    turns = [turn(t, "t" + str(i + 1)) for i, t in enumerate(CLIENT)]
    before = deepcopy(turns)
    result = run(turns)
    d = dialogue(result)
    assert turns == before
    assert [r["turn_ref"] for r in d["turns"]] == ["t1", "t2"]
    assert [r["order"] for r in d["turns"]] == sorted(r["order"] for r in d["turns"])
    for row, source in zip(d["turns"], turns):
        assert row["source_ref"] == source["source_ref"]
        assert row["raw_sha256"]
        assert row["use_status"] == "CURRENT_USER_TURN"
        assert isinstance(row["mention_refs"], list)
    assert result["original_expressions"] == CLIENT


def test_mentions_are_actual_raw_spans_with_function_and_provenance():
    turns = [turn(t, "t" + str(i + 1)) for i, t in enumerate(CLIENT)]
    d = dialogue(run(turns))
    raw = {t["id"]: t["text"] for t in turns}
    assert mentions(d, "t1", "client")
    assert mentions(d, "t1", "réponse")
    assert mentions(d, "t2", "elle")
    seen = set()
    for m in d["mentions"]:
        assert m["id"] not in seen
        seen.add(m["id"])
        start, end = m["span"]
        assert type(start) is int and type(end) is int and 0 <= start < end <= len(raw[m["turn_ref"]])
        assert raw[m["turn_ref"]][start:end] == m["text"]
        assert m["function"] and m["provenance"]


def test_pronominal_reference_keeps_candidates_without_semantic_resolution():
    d = dialogue(run([turn(t, "t" + str(i + 1)) for i, t in enumerate(CLIENT)]))
    references = refs(d, "t2")
    assert references
    response_ids = {m["id"] for m in mentions(d, "t1", "réponse")}
    assert any(response_ids.intersection(r["candidate_refs"]) for r in references)
    for r in references:
        assert r["selected_ref"] is None
        assert r["status"] == "REFERENCE_UNRESOLVED"
        assert isinstance(r["excluded_refs"], list)


@pytest.mark.parametrize("first,second,heads", [
    ("La demande concerne la réponse.", "Elle doit être plus claire.", {"demande", "réponse"}),
    ("Le client attend un message.", "Il doit être plus clair.", {"client", "message"}),
])
def test_multiple_compatible_antecedents_are_not_ranked_by_recency(first, second, heads):
    d = dialogue(run([turn(first, "t1"), turn(second, "t2")]))
    wanted = {m["id"] for m in mentions(d, "t1") if m["head"].casefold() in heads}
    assert len(wanted) >= 2
    candidates = refs(d, "t2")
    assert candidates
    assert any(len(wanted.intersection(r["candidate_refs"])) >= 2 for r in candidates)
    assert all(r["selected_ref"] is None for r in candidates)


@pytest.mark.parametrize("texts,selected,rejected", [
    (CLIENT + ["Je parle de la réponse, pas du client."], "réponse", "client"),
    (["Le responsable attend un message.", "Il doit être plus clair.",
      "Je parle du message, pas du responsable."], "message", "responsable"),
])
def test_explicit_nominal_clarification_is_source_bound_not_world_knowledge(texts, selected, rejected):
    result = run([turn(t, "t" + str(i + 1)) for i, t in enumerate(texts)])
    d = dialogue(result)
    positive = {m["id"] for m in mentions(d, "t1", selected)}
    negative = {m["id"] for m in mentions(d, "t1", rejected)}
    anaphors = {r["anaphor_ref"] for r in refs(d, "t2")}
    clarifications = [r for r in d["relations"] if r["kind"] == "CLARIFICATION"]
    assert positive and negative and anaphors and clarifications
    assert any(r["status"] == "SOURCE_BOUND_CLARIFICATION"
               and positive.intersection(r["candidate_selection_refs"])
               and negative.intersection(r["excluded_antecedent_refs"])
               and anaphors.intersection(r["target_reference_refs"])
               for r in clarifications)
    assert all(r["selected_ref"] is None for r in d["reference_candidates"])
    assert result["memory_write"] is False and result["canonical_write"] is False
    assert result["durable_profile_established"] is False


def test_negation_alone_is_not_fabricated_as_explicit_clarification():
    d = dialogue(run([turn(CLIENT[0], "t1"), turn("Le client ne répond pas.", "t2")]))
    assert not any(r["kind"] == "CLARIFICATION" and r.get("status") == "SOURCE_BOUND_CLARIFICATION"
                   for r in d["relations"])


@pytest.mark.parametrize("field,value", [
    ("session_id", "another-session"), ("emitter_id", "another-emitter"),
    ("scope_id", "another-topic"), ("role", "assistant"), ("role", "system"),
])
def test_foreign_or_non_user_mentions_never_become_current_user_antecedents(field, value):
    foreign = turn("La réponse est claire.", "foreign", **{field: value})
    d = dialogue(run([foreign, turn("Elle doit être plus claire.", "current")]))
    assert [r["turn_ref"] for r in d["turns"]] == ["foreign", "current"]
    row = d["turns"][0]
    assert row["use_status"] in {"OUT_OF_CURRENT_SCOPE", "NON_USER_TURN"}
    foreign_ids = {m["id"] for m in mentions(d, "foreign")}
    assert all(not foreign_ids.intersection(r["candidate_refs"]) for r in refs(d, "current"))
    assert row["raw_sha256"] and row["source_ref"] == foreign["source_ref"]


def test_perspective_change_is_visible_and_does_not_reinterpret_prior_turn():
    turns = [turn(CLIENT[0], "t1", perspective_id="company"),
             turn(CLIENT[1], "t2", perspective_id="client")]
    result = run(turns)
    d = dialogue(result)
    assert any(r["kind"] == "PERSPECTIVE_CHANGE" for r in d["relations"])
    prior_ids = {m["id"] for m in mentions(d, "t1")}
    assert all(not prior_ids.intersection(r["candidate_refs"]) for r in refs(d, "t2"))
    assert result["turns"][0]["perspective_id"] == "company"
    assert result["turns"][1]["perspective_id"] == "client"


def test_new_nominal_subject_is_not_forced_into_an_old_reference_chain():
    d = dialogue(run([turn(CLIENT[0], "t1"), turn("Le robot prépare un document.", "t2")]))
    old_ids = {m["id"] for m in mentions(d, "t1")}
    assert mentions(d, "t2", "robot")
    for r in refs(d, "t2"):
        assert r["selected_ref"] is None
    assert old_ids  # keeping old mentions is different from selecting them


def test_dialogue_structure_does_not_rewrite_frames_or_erase_closure_blockers():
    turns = [turn(t, "t" + str(i + 1)) for i, t in enumerate(CLIENT)]
    expected = [json.loads(json.dumps(asdict(parse_utterance(t["text"])), allow_nan=False)) for t in turns]
    result = run(turns)
    dialogue(result)
    assert [r["analysis"] for r in result["turns"]] == expected
    for row, frame in zip(result["turns"], expected):
        assert row["analysis"]["unresolved_references"] == frame["unresolved_references"]
        assert row["analysis"]["contradictions"] == frame["contradictions"]
    assert result["decision_authority"] == "KX108_ONLY"
    assert result["operational_plan_status"] == "HOLD"
    assert result["execution_authorized"] is False
    assert result["human_review_required"] is True
    assert result["publication_permitted"] is False


def test_structure_is_deterministic_and_never_aliases_the_supplied_turns():
    turns = [turn(t, "t" + str(i + 1)) for i, t in enumerate(CLIENT)]
    first = dialogue(run(turns))
    second = dialogue(run(turns))
    assert first == second
    first["turns"][0]["source_ref"] = "tampered-return-only"
    assert turns[0]["source_ref"] == "synthetic:p2:t1"
    assert second["turns"][0]["source_ref"] == "synthetic:p2:t1"


def _clarifications(value):
    return [r for r in value["relations"] if r["kind"] == "CLARIFICATION"]


def test_rejecting_the_same_focus_never_binds_a_clarification():
    turns = [turn(t, "t" + str(i + 1)) for i, t in enumerate(
        CLIENT + ["Je parle de la réponse, pas de la réponse."])]
    d = dialogue(run(turns))
    assert not any(r["status"] == "SOURCE_BOUND_CLARIFICATION" for r in _clarifications(d))
    assert all(r["selected_ref"] is None for r in d["reference_candidates"])


def test_two_open_anaphors_are_not_arbitrarily_chosen_by_later_clarification():
    texts = CLIENT + ["Elle reste claire.", "Je parle de la réponse, pas du client."]
    d = dialogue(run([turn(t, "t" + str(i + 1)) for i, t in enumerate(texts)]))
    assert refs(d, "t2") and refs(d, "t3")
    contrasts = _clarifications(d)
    assert contrasts and all(r["status"] == "TARGET_UNRESOLVED" for r in contrasts)
    assert all(r["selected_ref"] is None for r in d["reference_candidates"])


@pytest.mark.parametrize("utterance", [
    '« Je parle de la réponse, pas du client. »',
    "Paul dit que je parle de la réponse, pas du client.",
    "Si je parle de la réponse, pas du client, le robot attend.",
    "Je voudrais parler de la réponse, pas du client.",
    "Je parle de la réponse, pas du client, et je parle du document.",
])
def test_quoted_reported_hypothetical_or_multi_predicate_focus_is_not_source_bound(utterance):
    d = dialogue(run([turn(CLIENT[0], "t1"), turn(CLIENT[1], "t2"), turn(utterance, "t3")]))
    assert not any(r["status"] == "SOURCE_BOUND_CLARIFICATION" for r in _clarifications(d))
    assert all(r["selected_ref"] is None for r in d["reference_candidates"])
    assert d["boundary"]["semantic_resolution"] is False
    assert d["boundary"]["verified_fact"] is False


def test_closed_session_retains_sources_but_no_active_references():
    turns = [turn(t, "t" + str(i + 1)) for i, t in enumerate(CLIENT)]
    result = calibrate_session_expressions(turns, **SCOPE, closed=True)
    d = dialogue(result)
    assert d["closed"] is True and d["status"] == "SESSION_CLOSED"
    assert [r["turn_ref"] for r in d["turns"]] == ["t1", "t2"]
    assert d["reference_candidates"] == []
    assert result["provisional_preferences"] == []
    assert result["original_expressions"] == CLIENT
    assert not any(r.get("status") == "SOURCE_BOUND_CLARIFICATION" for r in _clarifications(d))


@pytest.mark.parametrize("mutation", ["source", "span", "selected", "authority", "memory"])
def test_tampered_dialogue_packet_is_not_accepted_by_session_validator(mutation):
    from apps.obsidia_api.brody_user_expression_calibration import validate_session_calibration
    turns = [turn(t, "t" + str(i + 1)) for i, t in enumerate(CLIENT)]
    packet = run(turns)
    d = dialogue(packet)
    assert validate_session_calibration(turns, packet, **SCOPE)
    changed = deepcopy(packet)
    d = changed["dialogue_structure"]
    if mutation == "source":
        d["turns"][0]["source_ref"] = "unbound:replacement"
    elif mutation == "span":
        d["mentions"][0]["span"] = [0, 1]
    elif mutation == "selected":
        d["reference_candidates"][0]["selected_ref"] = d["mentions"][0]["id"]
    elif mutation == "authority":
        d["boundary"]["decision_authority"] = "QWEN"
    else:
        d["boundary"]["canonical_write"] = True
    assert validate_session_calibration(turns, changed, **SCOPE) is False
    assert packet != changed


def test_contrasting_assertions_are_only_contradiction_candidates():
    turns = [turn("Le client comprend la réponse.", "t1"),
             turn("Le client ne comprend pas la réponse.", "t2")]
    d = dialogue(run(turns))
    candidates = [r for r in d["relations"] if r["kind"] == "CONTRADICTION_CANDIDATE"]
    assert candidates
    assert all(r["status"] == "CONTRASTING_ASSERTIONS_NOT_WORLD_VERDICT" for r in candidates)
    assert all(r["verified_fact"] is False for r in candidates)
    assert d["boundary"]["semantic_resolution"] is False
    assert d["boundary"]["verified_fact"] is False


def test_question_response_is_structural_candidate_not_verified_answer():
    turns = [turn("Le client comprend la réponse ?", "question"),
             turn("Le client comprend la réponse.", "answer")]
    result = run(turns)
    assert result["turns"][0]["analysis"]["surface_act"] == "interrogative"
    d = dialogue(result)
    links = [r for r in d["relations"] if r["kind"] == "QUESTION_RESPONSE_CANDIDATE"]
    assert any(r["source_turn"] == "question" and r["target_turn"] == "answer" for r in links)
    assert d["boundary"]["verified_fact"] is False
    assert result["execution_authorized"] is False


def test_appending_a_turn_does_not_rewrite_prior_output_or_prefix_snapshot():
    prefix_turns = [turn(t, "t" + str(i + 1)) for i, t in enumerate(CLIENT)]
    prefix = run(prefix_turns)
    saved = deepcopy(prefix)
    d_before = dialogue(prefix)
    expanded = run(prefix_turns + [turn("Je parle de la réponse, pas du client.", "t3")])
    d_after = dialogue(expanded)
    assert prefix == saved
    assert d_after["turns"][:2] == d_before["turns"]
    old_ids = {m["id"] for m in d_before["mentions"]}
    assert [m for m in d_after["mentions"] if m["id"] in old_ids] == d_before["mentions"]
    assert d_after["versions"][:2] == d_before["versions"]
    for row, old_row in zip(expanded["turns"][:2], saved["turns"]):
        assert row["analysis"] == old_row["analysis"]
