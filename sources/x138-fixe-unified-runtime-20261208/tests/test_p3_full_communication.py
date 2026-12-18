"""P3 source-bound communication relations, never factual/authority closure."""
from copy import deepcopy
from dataclasses import asdict
import pytest
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.communication import project_communication,organize_communication


def p(text,**ctx):return project_communication(parse_utterance(text),context=ctx or None)
def mention(result,text):return next(m for m in result['mentions'] if m['text'].casefold()==text.casefold())
def binding(result,text):
 mid=mention(result,text)['id']
 return next(r['reference_binding'] for r in result['references'] if r['mention_ref']==mid)
def quoted(result):return next(s for s in result['contexts'] if s['kind']=='QUOTED_CONTENT')

@pytest.mark.parametrize('name,verb,quotes',[('Paul','dit',('«','»')),('Nadia','dit',('“','”')),('Marie','explique',('"','"'))])
def test_quoted_clitic_binds_to_described_speaker_not_actual_emitter(name,verb,quotes):
 result=p(name+' '+verb+' à Luc : '+quotes[0]+"Julien m'a appelé hier."+quotes[1],source_ref='test:actual',speaker_ids=['operator'])
 b=binding(result,"m'")
 assert b['status']=='SOURCE_BOUND_REFERENCE'
 assert b['referents']==[{'kind':'SOURCE_MENTION','mention_ref':mention(result,name)['id']}]
 assert b['verified_fact'] is False and b['semantic_resolution'] is False
 assert result['contexts'][0]['roles']['speaker']['refs']==['operator']
 assert mention(result,name)['id'] in result['contexts'][0]['roles']['quoted']['refs']
 assert mention(result,'Julien')['id'] not in result['contexts'][0]['roles']['quoted']['refs']


def test_nested_speaker_is_local_to_its_quote():
 result=p('Paul dit : « Nadia dit : “Julien m’a appelé.” »')
 assert binding(result,'m’')['referents']==[{'kind':'SOURCE_MENTION','mention_ref':mention(result,'Nadia')['id']}]
 assert quoted(result)['parent_ref'] is not None


def test_quote_without_colon_requires_adjacent_reporting_construction():
 result=p('Paul dit « Je parle. »')
 assert quoted(result)['reporting_act_ref']
 assert binding(result,'Je')['status']=='SOURCE_BOUND_REFERENCE'
 result=p('Paul parle et Luc arrive : « Je parle. »')
 assert 'reporting_act_ref' not in quoted(result)
 assert binding(result,'Je')['status']=='UNRESOLVED'


def test_unestablished_speaker_cannot_be_invented_from_a_capitalized_word():
 result=p('Marie dit à Paul : “Julien m’a appelé hier.”',source_ref='test:actual',speaker_ids=['operator'])
 assert quoted(result)['roles']['speaker']['refs']==[]
 assert binding(result,'m’')['status']=='UNRESOLVED'
 assert any(x['kind']=='NATIVE_SUBJECT_UNESTABLISHED' for x in result['uncertainties'])


def test_ambiguous_dative_never_becomes_a_resolved_tu():
 result=p('Paul lui dit : « Tu parles. »')
 assert binding(result,'Tu')['status']!='SOURCE_BOUND_REFERENCE'


def test_thought_does_not_get_a_speech_addressee():
 result=p('Paul pense à Marie.')
 thought=next(s for s in result['contexts'] if s['kind']=='DESCRIBED_THOUGHT')
 assert thought['perspective_holder']['refs']
 assert thought['roles']['addressee']['refs']==[]
 assert thought['roles']['speaker']['refs']==[]


def test_quote_time_is_not_filled_from_actual_time():
 result=p('Nadia dit : « Julien m’a appelé hier. »',source_ref='test:actual',time='2026-11-04T12:00:00+01:00')
 t=result['temporal_references'][0]
 assert t['expression']=='hier' and t['offset_days']==-1
 assert t['anchor_scope_ref']==quoted(result)['id']
 assert t['status']=='ANCHOR_UNKNOWN' and t['anchor_time'] is None
 assert t['calendar_date'] is None


def test_declared_report_time_is_a_source_not_a_calendar_invention():
 result=p('Nadia dit : « Julien m’a appelé hier. »',source_ref='test:time',level_times={'act:u1':'2026-11-02T08:00:00+01:00'})
 t=result['temporal_references'][0]
 assert t['anchor_time']=='2026-11-02T08:00:00+01:00'
 assert t['status']=='CONTEXT_ANCHORED' and t['calendar_date'] is None
 assert t['source_ref']=='test:time' and t['verified_fact'] is False


def test_unavailable_level_or_incomplete_quote_never_creates_a_binding():
 with pytest.raises(ValueError):p('Paul parle.',source_ref='test:bad',level_times={'act:missing':'date'})
 result=p('Paul dit : « Je parle.',source_ref='test:actual',speaker_ids=['operator'])
 assert binding(result,'Je')['status']=='UNRESOLVED'


def rows():
 return [dict(id='t1',text='Paul attend une réponse.',emitter_id='alice',session_id='s',scope_id='scope',perspective_id=None,source_ref='test:t1',role='user',use_status='CURRENT_USER_TURN'),
         dict(id='t2',text='Il parle.',emitter_id='bob',session_id='s',scope_id='scope',perspective_id=None,source_ref='test:t2',role='user',use_status='OUT_OF_CURRENT_SCOPE')]


def test_prior_mentioned_person_has_turn_scoped_candidates_not_an_identity_guess():
 r=rows();result=organize_communication(r,{})
 ref=result['turns'][1]['communication']['references'][0]
 assert any(m['turn_ref']=='t1' and m['text']=='Paul' for m in ref['prior_mention_candidates'])
 assert ref['reference_binding']['status']!='SOURCE_BOUND_REFERENCE'
 r[1]['session_id']='other';result=organize_communication(r,{})
 assert not result['turns'][1]['communication']['references'][0]['prior_mention_candidates']


def test_role_correction_is_an_overlay_with_immutable_prefix():
 r=rows();context={'t1':dict(source_ref='context:1',addressee_ids=['Paul']),
 't2':dict(source_ref='context:2',role_correction=dict(target_turn='t1',role='addressee',referent_ids=['Nadia'],source_ref='context:2'))}
 before=deepcopy(r);result=organize_communication(r,{},contexts=context)
 correction=result['role_interpretations'][0]
 assert correction['status']=='DECLARED_ROLE_CORRECTION'
 assert correction['referent_ids']==['Nadia'] and correction['original_claim']['refs']==['Paul']
 assert result['turns'][0]['communication']['contexts'][0]['roles']['addressee']['refs']==['Paul']
 assert result['versions'][0]['role_interpretations']==[]
 assert result['versions'][1]['role_interpretations']
 prefix=organize_communication(r[:1],{},contexts={'t1':context['t1']})
 assert prefix['versions'][0]==result['versions'][0] and before==r
 assert correction['verified_fact'] is False and correction['semantic_resolution'] is False


def test_competing_or_foreign_role_corrections_do_not_select_a_winner():
 r=rows();r.append({**r[1],'id':'t3','source_ref':'test:t3'})
 def ctx(ref,who):return dict(source_ref=ref,role_correction=dict(target_turn='t1',role='addressee',referent_ids=[who],source_ref=ref))
 result=organize_communication(r,{},contexts={'t2':ctx('context:2','Nadia'),'t3':ctx('context:3','Luc')})
 assert result['role_interpretations'][0]['status']=='CONFLICTING_CORRECTIONS'
 assert result['role_interpretations'][0]['referent_ids']==[]
 r[1]['scope_id']='foreign'
 result=organize_communication(r[:2],{},contexts={'t2':ctx('context:2','Nadia')})
 assert result['role_interpretations']==[] and result['uncertainties']


def test_conflicting_emitter_keeps_both_source_claims():
 result=organize_communication(rows(),{},contexts={'t1':dict(source_ref='context:conflict',emitter_ids=['mallory'])})
 root=result['turns'][0]['communication']['contexts'][0]
 assert root['roles']['emitter']['status']=='CONFLICTING_SOURCES'
 claims=root['roles']['emitter']['source_claims']
 assert {tuple(c['refs']) for c in claims}=={('alice',),('mallory',)}


def test_cross_speaker_question_response_and_return_are_descriptive():
 r=rows();r[0]['text']='Qui parle ?';r[1]['text']='Je parle.'
 r.append({**r[0],'id':'t3','text':'Je comprends.','source_ref':'test:t3'})
 result=organize_communication(r,{})
 assert any(x['kind']=='QUESTION_RESPONSE_CANDIDATE' for x in result['relations'])
 assert [x['target'] for x in result['relations'] if x['kind']=='EMITTER_CHANGE']==['t2','t3']
 assert result['boundary']['execution_authorized'] is False


def test_p2_reference_overlays_have_exact_links_to_p3_mentions():
 from tests.test_language_dialogue_closure import turn,SCOPE
 from apps.obsidia_api.brody_user_expression_calibration import calibrate_session_expressions
 raw=['Le directeur a parlé au responsable.','Il doit répondre demain.','Je parle du responsable, pas du directeur.']
 result=calibrate_session_expressions([turn(s,'t'+str(i+1)) for i,s in enumerate(raw)],**SCOPE)
 p3=result['dialogue_structure']['communication']
 links=p3['p2_mention_links']
 assert links and all(x['raw_sha256'] for x in links)
 selected=[x for x in p3['reference_interpretations'] if x['selected_ref']]
 assert selected
 assert all(any(link['p2_mention_ref']==x['selected_ref'] for link in links) for x in selected)
 assert all(x['original_reference_unchanged'] for x in selected)
 assert result['original_expressions']==raw


def test_coordinated_speakers_do_not_resolve_singular_je():
    result=p('Paul et Nadia disent : « Je parle. »')
    assert binding(result,'Je')['status']!='SOURCE_BOUND_REFERENCE'


def test_metadata_and_text_mentions_keep_separate_provenance():
    result=p('Paul dit : « Je parle. »',source_ref='context:roles',quoted_ids=['declared-citation'],mentioned_ids=['declared-topic'])
    root=result['contexts'][0]
    for role,identity in [('quoted','declared-citation'),('mentioned','declared-topic')]:
        claims=root['roles'][role]['source_claims']
        assert any(c['status']=='CONTEXT_DECLARED' and c['refs']==[identity] and c['source']=='context:roles' for c in claims)
        assert any(c['status']=='SOURCE_MENTIONS' for c in claims)


def test_scoped_context_can_supply_a_known_quoted_role_without_resolving_native_grammar():
    from app.semantic.lattice.communication import digest
    raw='Marie dit à Paul : “Julien m’a appelé hier.”'
    result=p(raw,source_ref='test:actual',speaker_ids=['operator'],level_roles={
        'act:u2':dict(source_ref='test:reported-speaker',raw_sha256=digest(raw),speaker_ids=['declared-Marie'])})
    b=binding(result,'m’')
    assert b['status']=='SOURCE_BOUND_REFERENCE'
    assert b['referents']==[dict(kind='DECLARED_IDENTITY',identity_ref='declared-Marie')]
    assert result['contexts'][0]['roles']['speaker']['refs']==['operator']
    assert any(x['kind']=='NATIVE_SUBJECT_UNESTABLISHED' for x in result['uncertainties'])
    assert b['identity_authenticated'] is False and b['semantic_resolution'] is False


def test_scoped_identity_claim_requires_the_exact_original_expression():
    with pytest.raises(ValueError):p('Paul dit : « Je parle. »',source_ref='test:actual',level_roles={
        'act:u1':dict(source_ref='test:bad',raw_sha256='0'*64,speaker_ids=['fake'])})


def test_conflicting_scoped_roles_are_ambiguous_with_both_claims():
    from app.semantic.lattice.communication import digest
    raw='Paul dit : « Je parle. »'
    result=p(raw,source_ref='test:actual',level_roles={'act:u1':dict(source_ref='test:conflict',raw_sha256=digest(raw),speaker_ids=['declared-Nadia'])})
    assert binding(result,'Je')['status']=='AMBIGUOUS'
    assert len(quoted(result)['roles']['speaker']['source_claims'])==2


def test_p2_links_reject_a_different_source_or_original_hash():
    from app.semantic.lattice.communication import digest
    r=rows()[:1]
    for sha,source in [('0'*64,r[0]['source_ref']),(digest(r[0]['text']),'foreign:source')]:
        fake=dict(id='fake:p2',turn_ref='t1',span=[0,4],text='Paul',provenance=dict(raw_sha256=sha,source_ref=source))
        assert organize_communication(r,{'mentions':[fake]})['p2_mention_links']==[]


def test_conflicting_reported_time_claims_remain_unknown():
    raw='Paul dit : « Julien a appelé hier. »'
    first=p(raw);q=quoted(first)
    result=p(raw,source_ref='context:times',level_times={'act:u1':'2026-11-02',q['id']:'2026-11-03'})
    assert result['temporal_references'][0]['status']=='ANCHOR_UNKNOWN'
    assert len(quoted(result)['time_claims'])==2
    assert any(x['kind']=='CONFLICTING_TIME_CLAIMS' for x in result['uncertainties'])
