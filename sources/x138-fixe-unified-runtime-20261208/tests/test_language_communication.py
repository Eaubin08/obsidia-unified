"""P3 contract: source-scoped roles, no semantic/identity/authority promotion."""
from copy import deepcopy
from dataclasses import asdict
import pytest
from app.semantic.lattice.french_grammar import parse_utterance


def projection(text,**ctx):
    from app.semantic.lattice.communication import project_communication
    return project_communication(parse_utterance(text),context=ctx or None)

def actual(p):return next(s for s in p['contexts'] if s['id']=='actual')
def act(p,predicate=None):
    return next(s for s in p['contexts'] if s['kind']=='DESCRIBED_SPEECH_ACT')
def by_text(p,text):return [m for m in p['mentions'] if m['text'].casefold()==text.casefold()]


def test_parser_exposes_p3_without_semantic_closure_change():
    f=parse_utterance('Je parle à Paul.')
    p=f.structural_analysis['communication']
    assert p['schema']=='BRODY_COMMUNICATION_STRUCTURE_V0'
    assert p['original_expression']==f.raw
    assert p['boundary']['semantic_resolution'] is False


def test_actual_roles_are_distinct_and_never_inferred_from_subject():
    p=projection('Paul dit que Julien ment.',source_ref='test:envelope',emitter_ids=['E'],
        sender_ids=['S'],receiver_ids=['R'],addressee_ids=['A'],speaker_ids=['L'],
        interlocutor_ids=['I'],narrator_ids=['N'],character_ids=['C'])
    a=actual(p)
    for role,value in [('emitter','E'),('sender','S'),('receiver','R'),('addressee','A'),('speaker','L'),('interlocutor','I'),('narrator','N'),('character','C')]:
        assert a['roles'][role]['refs']==[value]
    described=act(p)
    assert described['roles']['speaker']['refs']==[by_text(p,'Paul')[0]['id']]
    assert described['roles']['emitter']['refs']==[]
    assert p['boundary']['verified_fact'] is False


@pytest.mark.parametrize('word,role',[('Je','speaker'),('Tu','addressee'),('Me','speaker'),('Te','addressee')])
def test_deictic_reference_uses_only_declared_role(word,role):
    text={'Je':'Je parle.','Tu':'Tu parles.','Me':'Paul me parle.','Te':'Paul te parle.'}[word]
    p=projection(text,source_ref='test:context',speaker_ids=['alice'],addressee_ids=['bob'])
    refs=[r for r in p['references'] if r['mention_ref'] in {m['id'] for m in by_text(p,word)}]
    assert refs
    assert refs[0]['selected_ref']==('alice' if role=='speaker' else 'bob')
    assert refs[0]['verified_fact'] is False


@pytest.mark.parametrize('pronoun',['Il','Elle','Ils','Elles','Nous','Vous'])
def test_missing_context_preserves_pronoun_unknown(pronoun):
    p=projection(pronoun+' parle.')
    refs=[r for r in p['references'] if r['mention_ref'] in {m['id'] for m in by_text(p,pronoun)}]
    assert refs and all(r['selected_ref'] is None for r in refs)


def test_plural_does_not_invent_group_from_one_speaker():
    p=projection('Nous parlons.',source_ref='test:ctx',speaker_ids=['alice'])
    r=next(r for r in p['references'] if r['mention_ref']==by_text(p,'Nous')[0]['id'])
    assert r['candidate_refs']==[] and r['selected_ref'] is None


def test_reported_thought_retains_hierarchy_not_actual_speaker():
    p=projection('Paul dit que Luc pense que Julien ment.')
    speech=act(p);thought=next(s for s in p['contexts'] if s['kind']=='DESCRIBED_THOUGHT')
    assert thought['parent_ref']==speech['id']
    assert by_text(p,'Julien')[0]['scope_ref']==thought['id']
    assert actual(p)['roles']['speaker']['refs']==[]


@pytest.mark.parametrize('quotes',[('«','»'),('“','”'),('"','"')])
def test_quote_first_person_never_binds_to_actual_emitter(quotes):
    p=projection('Paul dit : '+quotes[0]+'Je parle.'+quotes[1],source_ref='test:ctx',speaker_ids=['actual'])
    q=next(s for s in p['contexts'] if s['kind']=='QUOTED_CONTENT')
    r=next(r for r in p['references'] if r['mention_ref']==by_text(p,'Je')[0]['id'])
    assert r['deictic_scope_ref']==q['id']
    assert 'actual' not in r['candidate_refs'] and r['selected_ref'] is None
    assert q['roles']['speaker']['refs']==[by_text(p,'Paul')[0]['id']]


def test_indirect_first_person_stays_in_utterance_deixis():
    p=projection('Paul dit que je parle.',source_ref='test:ctx',speaker_ids=['actual'])
    r=next(r for r in p['references'] if r['mention_ref']==by_text(p,'je')[0]['id'])
    assert r['deictic_scope_ref']=='actual' and r['selected_ref']=='actual'


def test_nested_quote_thought_scope_is_preserved():
    p=projection('Paul dit : « Luc pense que Julien ment. »')
    q=next(s for s in p['contexts'] if s['kind']=='QUOTED_CONTENT')
    t=next(s for s in p['contexts'] if s['kind']=='DESCRIBED_THOUGHT')
    assert t['parent_ref']==q['id']
    assert by_text(p,'Julien')[0]['scope_ref']==t['id']


def test_ambiguous_native_subject_not_repaired_by_p3():
    p=projection('Explique à Paul que Julien est parti.')
    s=act(p)
    assert s['roles']['speaker']['refs']==[]
    assert any(x['kind']=='NATIVE_SUBJECT_UNESTABLISHED' for x in p['uncertainties'])
    assert actual(p)['roles']['emitter']['refs']==[]


def test_narrator_is_described_not_actual_identity():
    p=projection('Elle raconte une histoire.')
    s=act(p)
    assert s['roles']['narrator']['refs']==s['roles']['speaker']['refs']
    assert actual(p)['roles']['narrator']['refs']==[]


def test_unclosed_quote_is_explicit_not_implicit_root_speech():
    p=projection('Paul dit : « Je parle.')
    assert any(u['kind']=='UNCLOSED_QUOTE' for u in p['uncertainties'])


@pytest.mark.parametrize('bad',[{'speaker_ids':['x']},{'source_ref':'x','authority':'ALLOW'},
    {'source_ref':'x','speaker_ids':'alice'},{'source_ref':'x','speaker_ids':['x','x']}])
def test_context_requires_bounded_provenance_and_no_authority(bad):
    with pytest.raises(ValueError):projection('Je parle.',**bad)


def test_projection_is_pure_source_spans_and_boundaries_preserved():
    from app.semantic.lattice.communication import project_communication
    f=asdict(parse_utterance('Paul dit que Luc pense que Julien ment.'))
    before=deepcopy(f);p=project_communication(f)
    assert f==before
    for m in p['mentions']:assert p['original_expression'][slice(*m['span'])]==m['text']
    for field in ('memory_write','canonical_write','execution_authorized','publication_permitted','semantic_resolution','verified_fact'):
        assert p['boundary'][field] is False
    assert p['boundary']['decision_authority']=='KX108_ONLY'


def rows():
    return [dict(id='t1',text='Je parle à Paul.',emitter_id='alice',session_id='s',scope_id='scope',
        perspective_id=None,source_ref='test:t1',role='user',use_status='CURRENT_USER_TURN'),
        dict(id='t2',text='Tu me réponds.',emitter_id='bob',session_id='s',scope_id='scope',
        perspective_id='bob',source_ref='test:t2',role='user',use_status='OUT_OF_CURRENT_SCOPE')]


def test_dialogue_changes_are_scoped_without_promoting_foreign_turn():
    from app.semantic.lattice.communication import organize_communication
    r=rows();d={'relations':[{'kind':'QUESTION_RESPONSE_CANDIDATE'}],'versions':[], 'reference_interpretations':[]}
    ctx={'t1':dict(source_ref='ctx:1',speaker_ids=['alice'],receiver_ids=['brody'],addressee_ids=['brody']),
         't2':dict(source_ref='ctx:2',speaker_ids=['bob'],receiver_ids=['alice'],addressee_ids=['alice'])}
    before=deepcopy(r);p=organize_communication(r,d,contexts=ctx)
    assert r==before
    assert p['turns'][1]['use_status']=='OUT_OF_CURRENT_SCOPE'
    assert {'EMITTER_CHANGE','SPEAKER_CHANGE','RECEIVER_CHANGE','ADDRESSEE_CHANGE','PERSPECTIVE_CHANGE'} <= {x['kind'] for x in p['relations']}
    assert p['dialogue_relation_refs']==d['relations']
    assert p['versions'][0]==organize_communication(r[:1],d,contexts={'t1':ctx['t1']})['versions'][0]


def test_context_conflict_is_kept_and_not_last_write_wins():
    from app.semantic.lattice.communication import organize_communication
    p=organize_communication(rows(),{},contexts={'t1':dict(source_ref='ctx:1',emitter_ids=['mallory'])})
    assert actual(p['turns'][0]['communication'])['roles']['emitter']['status']=='CONFLICTING_SOURCES'


def test_closed_session_and_cross_session_have_no_binding_or_change():
    from app.semantic.lattice.communication import organize_communication
    r=rows();r[1]['session_id']='foreign'
    p=organize_communication(r,{})
    assert p['relations']==[]
    p=organize_communication(r,{},closed=True)
    assert p['status']=='SESSION_CLOSED'
    assert all(actual(t['communication'])['roles']['emitter']['refs']==[] for t in p['turns'])


def test_p2_reference_corrections_are_carried_not_reinvented():
    from apps.obsidia_api.brody_user_expression_calibration import calibrate_session_expressions
    from tests.test_language_dialogue_closure import turn,SCOPE,selected
    texts=['Le directeur a parlé au responsable.','Il doit répondre demain.',
           'Je parle du responsable, pas du directeur.']
    ts=[turn(t,'t'+str(i+1)) for i,t in enumerate(texts)]
    p=calibrate_session_expressions(ts,**SCOPE)
    assert selected(p)
    c=p['dialogue_structure']['communication']
    assert c['reference_interpretations']==p['dialogue_structure']['reference_interpretations']
    assert not c['versions'][1]['reference_interpretations'][0]['selected_ref']
    assert any(x['selected_ref'] for x in c['versions'][2]['reference_interpretations'])
    assert p['original_expressions']==texts


def test_public_session_seam_accepts_explicit_context_without_promoting_preference():
    from apps.obsidia_api.brody_user_expression_calibration import calibrate_session_expressions
    from tests.test_language_dialogue_closure import turn,SCOPE
    ts=[turn('Je parle.','t1')]
    p=calibrate_session_expressions(ts,**SCOPE,communication_contexts={'t1':dict(source_ref='test:ctx',speaker_ids=['closure-speaker'],receiver_ids=['brody'])})
    c=p['dialogue_structure']['communication']
    assert actual(c['turns'][0]['communication'])['roles']['receiver']['refs']==['brody']
    assert p['memory_write'] is False and p['durable_profile_established'] is False


def test_thought_holder_is_not_automatically_a_speaker():
    p=projection('Paul pense que Julien ment.')
    thought=next(s for s in p['contexts'] if s['kind']=='DESCRIBED_THOUGHT')
    assert thought['roles']['speaker']['refs']==[]
    assert thought['perspective_holder']['refs']==[by_text(p,'Paul')[0]['id']]


def test_prior_interlocutor_is_a_candidate_not_a_selected_identity():
    from app.semantic.lattice.communication import organize_communication
    r=rows();r[1]['text']='Il parle.'
    p=organize_communication(r,{})
    reference=p['turns'][1]['communication']['references'][0]
    assert 'alice' in reference['candidate_refs']
    assert reference['selected_ref'] is None
    assert reference['prior_participant_candidates'][0]['turn_ref']=='t1'
    assert reference['verified_fact'] is False
    r[1]['session_id']='other'
    q=organize_communication(r,{})
    assert 'alice' not in q['turns'][1]['communication']['references'][0]['candidate_refs']


def test_null_optional_turn_context_is_empty_not_a_crash():
    from app.semantic.lattice.communication import organize_communication
    assert organize_communication(rows(),{},contexts={'t1':None})['turns']


def test_repaired_native_subject_is_consumed_with_group_provenance():
    p=projection('Marie explique à Paul que Julien est parti.')
    s=act(p)
    assert s['roles']['speaker']['status']=='DESCRIBED_ROLE'
    m=next(m for m in p['mentions'] if m['id']==s['roles']['speaker']['refs'][0])
    assert m['text']=='Marie' and m['function']=='SUBJECT'
    assert s['roles']['speaker']['source']==m['group_ref']
    assert actual(p)['roles']['emitter']['refs']==[]
    assert actual(p)['roles']['speaker']['refs']==[]
    assert p['boundary']['verified_fact'] is False
