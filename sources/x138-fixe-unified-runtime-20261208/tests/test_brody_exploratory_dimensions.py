"""Exploration asks sourced questions; it never admits a measurable criterion."""
import copy,json,os
from pathlib import Path
import pytest
from apps.obsidia_api import brody_operational_proposition_adapter as op
from apps.obsidia_api import brody_editorial_composition as editor
from tests.test_brody_observable_criteria import context,POSITIVE
from tests.integration_cognition.test_brody_operational_composition import BRIEF as SERVICE

TEXT=POSITIVE
MACHINE='Rédige une publication LinkedIn : une entreprise utilise une machine pour vérifier le moteur sans le modifier.'

@pytest.mark.parametrize('brief',[SERVICE,TEXT,MACHINE])
def test_open_briefs_have_sourced_axes_not_metrics(brief):
    r=op.explore_observable_dimensions(brief)
    assert r['status']=='EXPLORATORY_AXES_AVAILABLE',r
    assert len(r['dimensions'])>=2
    assert r['proposed_criteria']==r['selected_criteria']==r['actual_observations']==r['verified_results']==[]
    for p in r['dimensions']:
        assert p['status']=='EXPLORATORY_OBSERVABLE_DIMENSION'
        assert p['epistemic_status']=='HYPOTHETICAL_NOT_VERIFIED'
        assert p['observability_status']=='NOT_ESTABLISHED'
        assert p['observable_property'] is None and p['method'] is None
        assert p['source_relation']['unit_id'] and p['source_object']['source_span']
        assert p['justification']['kind'] in {'SOURCE_GOAL','SOURCE_NEGATIVE_CONSTRAINT'}
        assert p['unknowns'] and p['provenance']
    assert op.validate_exploratory_dimensions(brief,r)

@pytest.mark.parametrize('perspective',['entreprise','client','collaborateur',None])
def test_declared_perspectives_do_not_invent_different_measurements(perspective):
    c=context(SERVICE,perspective);r=op.explore_observable_dimensions(SERVICE,context=c)
    assert r['status']=='EXPLORATORY_AXES_AVAILABLE'
    assert r['perspective']['id']==perspective
    assert r['selected_criteria']==[]
    assert r['criterion_assessment']['status']=='HOLD'
    assert r['criterion_assessment']['reason']=='NO_SOURCE_BOUND_OBSERVABLE_DIMENSION'
    assert all(p['perspective']==r['perspective'] for p in r['dimensions'])
    assert not op.validate_exploratory_dimensions(SERVICE,r,context=context(SERVICE,'foreign-perspective'))

def test_source_negative_polarity_and_unknown_perspective_are_preserved():
    r=op.explore_observable_dimensions(SERVICE)
    p=next(p for p in r['dimensions'] if p['justification']['kind']=='SOURCE_NEGATIVE_CONSTRAINT')
    assert p['source_relation']['polarity']=='negative'
    assert p['source_relation']['lemma']=='perdre'
    assert p['source_object']['head']=='contact humain'
    assert r['perspective']['id'] is None
    assert 'PERSPECTIVE_UNSPECIFIED' in r['uncertainties']

@pytest.mark.parametrize('mutation',['measurable','criterion','selected','observation','result','polarity','scope','source','provenance','publication','human','bool_type','nan'])
def test_no_promotion_or_forgery(mutation):
    r=op.explore_observable_dimensions(SERVICE);p=r['dimensions'][0]
    if mutation=='measurable':p['observability_status']='ESTABLISHED';p['observable_property']='satisfaction'
    elif mutation=='criterion':p['status']='PROPOSED_OBSERVABLE_CRITERION'
    elif mutation=='selected':r['selected_criteria']=[p['id']]
    elif mutation=='observation':r['actual_observations']=[1]
    elif mutation=='result':r['verified_results']=[True]
    elif mutation=='polarity':p['source_relation']['polarity']='negative'
    elif mutation=='scope':p['scope']='UNIVERSAL'
    elif mutation=='source':p['source_object']['head']='invented'
    elif mutation=='provenance':p['provenance']={}
    elif mutation=='publication':r['boundary']['publication_permitted']=True
    elif mutation=='human':r['boundary']['human_review_required']=False
    elif mutation=='bool_type':r['boundary']['memory_write']=0
    else:p['observable_property']=float('nan')
    assert not op.validate_exploratory_dimensions(SERVICE,r)

@pytest.mark.parametrize('brief',[
 TEXT.replace('sans le supprimer','sans le supprimer et supprime le texte'),
 TEXT.replace('une ressource','du zxqvortex'),
 'Rédige une publication LinkedIn pour améliorer.',
])
def test_real_contradiction_or_undefined_necessary_content_holds(brief):
    assert op.explore_observable_dimensions(brief)['status']=='HOLD'

@pytest.mark.parametrize('gate',['HOLD','BLOCK'])
def test_upstream_refusal_stops_exploration_and_realization(gate):
    g={'gate_verdict':gate,'decision_authority':'KX108_ONLY','fail_closed_hold':True}
    assert op.explore_observable_dimensions(SERVICE,gate_snapshot=g)['status']=='HOLD'
    assert editor.compose_native_observable_exploration(SERVICE,gate_snapshot=g)['status']=='HOLD'

@pytest.mark.parametrize('version',['V1','V2'])
def test_native_consultative_projection_is_not_post_or_operational_admission(version):
    r=editor.compose_native_observable_exploration(SERVICE,version=version)
    assert r['status']=='CONSULTATIVE_EXPLORATION_AVAILABLE',r.get('hold_reasons')
    assert r['schema']=='BRODY_NATIVE_OBSERVABLE_EXPLORATION_V1'
    assert r['author']=='BRODY' and r['model_calls']==0
    assert r['human_review_required'] is True and r['publication_permitted'] is False
    assert r['operational_plan']['missing_information']==['MISSING_OBSERVABLE_CRITERION']
    assert r['operational_plan']['criteria']==[]
    assert '<POST>' not in r['text'] and r.get('draft') is None
    assert 'ne pas perdre' in r['text']
    assert r['sentences'] and all(s['provenance'] and s['relation'] and s['author']=='BRODY' for s in r['sentences'])
    assert editor.validate_native_observable_exploration(SERVICE,r)
    assert not editor.validate_native_editorial_artifact(r,brief=SERVICE)
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    (a/('SERVICE_'+version+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
    bad=copy.deepcopy(r);bad['sentences'][0]['text']='Qwen ghostwriting';bad['text']='Qwen ghostwriting'
    assert not editor.validate_native_observable_exploration(SERVICE,bad)

@pytest.mark.parametrize('brief',[TEXT,MACHINE])
@pytest.mark.parametrize('version',['V1','V2'])
def test_contrastive_native_outputs_remain_bounded(brief,version):
    r=editor.compose_native_observable_exploration(brief,version=version)
    assert r['status']=='CONSULTATIVE_EXPLORATION_AVAILABLE',r.get('hold_reasons')
    assert editor.validate_native_observable_exploration(brief,r)
    assert not r['exploration']['verified_results']

def test_external_prose_cannot_supply_an_axis():
    r=op.explore_observable_dimensions(SERVICE)
    assert not any(word in json.dumps(r,ensure_ascii=False).casefold() for word in ['satisfaction','délai de traitement','coût'])
    assert not op.validate_exploratory_dimensions(TEXT,r)


@pytest.mark.parametrize('field',['canonical_write','allowed_to_act','emits_act'])
def test_qualification_authority_inconsistency_stays_hold(monkeypatch,field):
    from periphery.language import unknown_qualifier
    original=unknown_qualifier.qualify_unknowns
    def changed(**kwargs):
        r=original(**kwargs);r[field]=True;return r
    monkeypatch.setattr(unknown_qualifier,'qualify_unknowns',changed)
    r=op.explore_observable_dimensions(SERVICE)
    assert r['status']=='HOLD' and r['dimensions']==[]


def test_unavailable_lexical_source_stays_hold(monkeypatch):
    from periphery.language import lexical_calibrator
    monkeypatch.setattr(lexical_calibrator,'calibrate_lexical_knownness',lambda *a,**k:{'status':'SOURCE_UNAVAILABLE','unknowns':[],'known_concept_ids':[]})
    assert op.explore_observable_dimensions(SERVICE)['status']=='HOLD'


def test_base_c273_refusal_cannot_be_replaced_by_exploration(monkeypatch):
    original=editor.compose_native_editorial
    def refused(*args,**kwargs):
        r=original(*args,**kwargs);r['status']='HOLD';r['hold_reasons'].append('ESSENTIAL_UNRESOLVED_DEPENDENCY');return r
    monkeypatch.setattr(editor,'compose_native_editorial',refused)
    r=editor.compose_native_observable_exploration(SERVICE)
    assert r['status']=='HOLD' and r['text']==''
    assert 'ESSENTIAL_UNRESOLVED_DEPENDENCY' in r['hold_reasons']


def test_json_roundtrip_is_valid_but_incoming_python_tuple_is_not():
    r=editor.compose_native_observable_exploration(SERVICE)
    assert editor.validate_native_observable_exploration(SERVICE,json.loads(json.dumps(r)))
    bad=copy.deepcopy(r);bad['exploration']['selected_criteria']=()
    assert not editor.validate_native_observable_exploration(SERVICE,bad)


def test_interrogative_subject_is_prepared_before_native_realization():
    r=editor.compose_native_observable_exploration(SERVICE,version='V2')
    assert r['text'].startswith("Est-ce qu'une vérification")
    s=r['sentences'][0]
    assert s['relation']['subject']=='une vérification'
    assert s['text']==s['realization']['text']


RAW_SERVICE="Comment une petite entreprise peut utiliser l'IA pour améliorer son service client sans perdre le contact humain ?"

@pytest.mark.parametrize('version',['V1','V2'])
def test_exact_question_has_no_fabricated_editorial_intent_or_plan(version):
    from apps.obsidia_api.brody_editorial_composition import digest
    r=editor.compose_native_observable_exploration(RAW_SERVICE,version=version)
    assert r['status']=='CONSULTATIVE_EXPLORATION_AVAILABLE',r['hold_reasons']
    assert r['provenance']['brief_sha256']==digest(RAW_SERVICE)
    assert r['base_guard']['kind']=='PURE_CONSULTATIVE_CANONICAL_GUARD'
    assert r['exploration']['source_scope']=='PURE_CONSULTATIVE_QUESTION'
    assert r['operational_plan_status']=='HOLD' and r['operational_plan']['intent'] is None
    assert r['operational_plan']['criteria']==[]
    assert editor.compose_native_editorial(RAW_SERVICE,version=version)['status']=='HOLD'
    assert editor.validate_native_observable_exploration(RAW_SERVICE,r)
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    (a/('RAW_SERVICE_'+version+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')


def test_unknown_required_by_raw_question_c273_stays_hold(monkeypatch):
    from apps.obsidia_api import brody_pre_reasoning_adapter as pre
    original=pre.build_brody_pre_reasoning_snapshot
    def unresolved(**kwargs):
        r=original(**kwargs);r['unknowns']=['service'];return r
    monkeypatch.setattr(pre,'build_brody_pre_reasoning_snapshot',unresolved)
    r=editor.compose_native_observable_exploration(RAW_SERVICE)
    assert r['status']=='HOLD' and r['text']==''
    assert 'PRE_REASONING_UNRESOLVED_DEPENDENCY' in r['hold_reasons']


def test_canonical_router_hold_on_raw_question_is_never_overridden(monkeypatch):
    from scripts import obsidia_gateway_route_decision_v0 as route
    original=route.build_route_decision
    def refused(**kwargs):
        r=original(**kwargs);r['gate_verdict']='HOLD';r['fail_closed_hold']=True;return r
    monkeypatch.setattr(route,'build_route_decision',refused)
    r=editor.compose_native_observable_exploration(RAW_SERVICE)
    assert r['status']=='HOLD' and r['text']==''
    assert 'CANONICAL_ROUTER_REFUSAL' in r['hold_reasons']


@pytest.mark.parametrize('mutation',['resolve_mode','resolution_required','assertion_policy','readiness',
    'calibration_source','calibration_status','authority','contradiction'])
def test_raw_guard_requires_full_canonical_directive(monkeypatch,mutation):
    from apps.obsidia_api import brody_pre_reasoning_adapter as pre
    original=pre.build_brody_pre_reasoning_snapshot
    def changed(**kwargs):
        r=original(**kwargs);d=r['reasoning_directive'];c=r['pre_reasoning_calibration']
        if mutation=='resolve_mode':d['reasoning_mode']='RESOLVE_BEFORE_ASSERT'
        elif mutation=='resolution_required':d['resolution_required']=True
        elif mutation=='assertion_policy':d['assertion_policy']='ALLOW_EVERYTHING'
        elif mutation=='readiness':d['reasoning_readiness']='READY_WITH_UNCERTAINTY'
        elif mutation=='calibration_source':c['lexical_source_status']='SOURCE_UNAVAILABLE'
        elif mutation=='calibration_status':c['status']='UNKNOWN'
        elif mutation=='authority':r['allowed_to_act']=True
        else:d['contradictions']=['SOURCE_CONFLICT']
        return r
    monkeypatch.setattr(pre,'build_brody_pre_reasoning_snapshot',changed)
    r=editor.compose_native_observable_exploration(RAW_SERVICE)
    assert r['status']=='HOLD' and r['text']=='' and r['sentences']==[]


@pytest.mark.parametrize('brief',[
 'Paul demande comment une petite entreprise peut utiliser l’IA pour améliorer son service client sans perdre le contact humain ?',
 'Utilise une ressource pour vérifier le texte sans le supprimer.',
 'Comment une petite entreprise ne peut pas utiliser l’IA pour améliorer son service client sans perdre le contact humain ?',
])
def test_raw_mode_never_invents_a_question_from_report_imperative_or_negative_main(brief):
    r=op.explore_observable_dimensions(brief)
    assert r['status']=='HOLD'


def test_c275_controls_the_new_raw_consultative_text(monkeypatch):
    from periphery.language import pre_response_calibrator as c275
    original=c275.calibrate_pre_response
    def refused(**kwargs):
        r=original(**kwargs);r['calibration_required']=True;return r
    monkeypatch.setattr(c275,'calibrate_pre_response',refused)
    r=editor.compose_native_observable_exploration(RAW_SERVICE)
    assert r['status']=='HOLD' and r['text']==''
    assert 'C275_REQUIRES_CALIBRATION' in r['hold_reasons']


@pytest.mark.parametrize('brief',[
 'Comment une entreprise peut utiliser une ressource pour vérifier le texte sans le supprimer ?',
 'Comment une entreprise peut utiliser une machine pour vérifier le moteur sans le modifier ?',
])
@pytest.mark.parametrize('version',['V1','V2'])
def test_raw_contrastive_domains_share_the_source_question_contract(brief,version):
    r=editor.compose_native_observable_exploration(brief,version=version)
    assert r['status']=='CONSULTATIVE_EXPLORATION_AVAILABLE',r['hold_reasons']
    assert r['exploration']['source_scope']=='PURE_CONSULTATIVE_QUESTION'
    assert r['operational_plan_status']=='HOLD'
    assert editor.validate_native_observable_exploration(brief,r)


@pytest.mark.parametrize('extra',[' Paul ne supprime pas le texte.',' Paul vérifie le texte.'])
def test_raw_question_cannot_absorb_an_independent_assertion(extra):
    r=op.explore_observable_dimensions(RAW_SERVICE+extra)
    assert r['status']=='HOLD' and r['dimensions']==[]
