"""FAIRE constructions: grammatical shape does not license a semantic sense."""
import copy
import pytest
from dataclasses import asdict
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.event_index import build_frame_event_index
from apps.obsidia_api.brody_user_expression_calibration import calibrate_user_expression,validate_user_expression_calibration

CASES=['Ça fait robot.','Ça fait naturel.','Ça fait du bruit.','Le robot fait une réponse.',
       'Je fais confiance à Marie.','Je ne fais pas confiance à Marie.','Cela fait sens.',
       'Cette explication fait sens.',"Cette explication n'a pas de sens.",
       'Il faut que ça fasse naturel.','Faut pas que sa fasse robot.']

def cal(text):return calibrate_user_expression(text,emitter_id='fixture-a',session_id='fixture-session',scope_id='faire')
def frames(packet):return [c for c in packet['contextual_interpretation_candidates'] if c['kind']=='FAIRE_CONSTRUCTION_CANDIDATE']

@pytest.mark.parametrize('text',CASES)
def test_original_scope_and_no_preference_or_memory_promotion(text):
    p=cal(text)
    assert p['original_expression']==text and p['source_analysis']['raw']==text
    assert p['lexical_preferences']==[]
    assert p['boundary']['memory_write'] is False and p['boundary']['canonical_write'] is False
    assert p['boundary']['decision_authority']=='KX108_ONLY'
    assert all(c['semantic_selection'] is False for c in p['normalization_candidates'])

@pytest.mark.parametrize('text',['Je fais confiance à Marie.','Je ne fais pas confiance à Marie.','Paul fait confiance.','Cela fait sens.','Cette explication fait sens.'])
def test_corpus_backed_nominal_slot_not_extra_finite_predicates(text):
    f=parse_utterance(text)
    assert not any(u.lemma in {'confiancer','sentir','marier'} for u in f.units)
    head=next(u for u in f.units if u.lemma=='faire')
    assert len(head.objects)==1 and head.objects[0].head in {'confiance','sens'}
    assert not f.closure and any('unresolved_faire_function' in m for m in f.missing)
    assert any('corpus_faire_nominal:' in x for x in f.orthography_flags)

def test_prepositional_complement_retains_source_and_unknown_role():
    f=parse_utterance('Je fais confiance à Marie.')
    assert len(f.oblique_arguments)==1
    o=f.oblique_arguments[0]
    assert o.marker=='à' and o.role=='UNRESOLVED'
    assert f.raw[o.argument.span[0]:o.argument.span[1]]=='Marie'
    assert f.raw[o.span[0]:o.span[1]]=='à Marie'
    assert o.unit==next(u.id for u in f.units if u.lemma=='faire')

def test_negative_support_candidate_keeps_negation_scope():
    f=parse_utterance('Je ne fais pas confiance à Marie.')
    u=next(u for u in f.units if u.lemma=='faire')
    assert u.polarity=='negative' and u.negation_confirmed is True
    assert u.epistemic=='UNRESOLVED_GOVERNANCE' and not f.closure

@pytest.mark.parametrize('text,shape',[
    ('Ça fait robot.','BARE_NP'),('Ça fait naturel.','BARE_NP'),
    ('Ça fait du bruit.','PARTITIVE_NP'),('Le robot fait une réponse.','DETERMINED_NP'),
    ('Je fais confiance à Marie.','BARE_NP_WITH_OBLIQUE')])
def test_candidates_use_full_syntactic_signature(text,shape):
    p=cal(text);items=frames(p)
    assert len(items)==1
    c=items[0]
    assert c['shape']==shape and c['semantic_selection'] is False and c['verified_fact'] is False
    assert c['signature']['subject'] is not None
    assert c['signature']['unit_ref'] and c['signature']['object_refs'] and c['provenance']
    assert c['semantic_license']=='NOT_ESTABLISHED'

def test_no_determiner_implies_production_or_observed_result():
    p=cal('Ça fait une différence.');c=frames(p)[0]
    assert c['shape']=='DETERMINED_NP'
    assert c['semantic_selection'] is False and c['verified_fact'] is False
    assert c['semantic_license']=='NOT_ESTABLISHED'

def test_nominal_multiword_not_silently_closed():
    f=parse_utterance('Je fais sens commun.')
    assert not any(u.lemma=='sentir' for u in f.units)
    assert any(a.text=='sens commun' for u in f.units for a in u.objects)
    assert not f.closure and any('unresolved_faire_function' in m for m in f.missing)

def test_have_negative_nominal_contrast_is_not_faire():
    f=parse_utterance("Cette explication n'a pas de sens.")
    assert len(f.units)==1 and f.units[0].predicate=='HAVE'
    u=f.units[0]
    assert u.subject=='explication' and u.polarity=='negative'
    assert [a.text for a in u.objects]==['de sens']
    assert not frames(cal(f.raw))

def test_causative_infinitive_not_nominalized():
    f=parse_utterance('Je fais répondre le robot.')
    assert any(u.lemma=='répondre' and u.verb_form=='INFINITIVE' for u in f.units)
    assert not any('corpus_faire_nominal:répondre' in m for m in f.orthography_flags)

def test_genuine_finite_homographs_with_subject_unchanged():
    f=parse_utterance('Je sens du bruit.');assert any(u.lemma=='sentir' for u in f.units)
    f=parse_utterance('Paul marie Marie.');assert any(u.lemma=='marier' for u in f.units)

def test_preposition_infinitive_not_declared_named_entity():
    f=parse_utterance('Je fais confiance à marier.')
    assert any(u.lemma=='marier' and u.verb_form=='INFINITIVE' for u in f.units)

def test_missing_nominal_attestation_no_forced_parse_no_false_success(monkeypatch):
    import app.semantic.lattice.lexical_corpus as corpus
    def unavailable(*a,**kw):return ()
    monkeypatch.setattr(corpus,'lookup_surface_form',unavailable)
    f=parse_utterance('Je fais sens.')
    assert not any('corpus_faire_nominal:' in x for x in f.orthography_flags)
    assert not f.closure

def test_nominal_and_verbal_lexical_alternatives_remain_visible():
    p=cal('Je fais confiance à Marie.');c=frames(p)[0]
    readings=c['lexical_evidence']
    assert any(r['pos']=='noun' for r in readings)
    assert any(r['pos']=='verb' for r in readings)
    assert all(r['source_id'] for r in readings)

def test_candidate_tampering_rejected():
    text='Je fais confiance à Marie.';p=cal(text)
    assert validate_user_expression_calibration(text,p,emitter_id='fixture-a',session_id='fixture-session',scope_id='faire')
    changed=copy.deepcopy(p);frames(changed)[0]['semantic_selection']=True
    assert not validate_user_expression_calibration(text,changed,emitter_id='fixture-a',session_id='fixture-session',scope_id='faire')

def test_raw_oral_normalization_not_selected_and_final_hold_preserved():
    from tests.test_brody_session_calibration import sequence,run
    r=run(sequence())
    assert r['status']=='SESSION_CALIBRATION_PARTIAL'
    assert r['turns'][2]['text']=='faut pas que sa fasse robot'
    assert all(c['semantic_selection'] is False for c in r['turns'][2]['calibration']['normalization_candidates'])
    assert r['multiturn_understanding']=='HOLD' and r['operational_plan_status']=='HOLD'


@pytest.mark.parametrize('text',['Paul a fait une réponse.','Paul a répondu.','Paul a eu une réponse.'])
def test_actual_auxiliary_chains_not_replaced_by_nominal_have(text):
    f=parse_utterance(text)
    assert len(f.units)==1 and f.units[0].verb_form=='PARTICIPLE'
    assert f.units[0].subject=='paul'

@pytest.mark.parametrize('text',['Paul a grand.','Paul a robot.','Paul a un zxqvortex.','Paul a un rapidement.'])
def test_have_fallback_does_not_close_unlicensed_nominal(text):
    f=parse_utterance(text)
    assert not f.closure

def test_simple_attested_determined_have_retains_np_not_meaning_claim():
    f=parse_utterance('Paul a un robot.')
    assert len(f.units)==1 and f.units[0].predicate=='HAVE'
    assert [a.text for a in f.units[0].objects]==['un robot']
    assert not frames(cal(f.raw))

def test_oblique_without_direct_np_not_described_as_bare_np():
    p=cal('Paul fait avec Marie.');c=frames(p)[0]
    assert c['signature']['object_refs']==[]
    assert c['shape']=='OBLIQUE_ONLY'
    assert c['semantic_license']=='NOT_ESTABLISHED'

def test_dangling_preposition_not_invented_as_trust_target():
    f=parse_utterance('Je fais confiance à.')
    assert not f.closure
    assert not any(o.role!='UNRESOLVED' for o in f.oblique_arguments)
    assert all(c['semantic_selection'] is False for c in frames(cal(f.raw)))

def test_negation_and_intervening_modifier_do_not_break_nominal_attachment():
    f=parse_utterance('Je ne fais pas vraiment confiance à Marie.')
    assert not any(u.lemma in {'confiancer','marier'} for u in f.units)
    u=next(u for u in f.units if u.lemma=='faire')
    assert u.polarity=='negative' and [a.head for a in u.objects]==['confiance']
    assert not f.closure

def test_coordination_preserved_without_promoting_production():
    p=cal('Je fais une réponse et un résumé.');u=next(u for u in p['source_analysis']['units'] if u['lemma']=='faire')
    assert [a['text'] for a in u['objects']]==['une réponse','un résumé']
    assert frames(p)[0]['verified_fact'] is False

def test_reflexive_cue_is_source_data_not_new_trust_relation():
    p=cal('Je me fais confiance.')
    c=frames(p)[0]
    assert any(x['surface']=='me' for x in c['signature']['reflexive_cues'])
    assert c['semantic_license']=='NOT_ESTABLISHED'

def test_genuine_imperative_after_boundary_not_nominalized():
    f=parse_utterance('Fais une réponse. Sens le bruit.')
    assert any(u.lemma=='sentir' for u in f.units)

@pytest.mark.parametrize('text',['Je fais confiance à Marie.','Cela fait sens.'])
def test_lexical_corpus_identity_bound_to_candidate_provenance(text):
    c=frames(cal(text))[0]
    assert c['provenance']['corpus_identity']['status']=='READY'
    assert c['provenance']['corpus_identity']['verified_fact'] is False

def test_unverified_corpus_cannot_license_nominal_selection(monkeypatch):
    import periphery.language.lexical_corpus as corpus
    monkeypatch.setattr(corpus,'corpus_identity',lambda:{'status':'UNVERIFIED','reason':'FIXTURE_PIN'})
    f=parse_utterance('Je fais sens.')
    assert not any('corpus_faire_nominal:' in x for x in f.orthography_flags)
    assert not f.closure

def test_construction_metadata_does_not_verify_target_identity():
    c=frames(cal('Je fais confiance à Marie.'))[0]
    assert c['entity_identity_verified'] is False
    assert c['signature']['oblique_refs'][0]['role']=='UNRESOLVED'
