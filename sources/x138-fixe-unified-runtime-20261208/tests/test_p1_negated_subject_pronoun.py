"""P1 subject-pronoun evidence across negation/inversion, not a lexical blacklist."""
import pytest
from app.semantic.lattice.french_grammar import parse_utterance


@pytest.mark.parametrize('text',[
    'Tu ne dois pas lancer P et exécuter Q.',
    "Tu n'as pas à lancer P.",
    "Tu n'avais pas à exécuter le build.",
    'Tu ne veux pas lancer P et exécuter Q ?',
    'Tu ne peux ni lancer P ni exécuter Q.',
    'Tu ne peux ni lancer P ni exécuter Q ?',
    'Ne peux-tu ni lancer P ni exécuter Q ?',
    'Ne pourrais-tu ni lancer P ni exécuter Q ?',
    'Ne peux-tu ni lancer P, ni exécuter Q ?',
    "N'as-tu pas à préparer le dossier ?",
])
def test_written_subject_slot_never_creates_an_unspoken_taire_event(text):
    frame=parse_utterance(text)
    assert frame.units
    assert all(u.lemma!='taire' for u in frame.units)
    # The written pronoun is a grammatical observation. Existing H16 holds
    # its deontic content open and deliberately clears its semantic subject;
    # restoring a pronoun must not override that independent doctrine.
    subjects=[t for t in frame.structural_analysis['tokens'] if t['normalized']=='tu']
    assert len(subjects)==1 and subjects[0]['selected_nature']=='PRONOUN'
    assert text[slice(*subjects[0]['span'])].casefold()=='tu'
    if not any(u.subject=='tu' for u in frame.units):
        assert all(u.subject is None and u.pragmatic=='EMBEDDED' for u in frame.units)
        assert all('deontic_scope_open:'+u.id in frame.ambiguities for u in frame.units)
        from app.semantic.lattice.event_index import build_frame_event_index
        from app.semantic.lattice.ir_projection import governable_summary
        # The canonical event index keeps PREPARE/OTHER unresolved while an
        # EXECUTE/MENTION is NO_ASSERTION. Neither is a factual occurrence.
        assert all(e.occurrence_claim.value in {'NO_ASSERTION','UNRESOLVED'}
                   for e in build_frame_event_index(frame).events())
        summary=governable_summary(frame)
        assert summary['requested_world_actions']==[] and summary['confirmed_no_execute'] is False
        # H16 option A is already requalified as a non-blocking ambiguity.
        # Its canonical closure is not an authorization, occurrence or fact.
        assert frame.constraints==() and frame.closure is True
    assert 'corpus_subject_pronoun:tu' in frame.orthography_flags or 'corpus_inverted_subject_pronoun:tu' in frame.orthography_flags
    assert frame.structural_analysis['boundary']['semantic_resolution'] is False


@pytest.mark.parametrize('text',[
    'Tu ne peux ni lancer P ni exécuter Q.',
    'Ne peux-tu ni lancer P ni exécuter Q ?',
    'Ne pourrais-tu ni lancer P ni exécuter Q ?',
])
def test_removing_spurious_pronoun_event_restores_existing_open_operator_scope(text):
    frame=parse_utterance(text)
    operator=next(u for u in frame.units if u.lemma=='pouvoir')
    members=[u for u in frame.units if u.lemma in {'lancer','exécuter'}]
    assert len(members)==2
    assert all(u.pragmatic=='EMBEDDED' and u.embedded_under==operator.id for u in members)
    assert all('negated_scope_open:'+u.id in frame.ambiguities for u in members)
    assert not frame.closure


@pytest.mark.parametrize('text',[
    'Il a tu son avis.',
    'Tu as tu ton avis.',
    'As-tu tu ton avis ?',
    "N'as-tu pas tu ton avis ?",
])
def test_actual_taire_participle_is_not_a_subject_pronoun(text):
    frame=parse_utterance(text)
    events=[u for u in frame.units if u.lemma=='taire']
    assert len(events)==1
    assert events[0].verb_form=='PARTICIPLE'
    assert frame.structural_analysis['boundary']['verified_fact'] is False


def test_positive_inverted_question_keeps_existing_directive_interpretation():
    frame=parse_utterance('Peux-tu préparer le dossier ?')
    assert all(u.lemma!='taire' for u in frame.units)
    action=next(u for u in frame.units if u.lemma=='préparer')
    assert action.subject=='tu' and action.pragmatic=='INDIRECT_REQUEST'


@pytest.mark.parametrize('text,form',[
    ('As-tu tu ton avis ?','tu'),
    ('Est-elle elle-même ?','elle'),
])
def test_repeated_form_across_different_hyphen_boundaries_is_not_erased(text,form):
    from app.semantic.lattice.french_grammar import _tokenize
    tokens,disfluencies,_=_tokenize(text)
    forms=[t for t in tokens if t.low==form]
    assert len(forms)==2
    assert forms[0].hyphen_before is True and forms[1].hyphen_before is False
    assert all(text[t.start:t.end].casefold()==form for t in forms)
    assert 'repetition:'+form not in disfluencies


def test_real_participle_has_its_own_raw_position_after_inverted_subject():
    text='As-tu tu ton avis ?'
    frame=parse_utterance(text)
    event=next(u for u in frame.units if u.lemma=='taire')
    assert event.span==(text.rfind('tu'),text.rfind('tu')+2)
    assert event.subject=='tu' and event.verb_form=='PARTICIPLE'
