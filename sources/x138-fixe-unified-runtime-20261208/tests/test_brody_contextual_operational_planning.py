"""Autonomous assembly from real SENS/B6, never the explicit five-step fixture."""
import copy,json,os
from pathlib import Path
import pytest
from apps.obsidia_api import brody_editorial_composition as editor
from apps.obsidia_api import brody_operational_proposition_adapter as operational
from app.semantic.lattice.french_grammar import parse_utterance,project_editorial_brief
from tests.integration_cognition.test_brody_operational_composition import BRIEF as SERVICE

INITIAL_OPEN='Rédige une publication LinkedIn expliquant comment une entreprise utilise une ressource pour vérifier le texte sans le supprimer.'
POSITIVE='Rédige une publication LinkedIn : une entreprise utilise une ressource pour vérifier le texte sans le supprimer.'
MACHINE=POSITIVE.replace('une ressource','une machine')

def derive(brief=POSITIVE,**kwargs):
    f=parse_utterance(brief);i=project_editorial_brief(f)
    return operational.derive_contextual_operational_plan(brief,i,frame=f,**kwargs)

@pytest.mark.parametrize('brief',[POSITIVE,MACHINE])
def test_autonomous_assembly_has_no_external_plan_and_reuses_actual_native_operators(brief):
    q=derive(brief)
    assert q['status']=='HYPOTHETICAL_PLAN_ADMITTED',q
    plan=q['planning'];assert plan['origin']=='NATIVE_SENS_B6_OPERATORS'
    assert plan['criteria'] and plan['presentation_order'] and plan['actions']
    assert plan['goal_success_verified'] is False and plan['execution_authorized'] is False
    assert plan['ordering_status']=='EDITORIAL_PRESENTATION_ONLY'
    assert all(a['goal_refs'] and a['provenance'] for a in plan['actions'])
    assert q['dependencies']==[] # no causal/execution order invented from editorial order
    assert 'demande client répétitive' not in json.dumps(plan,ensure_ascii=False)
    criterion=plan['criteria'][0]
    assert criterion['scope']=='CONSTRAINT_COMPLIANCE_ONLY'
    assert criterion['observed_value'] is None and criterion['object_ref']['unit_id']
    assert criterion['binding']['kind']=='SENS_RESOLVED_INTRA'
    assert plan['memory_status']=='MEMORY_WRITE_HOLD'

def test_generic_service_client_keeps_partial_plan_without_invented_criterion():
    q=derive(SERVICE)
    assert q['status']=='HOLD' and q['reason']=='OPERATIONAL_CONTENT_UNAVAILABLE'
    assert q['planning']['actions'] and not q['planning']['criteria']
    assert 'MISSING_OBSERVABLE_CRITERION' in q['planning']['missing_information']
    assert q['planning']['source_context']['snapshot']['participants']['emitter'] is None
    assert not q['planning']['source_context']['snapshot']['original_closure_blockers']
    assert 'SOURCE_MEANING_UNRESOLVED' not in q['planning']['missing_information']

@pytest.mark.parametrize('brief',[
 'Rédige une publication LinkedIn expliquant comment une entreprise utilise un outil pour vérifier le texte sans le supprimer.',
 'Rédige une publication LinkedIn expliquant comment une entreprise utilise une ressource pour vérifier un texte sans supprimer un autre texte.',
 'Rédige une publication LinkedIn expliquant comment une entreprise utilise une ressource pour vérifier le texte.',
 'Rédige une publication LinkedIn expliquant comment une entreprise utilise une ressource pour améliorer le texte sans le supprimer.',
])
def test_missing_or_ambiguous_binding_keeps_hold(brief):
    q=derive(brief);assert q['status']=='HOLD' and q['planning']['missing_information']
    assert not q['planning']['goal_success_verified']

def test_possible_avec_roles_remain_alternatives_not_automatically_instrumental():
    brief=POSITIVE.replace('sans le supprimer','avec prudence sans le supprimer')
    q=derive(brief);assert q['status']=='HOLD'
    s=q['planning']['source_context']['snapshot']
    assert len(s['interpretations'])>=4 and not s['local_selections']

@pytest.mark.parametrize('field',['frame','interpretation','b6'])
def test_foreign_or_falsified_representations_are_not_admitted(field):
    f=parse_utterance(POSITIVE);i=project_editorial_brief(f);kw={}
    if field=='frame':f=parse_utterance(SERVICE)
    elif field=='interpretation':i['subject']['actor']='INVENTED_ACTOR'
    else:
        from app.harness.state_explicit.sens_adapter import sens_state_entries
        entries=[x.to_dict() for x in sens_state_entries(POSITIVE)]
        entries[0]['payload']['frame_closure']=not entries[0]['payload']['frame_closure'];kw['state_entries']=entries
    q=operational.derive_contextual_operational_plan(POSITIVE,i,frame=f,**kw)
    assert q['status']=='HOLD'

@pytest.mark.parametrize('version',['V1','V2'])
def test_autonomous_plan_reaches_composer_without_fixture_packet(version):
    r=editor.compose_native_editorial(POSITIVE,version=version,require_operational=True)
    assert r['status']=='DRAFT_AVAILABLE',r['hold_reasons']
    assert r['operational_brief'] is None and r['require_operational'] is True
    assert r['contextual_operational_plan']['origin']=='NATIVE_SENS_B6_OPERATORS'
    assert editor.validate_native_editorial_artifact(r,brief=POSITIVE,require_operational=True)
    assert r['draft']['factual_claims']==[] and r['memory_status']=='MEMORY_WRITE_HOLD'
    assert 'NO_OBSERVED_BUSINESS_RESULT' in r['limitations']
    assert r['contextual_operational_plan']['goal_success_criterion_status']=='NOT_ESTABLISHED'
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    (a/('AUTONOMOUS_'+version+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')
    (a/('AUTONOMOUS_'+version+'_DRAFT.txt')).write_text(r['draft']['text'],encoding='utf-8')

@pytest.mark.parametrize('version',['V1','V2'])
def test_service_client_missing_details_does_not_receive_expected_fixture_steps(version):
    r=editor.compose_native_editorial(SERVICE,version=version,require_operational=True)
    assert r['status']=='HOLD' and r['draft'] is None
    assert 'MISSING_OBSERVABLE_CRITERION' in r['contextual_operational_plan']['missing_information']
    assert not r['contextual_operational_plan']['criteria']

@pytest.mark.parametrize('gate',['HOLD','BLOCK'])
def test_planning_does_not_override_sovereign_refusal(gate):
    r=editor.compose_native_editorial(POSITIVE,require_operational=True,
        gate_snapshot={'gate_verdict':gate,'fail_closed_hold':True,'decision_authority':'KX108_ONLY'})
    assert r['status']=='HOLD' and r['draft'] is None

@pytest.mark.parametrize('mutation',['criteria','actions','source_context','ordering_status'])
def test_native_validator_recomputes_plan_lineage(mutation):
    r=editor.compose_native_editorial(POSITIVE,require_operational=True)
    assert r['status']=='DRAFT_AVAILABLE',r['hold_reasons']
    r=copy.deepcopy(r);r['contextual_operational_plan'][mutation]=[] if mutation!='ordering_status' else 'EXECUTION_AUTHORIZED'
    assert not editor.validate_native_editorial_artifact(r,brief=POSITIVE,require_operational=True)

@pytest.mark.parametrize('brief',[
 POSITIVE.replace('une ressource','une florvaxium'),
 POSITIVE.replace('vérifier le texte','supprimer le texte'),
 'Rédige une publication LinkedIn expliquant pourquoi une IA doit distinguer compréhension et exécution.',
 'Rédige.',
])
def test_unknown_or_incompatible_action_source_stays_hold(brief):
    r=editor.compose_native_editorial(brief,require_operational=True)
    assert r['status']=='HOLD' and r['draft'] is None

@pytest.mark.parametrize('field,value',[
 ('decision_authority','SECOND_AUTHORITY'),('emits_act',True),('emits_verdict',True),('allowed_to_act',True),('allowed_to_decide',True),
 ('memory_write',True),('canonical_write',True),('kernel_mutation',True),('lexical_corpus_status','UNAVAILABLE'),
])
def test_noncanonical_language_qualification_refuses_planning(monkeypatch,field,value):
    from periphery.language import unknown_qualifier
    original=unknown_qualifier.qualify_unknowns
    def altered(**kwargs):
        q=original(**kwargs);q[field]=value;return q
    monkeypatch.setattr(unknown_qualifier,'qualify_unknowns',altered)
    q=derive();assert q['status']=='HOLD'

def test_same_head_without_sens_binding_never_suffices():
    brief=POSITIVE.replace('sans le supprimer','sans supprimer le texte')
    q=derive(brief)
    assert q['status']=='HOLD' and not q['planning']['criteria']

def test_anaphoric_realization_reuses_unique_source_object():
    i=project_editorial_brief(parse_utterance(POSITIVE))
    p=next(p for p in editor._semantic_operations(i) if p['id'].startswith('constraint_'))
    assert p['relation']['obj']=='à ne pas supprimer le texte'
    assert p['derived_from']['subject_unit_ids']

@pytest.mark.parametrize('version',['V1','V2'])
def test_full_python_pipeline_builds_plan_without_editorial_packet(version):
    from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
    r=run_brody_real_response_pipeline(POSITIVE,editorial_version=version,require_operational=True)
    assert r['source']=='BRODY_NATIVE_EDITORIAL_'+version,r.get('editorial_refusal_reasons')
    s=r['editorial_composition_snapshot']
    assert s['operational_brief'] is None and s['contextual_operational_plan']['criteria']
    assert s['contextual_operational_plan']['execution_order']==[]
    assert r['memory_write'] is False and r['allowed_to_act'] is False
    assert r['pre_reasoning_snapshot']['reasoning_directive']['resolution_targets']
    assert r['editorial_dependency_mapping']['resolved_targets']==[]
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    (a/('PIPELINE_AUTONOMOUS_'+version+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')

def test_service_client_holds_in_full_pipeline_with_partial_plan_kept():
    from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
    r=run_brody_real_response_pipeline(SERVICE,require_operational=True)
    assert r['source']=='PRE_REASONING_UNRESOLVED_SYMBOL' and r['editorial_route_status']=='HOLD'
    p=r['editorial_composition_snapshot']['contextual_operational_plan']
    assert p['actions'] and 'MISSING_OBSERVABLE_CRITERION' in p['missing_information']
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    (a/'SERVICE_PARTIAL_PLAN.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')



def test_requested_question_contract_permits_only_source_bound_hypothetical_plan():
    q=derive(INITIAL_OPEN)
    assert q['status']=='HYPOTHETICAL_PLAN_ADMITTED'
    p=q['planning']
    assert not p['source_context']['snapshot']['original_closure_blockers']
    assert p['observations_performed'] is False and p['goal_success_verified'] is False
    assert p['execution_authorized'] is False
    assert p['source_context']['snapshot']['participants']['emitter'] is None
    assert all(c['observed_value'] is None and not c['result_verified'] for c in p['criteria'])
    from app.semantic.lattice.occurrence_projection import occurrence_projection
    f=parse_utterance(INITIAL_OPEN);projection=occurrence_projection(f)
    edges=[r for r in f.relations if r.evidence=='requested_explanation_question']
    assert edges
    for edge in edges:
        claim,_=projection.claim(next(u for u in f.units if u.id==edge.target))
        assert claim.claim.value=='NO_ASSERTION'
        assert 'REQUESTED_EXPLANATION/' in str(claim.derivation.provenance)

def test_direct_task_goal_projection_reuses_existing_edges():
    f=parse_utterance(POSITIVE);i=project_editorial_brief(f);subject=i['subject']
    assert f.closure and subject['goal']=='vérifier le texte'
    goal=next(r for r in subject['relations'] if r['role']=='PURPOSE')
    assert goal['purpose_host']==subject['main_unit_id']
    assert any(r.kind=='EMBEDS' and r.source==goal['purpose_host'] and r.target==goal['unit_id'] for r in f.relations)
    assert i['constraints']['negative_relation_ids']
    assert all(a['goal_refs']==[goal['unit_id']] for a in derive()['planning']['actions'])

@pytest.mark.parametrize('brief',[
 POSITIVE.replace('une entreprise','un technicien'),
 POSITIVE.replace('pour vérifier le texte','pour vérifier le texte et pour tester le texte'),
])
def test_actor_fallback_or_multiple_goals_never_select_arbitrarily(brief):
    q=derive(brief);assert q['status']=='HOLD'

@pytest.mark.parametrize('field',['lexical','qualification'])
def test_unavailable_language_surface_returns_structured_hold(monkeypatch,field):
    if field=='lexical':
        from periphery.language import lexical_calibrator
        monkeypatch.setattr(lexical_calibrator,'calibrate_lexical_knownness',lambda *a,**k:None)
    else:
        from periphery.language import unknown_qualifier
        monkeypatch.setattr(unknown_qualifier,'qualify_unknowns',lambda **k:None)
    q=derive();assert q['status']=='HOLD'

def test_foreign_task_cannot_supply_goal_or_constraint():
    brief='Rédige une publication LinkedIn : une entreprise utilise une ressource. Une autre entreprise utilise une machine pour vérifier le texte sans le supprimer.'
    f=parse_utterance(brief);i=project_editorial_brief(f)
    assert i['subject']['goal'] is None
    assert not i['constraints']['negative_relation_ids']
    q=derive(brief);assert q['status']=='HOLD'

def test_nested_other_goal_cannot_supply_checking_criterion():
    brief=POSITIVE.replace('pour vérifier le texte','pour utiliser une machine pour vérifier le texte')
    q=derive(brief);assert q['status']=='HOLD'

def test_actor_is_source_bound_not_abstract_fallback():
    q=derive();i=project_editorial_brief(parse_utterance(POSITIVE))
    assert q['status']=='HYPOTHETICAL_PLAN_ADMITTED'
    for a in q['planning']['actions']:
        assert a['actor'].casefold()=='une '+i['subject']['actor'].casefold()
        assert a['source_unit_refs']

def test_observation_does_not_claim_constraint_is_already_satisfied():
    p=derive()['planning']
    assert p['observations_performed'] is False and p['goal_success_verified'] is False
    assert all(c['observed_value'] is None and c['result_verified'] is False for c in p['criteria'])
    assert p['execution_order']==[] and p['execution_authorized'] is False

