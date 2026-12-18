"""A bounded requested-question contract never grants knowledge or observations."""
import copy,json,os
from pathlib import Path
from dataclasses import replace
import pytest
from app.semantic.lattice.french_grammar import parse_utterance, requested_explanation_question_binding
from app.semantic.lattice.semantic_closure import semantic_closure
from app.semantic.lattice.event_index import build_frame_event_index
from app.semantic.lattice import complement_commitment as cc
from apps.obsidia_api import brody_editorial_composition as editor
from tests.integration_cognition.test_brody_operational_composition import BRIEF as SERVICE

INSPECTION='Rédige une publication LinkedIn expliquant comment une entreprise utilise une ressource pour vérifier le texte sans le supprimer.'

@pytest.mark.parametrize('text',[SERVICE,INSPECTION,
 'Écris un article expliquant comment Paul lance le test.',
 'Rédige un article expliquant comment Paul a lancé P.',
])
def test_requested_procedural_question_is_structured_not_asserted(text):
    f=parse_utterance(text)
    assert not any('unresolved_complement_governance' in b for b in f.closure_blockers),f.closure_blockers
    assert semantic_closure(f).closed
    edges=[r for r in f.relations if r.evidence=='requested_explanation_question']
    assert edges
    from app.semantic.lattice.occurrence_projection import occurrence_projection
    projection=occurrence_projection(f)
    for edge in edges:
        unit=next(u for u in f.units if u.id==edge.target)
        derivation,_=projection.claim(unit)
        assert derivation.claim.value=='NO_ASSERTION'
        assert 'REQUESTED_EXPLANATION/' in str(derivation.derivation.provenance)

def test_new_profile_is_distinct_not_generic_explain_or_knows():
    p=cc.profile_for('REQUESTED_EXPLANATION',cc.ConstructionType.INTERROGATIVE_COMPLEMENT)
    assert p is not None and p.base_commitment==cc.ComplementCommitment.QUESTIONED
    assert p.perspective_kind.value=='PRESENTS_QUESTION'
    assert cc.profile_for('EXPLAIN',cc.ConstructionType.INTERROGATIVE_COMPLEMENT) is None
    assert cc.profile_for('REQUESTED_EXPLANATION',cc.ConstructionType.QUE_PROPOSITION) is None

@pytest.mark.parametrize('operators',[
 {cc.ProjectionOperator.FUTURE},{cc.ProjectionOperator.MODAL},{cc.ProjectionOperator.CONDITION},
 {cc.ProjectionOperator.QUESTION,cc.ProjectionOperator.CONDITION}])
def test_unspecified_operator_cells_remain_open(operators):
    p=cc.profile_for('REQUESTED_EXPLANATION',cc.ConstructionType.INTERROGATIVE_COMPLEMENT)
    assert p is not None
    assert cc.resolve_commitment(p,operators).commitment==cc.ComplementCommitment.UNRESOLVED

@pytest.mark.parametrize('text',[
 'Paul explique comment Paul a lancé P.',
 'Paul explique que Marie lance le test.',
 'Dis-moi comment Paul lance le test.',
 'Rédige une publication LinkedIn détaillant comment une entreprise utilise une ressource.',
 'Rédige une publication LinkedIn. Paul explique comment Paul a lancé P.',
 'Rédige un texte expliquant pourquoi Paul lance le test.',
])
def test_noncovered_governors_or_narration_keep_governance_hold(text):
    f=parse_utterance(text)
    assert not any(r.evidence=='requested_explanation_question' for r in f.relations)
    assert not semantic_closure(f).closed

def test_binding_requires_real_source_not_declared_fields():
    f=parse_utterance(SERVICE);gov=next(u for u in f.units if u.predicate=='EXPLAIN')
    assert requested_explanation_question_binding(f.raw,f.units,gov)
    assert requested_explanation_question_binding('x'*len(f.raw),f.units,gov) is None
    assert requested_explanation_question_binding(f.raw,f.units,replace(gov,span=(0,1))) is None

@pytest.mark.parametrize('mutation',['write_negative','write_modal','write_future','write_conditional',
 'multiple_objects','explain_finite','explain_negative','subject_mismatch','foreign_span'])
def test_unsupported_context_cannot_rebind(mutation):
    f=parse_utterance(SERVICE);units=list(f.units)
    w=next(i for i,u in enumerate(units) if u.predicate=='WRITE')
    g=next(i for i,u in enumerate(units) if u.predicate=='EXPLAIN')
    if mutation=='write_negative':units[w]=replace(units[w],polarity='negative')
    elif mutation=='write_modal':units[w]=replace(units[w],modality='ABILITY')
    elif mutation=='write_future':units[w]=replace(units[w],tense_aspect='FUTURE')
    elif mutation=='write_conditional':units[w]=replace(units[w],role='CONDITIONAL')
    elif mutation=='multiple_objects':units[w]=replace(units[w],objects=units[w].objects*2)
    elif mutation=='explain_finite':units[g]=replace(units[g],verb_form='FINITE')
    elif mutation=='explain_negative':units[g]=replace(units[g],polarity='negative')
    elif mutation=='subject_mismatch':units[g]=replace(units[g],subject='another narrator')
    else:units[g]=replace(units[g],span=(units[g].span[0]+1,units[g].span[1]))
    assert requested_explanation_question_binding(f.raw,units,units[g]) is None

def test_forged_edge_does_not_create_a_profile():
    f=parse_utterance('Paul explique comment Paul a lancé P.')
    edges=tuple(replace(r,evidence='requested_explanation_question') if r.kind=='EMBEDS' else r for r in f.relations)
    f=replace(f,relations=edges)
    events={e.predicate_ref:e for e in build_frame_event_index(f).events()}
    child=next(u for u in f.units if u.lemma=='lancer')
    assert events[child.id].occurrence_claim.value=='UNRESOLVED'

@pytest.mark.parametrize('version',['V1','V2'])
def test_unknown_perspective_stays_unknown_and_service_criterion_stays_vague(version):
    r=editor.compose_native_editorial(SERVICE,version=version,require_operational=True)
    assert r['status']=='HOLD' and r['draft'] is None
    p=r['contextual_operational_plan']
    assert 'SOURCE_MEANING_UNRESOLVED' not in p['missing_information']
    assert 'MISSING_OBSERVABLE_CRITERION' in p['missing_information']
    assert set(p['source_context']['snapshot']['participants'].values())=={None}
    assert p['source_context']['snapshot']['intention'] is None
    assert p['criterion_policy']['observation_required_before_proposal'] is False
    assert not p['criteria']
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    (a/('SERVICE_'+version+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')

@pytest.mark.parametrize('version',['V1','V2'])
def test_explicitly_sourced_criterion_is_proposed_without_real_observation(version):
    r=editor.compose_native_editorial(INSPECTION,version=version,require_operational=True)
    assert r['status']=='DRAFT_AVAILABLE',r['hold_reasons']
    p=r['contextual_operational_plan'];assert p['criteria']
    assert all(c['status']=='PROPOSED_OBSERVATION' and c['observed_value'] is None and c['result_verified'] is False for c in p['criteria'])
    assert p['observations_performed'] is False and p['goal_success_verified'] is False
    assert editor.validate_native_editorial_artifact(r,brief=INSPECTION,require_operational=True)
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    (a/('INSPECTION_'+version+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')

@pytest.mark.parametrize('mutation',['observed','verified','provenance','contradiction'])
def test_unobserved_or_forged_result_is_not_admitted(mutation):
    r=editor.compose_native_editorial(INSPECTION,require_operational=True)
    assert r['status']=='DRAFT_AVAILABLE',r['hold_reasons']
    r=copy.deepcopy(r)
    if mutation=='observed':r['contextual_operational_plan']['criteria'][0]['observed_value']='CONFORME'
    elif mutation=='verified':r['contextual_operational_plan']['criteria'][0]['result_verified']=True
    elif mutation=='provenance':r['provenance']={}
    else:r['contextual_operational_plan']['constraints']=[]
    assert not editor.validate_native_editorial_artifact(r,brief=INSPECTION,require_operational=True)

@pytest.mark.parametrize('gate',['HOLD','BLOCK'])
def test_question_contract_cannot_override_governance(gate):
    r=editor.compose_native_editorial(INSPECTION,require_operational=True,
        gate_snapshot={'gate_verdict':gate,'fail_closed_hold':True,'decision_authority':'KX108_ONLY'})
    assert r['status']=='HOLD' and r['draft'] is None


def test_physical_object_cannot_be_treated_as_requested_text():
    f=parse_utterance('Rédige une machine expliquant comment Paul a lancé P.')
    assert not any(r.evidence=='requested_explanation_question' for r in f.relations)
    assert not semantic_closure(f).closed


def test_unrepresented_source_between_request_and_object_rejects_binding():
    f=parse_utterance(SERVICE)
    w=next(u for u in f.units if u.predicate=='WRITE')
    gov=next(u for u in f.units if u.predicate=='EXPLAIN')
    # Preserve all offsets; raw marker contradicts the claimed positive request.
    raw=f.raw[:w.span[1]]+'X'+f.raw[w.span[1]+1:]
    assert requested_explanation_question_binding(raw,f.units,gov) is None


@pytest.mark.parametrize('version',['V1','V2'])
def test_full_autonomous_service_path_preserves_criterion_hold(version):
    from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
    r=run_brody_real_response_pipeline(SERVICE,editorial_version=version,require_operational=True)
    assert r['editorial_route_status']=='HOLD'
    snapshot=r['editorial_composition_snapshot']
    assert snapshot['draft'] is None
    plan=snapshot['contextual_operational_plan']
    assert plan['missing_information']==['MISSING_OBSERVABLE_CRITERION']
    assert plan['actions'] and not plan['criteria']
    assert plan['memory_status']=='MEMORY_WRITE_HOLD'
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    (a/('AUTONOMOUS_SERVICE_'+version+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
