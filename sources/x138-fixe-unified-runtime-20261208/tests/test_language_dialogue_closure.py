"""Source-bound P2 interpretation overlays; no semantic or memory promotion."""
from copy import deepcopy
import pytest

from apps.obsidia_api.brody_user_expression_calibration import (
    calibrate_session_expressions, validate_session_calibration,
)

SCOPE=dict(emitter_id='closure-speaker',session_id='closure-session',scope_id='closure-scope')


def turn(text,key,**updates):
    row=dict(id=key,text=text,**SCOPE,perspective_id=None,role='user',
             source_ref='synthetic:p2-closure:'+key,declarations=[])
    row.update(updates)
    return row


def run(texts,**kwargs):
    turns=[turn(text,'t'+str(i+1)) for i,text in enumerate(texts)]
    return turns,calibrate_session_expressions(turns,**SCOPE,**kwargs)


def selected(packet):
    return [x for x in packet['dialogue_structure']['reference_interpretations']
            if x['status']=='SOURCE_BOUND_REFERENCE_INTERPRETATION']


@pytest.mark.parametrize('first,second,third,expected',[
    ('Le client attend une réponse.','Elle doit être plus claire.',
     'Je parle de la réponse, pas du client.','réponse'),
    ('Le directeur a parlé au responsable.','Il doit répondre demain.',
     'Je parle du responsable, pas du directeur.','responsable'),
    ('La technicienne consulte une notice.','Elle reste disponible.',
     'Je parle de la notice, pas de la technicienne.','notice'),
])
def test_explicit_clarification_adds_usable_interpretation_without_rewriting(first,second,third,expected):
    turns,packet=run([first,second,third])
    d=packet['dialogue_structure'];by_id={m['id']:m for m in d['mentions']}
    assert selected(packet)
    assert any(by_id[x['selected_ref']]['head']==expected for x in selected(packet))
    assert all(x['selected_ref'] is None for x in d['reference_candidates'])
    assert packet['original_expressions']==[first,second,third]
    for x in selected(packet):
        assert x['source_turn']=='t3' and x['clarification_refs'] and x['revisions']
        assert x['semantic_resolution'] is False and x['verified_fact'] is False
        assert x['provenance']['session_id']==SCOPE['session_id']
        assert x['provenance']['raw_sha256'] and x['provenance']['frame_sha256']
        assert x['scope']=='SUPPLIED_SESSION_ONLY'
        assert x['original_reference_unchanged'] is True
    assert validate_session_calibration(turns,packet,**SCOPE)


DIRECTOR=['Le directeur a parlé au responsable.','Il doit répondre demain.']


def test_reference_ambiguity_is_preserved_before_clarification():
    _,packet=run(DIRECTOR)
    d=packet['dialogue_structure'];by_id={m['id']:m for m in d['mentions']}
    overlays=d['reference_interpretations']
    assert overlays
    assert all(x['selected_ref'] is None and not x['revisions'] for x in overlays)
    assert any({'directeur','responsable'}<={by_id[i]['head'] for i in x['candidate_refs']} for x in overlays)


def test_each_prefix_keeps_its_own_interpretation_version():
    prefix_turns,prefix=run(DIRECTOR)
    before=deepcopy(prefix)
    _,full=run(DIRECTOR+['Je parle du responsable, pas du directeur.'])
    a=prefix['dialogue_structure'];b=full['dialogue_structure']
    assert prefix==before
    assert b['versions'][:2]==a['versions']
    assert all(x['selected_ref'] is None for x in b['versions'][1]['reference_interpretations'])
    assert any(x['selected_ref'] is not None for x in b['versions'][2]['reference_interpretations'])
    assert full['turns'][:2]==prefix['turns']


def test_competing_clarifications_remain_conflicting_not_last_write_wins():
    _,packet=run(DIRECTOR+['Je parle du responsable, pas du directeur.',
                         'Je parle du directeur, pas du responsable.'])
    overlays=packet['dialogue_structure']['reference_interpretations']
    conflicts=[x for x in overlays if x['status']=='CONFLICTING_CLARIFICATIONS']
    assert conflicts
    assert all(x['selected_ref'] is None and len(x['revisions'])==2 for x in conflicts)
    assert all(x['semantic_resolution'] is False for x in conflicts)


def test_repeated_same_clarification_keeps_two_sources_without_conflict():
    statement='Je parle du responsable, pas du directeur.'
    _,packet=run(DIRECTOR+[statement,statement])
    assert selected(packet)
    assert any(len(x['revisions'])==2 for x in selected(packet))
    assert not any(x['status']=='CONFLICTING_CLARIFICATIONS'
                   for x in packet['dialogue_structure']['reference_interpretations'])


def test_unestablished_synonym_does_not_match_an_antecedent():
    _,packet=run(DIRECTOR+['Je parle du chef, pas du directeur.'])
    assert not selected(packet)
    assert all(x['selected_ref'] is None for x in packet['dialogue_structure']['reference_interpretations'])


@pytest.mark.parametrize('field,value',[
    ('emitter_id','other-speaker'),('session_id','other-session'),
    ('scope_id','other-scope'),('perspective_id','other-perspective'),
    ('role','assistant'),
])
def test_clarification_from_other_scope_or_role_cannot_reinterpret(field,value):
    turns=[turn(t,'t'+str(i+1)) for i,t in enumerate(DIRECTOR)]
    turns.append(turn('Je parle du responsable, pas du directeur.','t3',**{field:value}))
    packet=calibrate_session_expressions(turns,**SCOPE)
    assert not selected(packet)
    assert all(x['selected_ref'] is None for x in packet['dialogue_structure']['reference_interpretations'])


def test_past_and_present_are_not_automatically_a_contradiction():
    _,packet=run(['Le client comprend la réponse.','Le client ne comprenait pas la réponse.'])
    assert not any(x['kind']=='CONTRADICTION_CANDIDATE' for x in packet['dialogue_structure']['relations'])


def test_present_opposite_assertions_keep_candidate_without_world_verdict():
    _,packet=run(['Le client comprend la réponse.','Le client ne comprend pas la réponse.'])
    conflicts=[x for x in packet['dialogue_structure']['relations'] if x['kind']=='CONTRADICTION_CANDIDATE']
    assert conflicts and all(x['verified_fact'] is False for x in conflicts)


def test_overlay_never_changes_governance_or_semantic_status():
    _,prefix=run(DIRECTOR)
    _,packet=run(DIRECTOR+['Je parle du responsable, pas du directeur.'])
    assert packet['status']=='SESSION_CALIBRATION_PARTIAL'
    assert packet['multiturn_understanding']=='HOLD'
    assert packet['pending_dependencies'][:len(prefix['pending_dependencies'])]==prefix['pending_dependencies']
    assert packet['operational_plan_status']=='HOLD'
    assert packet['memory_write'] is False and packet['canonical_write'] is False
    assert packet['publication_permitted'] is False and packet['human_review_required'] is True
    assert packet['decision_authority']=='KX108_ONLY'


def test_turn_references_locate_original_expression_and_structure():
    _,packet=run(DIRECTOR)
    for index,row in enumerate(packet['dialogue_structure']['turns']):
        assert row['original_expression_ref']==f'turns/{index}/text'
        assert row['analysis_ref']==f'turns/{index}/analysis'
        assert row['structural_analysis_ref']==f'turns/{index}/analysis/structural_analysis'
        assert packet['turns'][index]['text']==DIRECTOR[index]
        assert packet['turns'][index]['analysis']['structural_analysis']


def test_forged_overlay_choice_is_rejected_by_canonical_recomputation():
    turns,packet=run(DIRECTOR+['Je parle du responsable, pas du directeur.'])
    assert validate_session_calibration(turns,packet,**SCOPE)
    changed=deepcopy(packet)
    changed['dialogue_structure']['reference_interpretations'][0]['selected_ref']='forged:mention'
    assert not validate_session_calibration(turns,changed,**SCOPE)


def test_closed_session_retains_sources_without_active_overlay():
    _,packet=run(DIRECTOR+['Je parle du responsable, pas du directeur.'],closed=True)
    assert packet['dialogue_structure']['status']=='SESSION_CLOSED'
    assert packet['dialogue_structure']['reference_interpretations']==[]
    assert len(packet['original_expressions'])==3
