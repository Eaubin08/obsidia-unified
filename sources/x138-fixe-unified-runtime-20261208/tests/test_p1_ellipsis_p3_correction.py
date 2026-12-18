"""P1 source constituents -> P2-scoped P3 interpretation, never factual admission."""
from copy import deepcopy
from dataclasses import asdict
import pytest
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.communication import organize_communication

@pytest.mark.parametrize('raw,positive,negative,kind',[
 ('à Nadia, pas à Paul','à Nadia','à Paul','PP'),
 ('avec Luc, pas avec Julien','avec Luc','avec Julien','PP'),
 ('de la réponse, pas de la question','de la réponse','de la question','PP'),
 ('Nadia, pas Paul','Nadia','Paul','NP'),
 ('La réponse, pas la question','La réponse','la question','NP'),
])
def test_constituents_and_contrast_without_inventing_a_predicate(raw,positive,negative,kind):
 f=parse_utterance(raw);s=f.structural_analysis
 assert not f.units
 c=s['constituent_contrasts'][0];groups={g['id']:g for g in s['groups']}
 a,b=groups[c['proposed_group_ref']],groups[c['rejected_group_ref']]
 assert a['raw']==positive and b['raw']==negative and a['kind']==kind and b['kind']==kind
 assert c['host_predicate_ref'] is None
 assert c['semantic_resolution'] is False and c['verified_fact'] is False
 assert b['constituent_polarity']=='negative'
 assert any(d['relation']=='CONSTITUENT_NEGATION' and d['head']==b['id'] for d in s['dependencies'])
 for g in (a,b):assert raw[slice(*g['span'])]==g['raw'] and g['predicate_ref'] is None


def test_coordination_is_not_replacement_and_unknowns_are_not_facts():
 for raw in ['à Nadia et Paul','à Nadia ou Paul','Qzorp']:
  f=parse_utterance(raw);s=f.structural_analysis
  assert not f.units and not s['constituent_contrasts']
  assert s['boundary']['verified_fact'] is False
 assert any(g['kind']=='PP' for g in parse_utterance('à Nadia et Paul').structural_analysis['groups'])


def turn(i,text,**kw):
 r=dict(id=i,text=text,emitter_id='alice',session_id='s',scope_id='scope',perspective_id=None,
        source_ref='synthetic:'+i,role='user',use_status='CURRENT_USER_TURN',declarations=[])
 r.update(kw);return r

def run(texts,changes=None):
 rows=[turn('t'+str(i+1),t,**(changes or {}).get(i,{})) for i,t in enumerate(texts)]
 ctx={r['id']:dict(source_ref='context:'+r['id'],speaker_ids=['alice']) for r in rows}
 before=deepcopy(rows);p=organize_communication(rows,{},contexts=ctx)
 assert rows==before
 return rows,p

@pytest.mark.parametrize('text',['Je parle à Nadia, pas à Paul.','Je m’adresse à Nadia, pas à Paul.',
                                'à Nadia, pas à Paul','Nadia, pas Paul'])
def test_source_bound_recipient_replacement_uses_p1_and_p2(text):
 rows,p=run(['Je parle à Paul.',text])
 c=p['role_interpretations'][0]
 assert c['target_turn']=='t1' and c['target_scope_ref']=='act:u1'
 assert c['status']=='SOURCE_BOUND_ROLE_INTERPRETATION'
 assert c['original_role_unchanged'] is True and c['verified_fact'] is False and c['semantic_resolution'] is False
 assert c['proposed_mentions'][0]['text']=='Nadia'
 assert c['rejected_mentions'][0]['text']=='Paul'
 assert c['proposed_mentions'][0]['group_ref']
 assert c['p2_relation_refs'] and c['p1_contrast_refs']
 assert p['versions'][0]['role_interpretations']==[]
 assert p['turns'][0]['communication']['contexts'][1]['roles']['addressee']['refs']

@pytest.mark.parametrize('text',[
 'Je parle de Nadia, pas de Paul.','avec Nadia, pas avec Paul',
 'Paul parle à Nadia, pas à Paul.','Paul dit : « Je parle à Nadia, pas à Paul. »',
 'Je ne parle pas à Nadia, pas à Paul.','à Nadia, pas à Luc',
 'Je prépare une réponse à Nadia, pas à Paul.',
])
def test_contrast_does_not_automatically_mean_a_recipient_correction(text):
 _,p=run(['Je parle à Paul.',text])
 assert not [c for c in p['role_interpretations'] if c.get('status')=='SOURCE_BOUND_ROLE_INTERPRETATION']

@pytest.mark.parametrize('field,value',[('session_id','foreign'),('scope_id','foreign'),('perspective_id','foreign'),('emitter_id','other')])
def test_context_barriers_are_preserved(field,value):
 _,p=run(['Je parle à Paul.','à Nadia, pas à Paul'],{1:{field:value}})
 assert not p['role_interpretations']


def test_multiple_targets_are_kept_open_not_nearest_selected():
 _,p=run(['Je parle à Paul.','Je parle à Paul.','à Nadia, pas à Paul'])
 assert not p['role_interpretations']
 assert any(u['kind']=='NATIVE_ROLE_TARGET_AMBIGUOUS' for u in p['uncertainties'])


def test_conflicting_corrections_and_prefix_history():
 texts=['Je parle à Paul.','à Nadia, pas à Paul','à Luc, pas à Paul']
 _,prefix=run(texts[:2]);_,full=run(texts)
 assert full['versions'][:2]==prefix['versions']
 c=full['role_interpretations'][0]
 assert c['status']=='CONFLICTING_CORRECTIONS' and len(c['corrections'])==2
 assert c['referent_ids']==[]
 assert c['proposed_mentions']==[]


def test_public_calibration_reuses_the_same_p2_projection():
 from apps.obsidia_api.brody_user_expression_calibration import calibrate_session_expressions
 rows=[turn('t1','Je parle à Paul.'),turn('t2','à Nadia, pas à Paul')]
 rows=[{k:v for k,v in r.items() if k!='use_status'} for r in rows]
 ctx={r['id']:dict(source_ref='context:'+r['id'],speaker_ids=['alice']) for r in rows}
 p=calibrate_session_expressions(rows,emitter_id='alice',session_id='s',scope_id='scope',communication_contexts=ctx)
 assert p['dialogue_structure']['communication']['role_interpretations']
 assert p['memory_write'] is False and p['execution_authorized'] is False


def test_context_perspectives_are_not_silently_equated():
    rows=[turn('t1','Je parle à Paul.'),turn('t2','à Nadia, pas à Paul')]
    contexts={k:dict(source_ref='context:'+k,speaker_ids=['alice'],perspective_id=v) for k,v in [('t1','view1'),('t2','view2')]}
    assert not organize_communication(rows,{},contexts=contexts)['role_interpretations']


def test_emitter_conflict_blocks_native_interpretation():
    rows=[turn('t1','Je parle à Paul.'),turn('t2','à Nadia, pas à Paul')]
    contexts={k:dict(source_ref='context:'+k,speaker_ids=['alice']) for k in ['t1','t2']}
    contexts['t2']['emitter_ids']=['mallory']
    assert not organize_communication(rows,{},contexts=contexts)['role_interpretations']


def test_complete_nominal_signature_not_just_shared_head():
    _,p=run(['Je parle à un client fidèle.','à un fournisseur, pas à un client distant'])
    assert not p['role_interpretations']


def test_manner_is_not_certified_as_a_recipient():
    _,p=run(['Je parle à voix haute.','à voix basse, pas à voix haute'])
    if not p['role_interpretations']:assert p['uncertainties']
    for c in p['role_interpretations']:
        assert c['role_resolution'] is False and c['role_status']=='GRAMMATICAL_CANDIDATES'
        assert 'UNRESOLVED_OBLIQUE' in c['possible_roles'] and c['referent_ids']==[]


def test_unknown_speaker_is_not_invented_from_the_emitter():
    rows=[turn('t1','Je parle à Paul.'),turn('t2','à Nadia, pas à Paul')]
    p=organize_communication(rows,{})
    assert not p['role_interpretations']
    assert any(c['kind']=='NATIVE_ROLE_SPEAKER_UNRESOLVED' for c in p['uncertainties'])


def test_reflexive_address_can_supply_the_prior_native_act():
    _,p=run(['Je m’adresse à Paul.','à Nadia, pas à Paul'])
    assert p['role_interpretations'][0]['target_scope_ref']=='act:u1'


def test_p2_path_cannot_cross_a_foreign_scope_and_return():
    _,p=run(['Je parle à Paul.','Je comprends.','à Nadia, pas à Paul'],{1:{'scope_id':'foreign'}})
    assert not p['role_interpretations']
