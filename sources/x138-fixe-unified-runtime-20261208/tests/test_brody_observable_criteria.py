"""Prospective criteria are neither selected metrics nor observations."""
import copy,json,os
from pathlib import Path
import pytest
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.review_join_v1 import contextualize_review
from apps.obsidia_api import brody_operational_proposition_adapter as op
from apps.obsidia_api import brody_editorial_composition as editor
from tests.integration_cognition.test_brody_operational_composition import BRIEF as SERVICE
POSITIVE='Rédige une publication LinkedIn expliquant comment une entreprise utilise une ressource pour vérifier le texte sans le supprimer.'

def context(brief,perspective):
    c=copy.deepcopy(contextualize_review(parse_utterance(brief)).to_dict()['snapshot']['context'])
    c.update(source_ref='test:declared-context',perspective_id=perspective)
    return c

def build(brief=POSITIVE,**kw):
    return op.construct_observable_criteria(brief,**kw)

@pytest.mark.parametrize('perspective',['entreprise','client','collaborateur',None])
def test_service_goal_alone_never_invents_a_business_dimension(perspective):
    r=build(SERVICE,context=context(SERVICE,perspective))
    assert r['status']=='HOLD' and r['criteria']==[]
    assert r['reason']=='NO_SOURCE_BOUND_OBSERVABLE_DIMENSION'
    assert r['perspective']['id']==perspective
    assert r['actual_observations']==[] and r['verified_results']==[]
    assert 'satisfaction' not in json.dumps(r).lower()

@pytest.mark.parametrize('perspective',['entreprise','client','collaborateur',None])
def test_source_bound_proposal_without_actual_data_is_possible(perspective):
    c=context(POSITIVE,perspective);r=build(context=c)
    assert r['status']=='PROPOSALS_AVAILABLE',r
    assert r['selected_criteria']==[] and r['actual_observations']==[] and r['verified_results']==[]
    assert r['perspective']['id']==perspective and r['perspective']['status']=='DECLARED_NOT_VERIFIED'
    for p in r['criteria']:
        assert p['status']=='PROPOSED_OBSERVABLE_CRITERION'
        assert p['dimension']['kind']=='SOURCE_CONSTRAINT_COMPLIANCE'
        assert p['dimension']['object_ref']['object']=='le texte'
        assert p['method']['kind']=='PROPOSED_HUMAN_CONSTRAINT_REVIEW'
        assert p['method']['performed'] is False
        assert p['initial_situation']['value'] is None and p['comparison_situation']['value'] is None
        assert p['result_verified'] is False and p['observed_value'] is None
        assert p['goal_success_verified'] is False
        assert p['provenance'] and p['scope']=='LOCAL_CONSTRAINT_ONLY'
    assert op.validate_observable_criteria(POSITIVE,r,context=c)

@pytest.mark.parametrize('mutation',['selected','observation','verified','universal','dimension','provenance','clock','contradiction','human','publication','authority','memory'])
def test_no_stage_promotion_or_forgery(mutation):
    r=build();p=r['criteria'][0]
    if mutation=='selected':p['status']='SELECTED_EVALUATION_CRITERION';r['selected_criteria']=[p['id']]
    elif mutation=='observation':p['observed_value']='success';r['actual_observations']=[{'value':'success'}]
    elif mutation=='verified':p['result_verified']=True;r['verified_results']=[True]
    elif mutation=='universal':p['scope']='GLOBAL_GOAL_SUCCESS'
    elif mutation=='dimension':p['dimension']['object_ref']['object']='invented measurement'
    elif mutation=='provenance':p['provenance']={}
    elif mutation=='clock':p['initial_situation']['value']='yesterday'
    elif mutation=='contradiction':p['expected_constraint']['polarity']='positive'
    elif mutation=='human':r['boundary']['human_review_required']=False
    elif mutation=='publication':r['boundary']['publication_permitted']=True
    elif mutation=='authority':r['boundary']['decision_authority']='OTHER'
    else:r['boundary']['memory_write']=True
    assert not op.validate_observable_criteria(POSITIVE,r)

@pytest.mark.parametrize('field',['frame_sha256','source_ref','perspective_id'])
def test_bad_context_does_not_create_a_proposal(field):
    c=context(POSITIVE,'client');c[field]={'frame_sha256':'0'*64,'source_ref':None,'perspective_id':[]} [field]
    assert build(context=c)['status']=='HOLD'

def test_foreign_frame_and_other_perspective_cannot_reuse_a_criterion():
    c=context(POSITIVE,'client');r=build(context=c)
    assert not op.validate_observable_criteria(SERVICE,r,context=c)
    assert not op.validate_observable_criteria(POSITIVE,r,context=context(POSITIVE,'entreprise'))

@pytest.mark.parametrize('brief',[
 'Rédige une publication LinkedIn expliquant comment une entreprise utilise une ressource pour améliorer le texte sans le supprimer.',
 'Rédige une publication LinkedIn expliquant comment une entreprise utilise une ressource pour vérifier le texte.',
 'Rédige une publication LinkedIn expliquant comment une entreprise utilise une ressource pour vérifier un texte sans supprimer un autre texte.',
 'Rédige une publication LinkedIn expliquant comment une entreprise utilise une ressource pour vérifier le texte avec prudence sans le supprimer.',
])
def test_undefined_or_unbound_dimension_stays_hold(brief):
    r=build(brief);assert r['status']=='HOLD' and not r['criteria']

@pytest.mark.parametrize('gate',['HOLD','BLOCK'])
def test_governance_cannot_be_replaced_by_criterion(gate):
    r=build(gate_snapshot={'gate_verdict':gate,'decision_authority':'KX108_ONLY','fail_closed_hold':True})
    assert r['status']=='HOLD' and not r['criteria']

@pytest.mark.parametrize('version',['V1','V2'])
def test_autonomous_service_retains_hold_and_inspection_keeps_native_baseline(version):
    from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
    r=run_brody_real_response_pipeline(SERVICE,editorial_version=version,require_operational=True)
    assert r['editorial_route_status']=='HOLD'
    p=r['editorial_composition_snapshot']['contextual_operational_plan']
    assert p['evaluation_criteria']['status']=='HOLD' and p['criteria']==[]
    assert 'MISSING_OBSERVABLE_CRITERION' in p['missing_information']
    s=editor.compose_native_editorial(POSITIVE,version=version,require_operational=True)
    assert s['status']=='DRAFT_AVAILABLE'
    assert s['contextual_operational_plan']['evaluation_criteria']['status']=='PROPOSALS_AVAILABLE'
    assert editor.validate_native_editorial_artifact(s,brief=POSITIVE,require_operational=True)
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    (a/('AUTONOMOUS_SERVICE_'+version+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
    (a/('INSPECTION_'+version+'.json')).write_text(json.dumps(s,ensure_ascii=False,indent=2),encoding='utf-8')


def test_independent_contextual_alternative_is_kept_not_resolved():
    r=build();snap=r['source_context']['payload']['snapshot']
    assert r['status']=='PROPOSALS_AVAILABLE'
    assert snap['local_meaning_closed'] is False and snap['interpretations']
    assert snap['local_selections']==[]
    assert 'CONTEXTUAL_ALTERNATIVES_OPEN' in r['uncertainties']
    assert r['criteria'][0]['method']['binding']['kind']=='SENS_RESOLVED_INTRA'


def test_compatible_local_checks_in_distinct_perspectives_are_not_voted_or_selected():
    a=build(context=context(POSITIVE,'entreprise'))
    b=build(context=context(POSITIVE,'client'))
    assert a['criteria'][0]['dimension']==b['criteria'][0]['dimension']
    assert a['criteria'][0]['expected_constraint']==b['criteria'][0]['expected_constraint']
    assert a['criteria'][0]['id']!=b['criteria'][0]['id']
    assert a['perspective']!=b['perspective']
    assert a['selected_criteria']==b['selected_criteria']==[]


def test_real_source_contradiction_cannot_become_a_criterion():
    brief=POSITIVE.replace('sans le supprimer','sans le supprimer et supprime le texte')
    assert parse_utterance(brief).contradictions
    r=build(brief)
    assert r['status']=='HOLD' and not r['criteria']
    assert r['reason']=='SOURCE_MEANING_NOT_ADMISSIBLE'


def test_coordinated_constraint_without_unique_binding_is_not_filled_in():
    r=build(POSITIVE.replace('sans le supprimer','sans le supprimer ni le modifier'))
    assert r['status']=='HOLD' and not r['criteria']


def test_forged_content_with_recalculated_identity_is_still_rejected():
    from apps.obsidia_api.brody_editorial_composition import digest
    r=build();p=r['criteria'][0];p['dimension']['object_ref']['object']='gain mesuré'
    p['id']='criterion:'+digest(p)[:20]
    assert not op.validate_observable_criteria(POSITIVE,r)


@pytest.mark.parametrize('mutation',['false_integer','true_integer','tuple','set','nan','infinity','non_string_key'])
def test_canonical_types_are_required_not_python_coercion(mutation):
    r=build()
    if mutation=='false_integer':r['boundary']['memory_write']=0
    elif mutation=='true_integer':r['boundary']['human_review_required']=1
    elif mutation=='tuple':r['criteria']=tuple(r['criteria'])
    elif mutation=='set':r['uncertainties']=set(r['uncertainties'])
    elif mutation=='nan':r['criteria'][0]['observed_value']=float('nan')
    elif mutation=='infinity':r['criteria'][0]['observed_value']=float('inf')
    else:r['boundary'][1]=False
    assert not op.validate_observable_criteria(POSITIVE,r)
