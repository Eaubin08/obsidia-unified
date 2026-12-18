"""Situated interpretation is not world truth, B7 admission or KX108 authority."""
import copy,hashlib,json
from dataclasses import asdict,replace
import pytest
from app.semantic.lattice import review_join_v1 as meaning
from app.semantic.lattice.french_grammar import parse_utterance

TEXT="Préparer un brouillon de réponse avec l'IA."
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def context_for(frame, function=None, *, perspective='receiver:alice',ref='b1'):
    bindings=[]
    if function:
        b=next(x for x in frame.oblique_arguments if x.id==ref)
        bindings=[{'relation_ref':ref,'argument_sha256':digest(asdict(b.argument)),
                   'function':function,'source_ref':'fixture:explicit-situation'}]
    return {'schema':'SENS_SITUATED_CONTEXT_V1','frame_sha256':digest(asdict(frame)),
      'source_ref':'fixture:explicit-situation','perspective_id':perspective,
      'participants':{'emitter':'person:author','receiver':'person:alice','narrator':None},
      'intention':None,'situation':'hypothetical draft preparation','location':None,'culture':None,
      'times':{'expression':None,'interpretation':'2026-10-27T10:00:00+02:00','observation':None,'reevaluation':None},
      'functional_relations':bindings,'excluded_roles':[]}

def build(frame,context=None,**kw):return meaning.contextualize_review(frame,context=context,**kw)

def test_possible_readings_preserved_without_forcing_instrument():
    f=parse_utterance(TEXT);before=asdict(f);r=build(f).to_dict();s=r['snapshot']
    roles={x['role'] for x in s['interpretations'] if x['relation_ref']=='b1'}
    assert {'INSTRUMENT','CO_PARTICIPANT','INFORMATION_SOURCE','MANNER'}<=roles
    assert not s['local_selections'] and s['unaddressed_blockers']==list(f.closure_blockers)
    assert asdict(f)==before and not f.closure
    assert all(x['status']=='INTERPRETATION_POSSIBLE' for x in s['interpretations'])

@pytest.mark.parametrize('text,function,role',[
 ("Préparer une réponse avec l'IA.",'ASSISTANCE_RESOURCE','INSTRUMENT'),
 ('Préparer une réponse avec un collègue.','JOINT_PARTICIPATION','CO_PARTICIPANT'),
 ('Préparer une réponse avec des informations vérifiées.','DOCUMENTARY_CONTENT','INFORMATION_SOURCE'),
 ('Préparer une réponse avec prudence.','MANNER_OF_EXECUTION','MANNER'),
])
def test_contextual_roles_are_source_bound_not_noun_rules(text,function,role):
    f=parse_utterance(text);r=build(f,context_for(f,function)).to_dict()['snapshot']
    assert any(x['role']==role for x in r['local_selections'])
    assert len(r['interpretations'])>=4
    assert r['boundary']['verified_fact'] is False and r['boundary']['allowed_to_act'] is False
    assert r['participants']['emitter']!=r['participants']['receiver']
    assert r['participants']['narrator'] is None and r['intention'] is None
    assert not f.closure

@pytest.mark.parametrize('text',["Préparer une réponse sans l'IA.",'Rédiger une réponse en utilisant un outil.'])
def test_negative_or_gerund_relations_are_kept_not_fused(text):
    f=parse_utterance(text);s=build(f).to_dict()['snapshot']
    roles={x['role'] for x in s['interpretations']}
    if 'sans' in text:
        assert 'EXCLUDED_RESOURCE' in roles and 'INSTRUMENT' not in roles
    else:assert 'INSTRUMENTAL_EVENT' in roles
    assert s['boundary']['validated_causal_proof'] is False
    assert s['original_closure_blockers']==list(f.closure_blockers)

def test_contextual_selection_does_not_resolve_original_or_join():
    f=parse_utterance(TEXT);s=build(f,context_for(f,'ASSISTANCE_RESOURCE')).to_dict()['snapshot']
    assert s['local_coherence']['relation']=='COHERENT_RELATIVE_TO_CONTEXT'
    assert s['original_closure_blockers'] and not s['unaddressed_blockers']
    assert not f.closure and s['boundary']['allowed_to_decide'] is False
    assert all(j['metadata']['winner'] is None for j in s['review_joins'])

def test_different_perspectives_coexist_and_history_is_not_overwritten():
    f=parse_utterance(TEXT)
    first=build(f,context_for(f,'ASSISTANCE_RESOURCE',perspective='sender:author'))
    before=first.to_dict();c=context_for(f,'JOINT_PARTICIPATION',perspective='receiver:alice')
    c['participants']['narrator']='person:reporter';c['times']['reevaluation']='2026-10-28T11:00:00+02:00'
    second=build(f,c,previous=first);r=second.to_dict()
    assert first.to_dict()==before and r['history']==[before['snapshot']]
    assert r['snapshot']['local_selections'][0]['role']=='CO_PARTICIPANT'
    assert r['history'][0]['local_selections'][0]['role']=='INSTRUMENT'
    assert r['snapshot']['parent_revision_id']==r['history'][0]['revision_id']
    assert r['snapshot']['participants']['narrator']=='person:reporter'
    r['history'][0]['participants']['emitter']='MUTATED'
    assert first.to_dict()==before

def test_all_four_times_remain_distinct_no_physical_chronology_inferred():
    f=parse_utterance(TEXT);c=context_for(f)
    c['times']={'expression':'2020-01-01T10:00:00+01:00','interpretation':'2026-10-27T10:00:00+01:00',
                'observation':'2021-01-01T10:00:00+01:00','reevaluation':'2026-10-28T10:00:00+01:00'}
    s=build(f,c).to_dict()['snapshot']
    assert s['times']==c['times'] and s['boundary']['observation_performed'] is False
    assert s['boundary']['world_fact_established'] is False

def test_missing_context_does_not_invent_participants_or_dates():
    s=build(parse_utterance(TEXT)).to_dict()['snapshot']
    assert set(s['participants'].values())=={None} and set(s['times'].values())=={None}
    assert s['intention'] is None

def test_participant_roles_may_belong_to_one_entity_without_equating_meanings():
    f=parse_utterance(TEXT);c=context_for(f,'ASSISTANCE_RESOURCE')
    c['participants']={k:'person:one' for k in c['participants']}
    s=build(f,c).to_dict()['snapshot']
    assert set(s['participants'].values())=={'person:one'}
    assert len(s['interpretations'])>=4 and s['intention'] is None

def test_competing_contextual_functions_do_not_vote_a_winner():
    f=parse_utterance(TEXT);c=context_for(f,'ASSISTANCE_RESOURCE')
    c['functional_relations'].append({**c['functional_relations'][0],'function':'JOINT_PARTICIPATION'})
    s=build(f,c).to_dict()['snapshot']
    assert not s['local_selections'] and s['unaddressed_blockers']
    assert s['local_coherence']['relation']=='OPEN'

@pytest.mark.parametrize('mutation',['frame','argument','source','role','intent','truth','authority','timestamp'])
def test_unbound_or_authoritative_context_is_rejected(mutation):
    f=parse_utterance(TEXT);c=context_for(f,'ASSISTANCE_RESOURCE')
    if mutation=='frame':c['frame_sha256']='0'*64
    elif mutation=='argument':c['functional_relations'][0]['argument_sha256']='0'*64
    elif mutation=='source':c['functional_relations'][0]['source_ref']=''
    elif mutation=='role':c['functional_relations'][0]['function']='ALLOW'
    elif mutation=='intent':c['intention']='guessed intention'
    elif mutation=='truth':c['verified_fact']=True
    elif mutation=='authority':c['decision_authority']='SECOND_AUTHORITY'
    else:c['times']['interpretation']='yesterday'
    with pytest.raises(ValueError):build(f,c)

def test_coherence_never_erases_contradiction_or_unknown_span():
    f=parse_utterance(TEXT);f=replace(f,contradictions=('CONFLICT',),missing=('UNKNOWN_SPAN',))
    s=build(f,context_for(f,'ASSISTANCE_RESOURCE')).to_dict()['snapshot']
    assert s['local_coherence']['grammar']=='INCONSISTENT'
    assert s['unaddressed_blockers'] and not s['local_meaning_closed']

def test_views_are_not_a_universal_dimension_hierarchy():
    from app.semantic.lattice.projections import ProjectionAxis
    f=parse_utterance(TEXT);c=context_for(f,'ASSISTANCE_RESOURCE')
    a=build(f,c,axes=(ProjectionAxis.TEMPORAL,ProjectionAxis.SEMANTIC)).to_dict()['snapshot']
    b=build(f,c,axes=(ProjectionAxis.SEMANTIC,ProjectionAxis.TEMPORAL)).to_dict()['snapshot']
    for key in ('interpretations','local_selections','local_coherence'):assert a[key]==b[key]
    assert a['universal_hierarchy'] is False

def test_b6_transports_separate_open_context_without_promoting_frame():
    from app.harness.state_explicit.sens_adapter import sens_state_entries
    from app.harness.state_explicit.registry import WorkingStateRegistry
    from app.harness.state_explicit.context_assembly import assemble_context
    f=parse_utterance(TEXT);entries=sens_state_entries(TEXT,context=context_for(f,'ASSISTANCE_RESOURCE'))
    assert len(entries)==2 and entries[0].to_dict()['payload']['frame_closure'] is False
    e=entries[1].to_dict();assert e['status']=='OPEN' and e['payload']['snapshot']['local_selections']
    registry=WorkingStateRegistry()
    for entry in entries:registry.register(entry)
    packet=assemble_context('contexte préparer réponse',registry).to_dict()
    assert packet['boundary']['memory_write'] is False and packet['unknowns']

def test_b6_invalid_context_is_explicit_error_and_keeps_original():
    from app.harness.state_explicit.sens_adapter import sens_state_entries
    f=parse_utterance(TEXT);c=context_for(f);c['frame_sha256']='0'*64
    entries=sens_state_entries(TEXT,context=c)
    assert len(entries)==2 and entries[0].to_dict()['payload']['semantic_frame']['raw']==TEXT
    assert entries[1].to_dict()['status']=='ERROR'

def test_context_cannot_turn_claimed_verified_information_into_fact():
    text='Préparer une réponse avec des informations vérifiées.';f=parse_utterance(text)
    s=build(f,context_for(f,'DOCUMENTARY_CONTENT')).to_dict()['snapshot']
    assert s['boundary']['verified_fact'] is False and s['boundary']['validated_causal_proof'] is False
    assert s['boundary']['canonical_write'] is False

def test_foreign_expression_cannot_reuse_context_history():
    f=parse_utterance(TEXT);old=build(f,context_for(f))
    other=parse_utterance('Préparer une fiche avec un collègue.')
    with pytest.raises(ValueError):build(other,context_for(other),previous=old)

def contextual_operational_packet():
    from tests.integration_cognition.test_brody_operational_composition import specification
    from app.semantic.lattice.native_realization import realize_semantic_relation
    p=specification();contexts={}
    for step in p['steps']:
        raw=realize_semantic_relation('Une petite entreprise',step['action'],step['object'],mood='conditional')['text']
        frame=parse_utterance(raw)
        if frame.oblique_arguments:
            function='ASSISTANCE_RESOURCE' if step['id']=='prepare' else 'REFERENCE_STANDARD'
            contexts[step['id']]=context_for(frame,function)
    p['interpretive_contexts']=contexts
    return p

@pytest.mark.parametrize('version',['V1','V2'])
def test_explicit_context_improves_operational_composition_not_fact_status(version):
    from tests.integration_cognition.test_brody_operational_composition import BRIEF
    from apps.obsidia_api.brody_editorial_composition import compose_native_editorial,validate_native_editorial_artifact
    p=contextual_operational_packet()
    r=compose_native_editorial(BRIEF,version=version,operational_brief=p,require_operational=True)
    assert r['status']=='DRAFT_AVAILABLE',r['hold_reasons']
    assert validate_native_editorial_artifact(r,brief=BRIEF,require_operational=True)
    op=r['operational_qualification']
    assert op['status']=='HYPOTHETICAL_PLAN_ADMITTED' and op['verified_fact'] is False
    assert op['observations_performed'] is False and r['draft']['factual_claims']==[]
    assert r['memory_status']=='MEMORY_WRITE_HOLD'
    contextual=[q['contextual_interpretation'] for q in op['qualifications'] if 'contextual_interpretation' in q]
    assert len(contextual)==3
    assert all(c['status']=='OPEN' and c['payload']['snapshot']['original_closure_blockers'] for c in contextual)
    assert all(c['payload']['snapshot']['boundary']['verified_fact'] is False for c in contextual)
    assert all(p['provenance'].get('contextual_revision') for p in op['propositions'] if p['step_id'] in {'prepare','observe','decide'})

@pytest.mark.parametrize('mutation',['missing','mismatch','competing','excluded','unknown','fact','authority','qwen','scope'])
def test_contextual_operational_admission_is_fail_closed(mutation):
    from tests.integration_cognition.test_brody_operational_composition import BRIEF
    from apps.obsidia_api.brody_editorial_composition import compose_native_editorial
    p=contextual_operational_packet();c=p['interpretive_contexts']['prepare']
    if mutation=='missing':p['interpretive_contexts'].pop('prepare')
    elif mutation=='mismatch':c['frame_sha256']='0'*64
    elif mutation=='competing':c['functional_relations'].append({**c['functional_relations'][0],'function':'JOINT_PARTICIPATION'})
    elif mutation=='excluded':c['excluded_roles']=[{'relation_ref':'b1','role':'INSTRUMENT','source_ref':'fixture:conflict'}]
    elif mutation=='unknown':p['steps'][0]['object']='une demande client florvaxium'
    elif mutation=='fact':p['verified_fact']=True
    elif mutation=='authority':c['decision_authority']='OTHER'
    elif mutation=='qwen':p['origin']='QWEN'
    else:p['subject_sha256']='0'*64
    r=compose_native_editorial(BRIEF,operational_brief=p,require_operational=True)
    assert r['status']=='HOLD' and r['draft'] is None

@pytest.mark.parametrize('verdict',['HOLD','BLOCK'])
def test_contextual_plan_does_not_override_governance(verdict):
    from tests.integration_cognition.test_brody_operational_composition import BRIEF
    from apps.obsidia_api.brody_editorial_composition import compose_native_editorial
    r=compose_native_editorial(BRIEF,operational_brief=contextual_operational_packet(),require_operational=True,
        gate_snapshot={'gate_verdict':verdict,'fail_closed_hold':True,'decision_authority':'KX108_ONLY'})
    assert r['status']=='HOLD' and r['draft'] is None

def test_contextual_artifact_tampering_is_not_admitted():
    from tests.integration_cognition.test_brody_operational_composition import BRIEF
    from apps.obsidia_api.brody_editorial_composition import compose_native_editorial,validate_native_editorial_artifact
    r=compose_native_editorial(BRIEF,operational_brief=contextual_operational_packet(),require_operational=True)
    assert r['status']=='DRAFT_AVAILABLE',r['hold_reasons']
    q=copy.deepcopy(r);q['operational_qualification']['qualifications'][1]['contextual_interpretation']['payload']['snapshot']['boundary']['verified_fact']=True
    assert not validate_native_editorial_artifact(q,brief=BRIEF,require_operational=True)

def test_history_is_bounded_not_silently_truncated():
    f=parse_utterance('Préparer une réponse.');view=build(f)
    rejected=False
    for _ in range(12):
        try:view=build(f,previous=view)
        except ValueError:
            rejected=True;break
    assert rejected

def test_history_tampering_is_rejected():
    f=parse_utterance(TEXT);v=build(f);p=v.to_dict();p['snapshot']['participants']['narrator']='forged'
    with pytest.raises(ValueError):build(f,previous=meaning.ContextualReview(json.dumps(p)))

def test_context_exclusion_conflicts_remain_open():
    f=parse_utterance(TEXT);c=context_for(f,'ASSISTANCE_RESOURCE')
    c['excluded_roles']=[{'relation_ref':'b1','role':'INSTRUMENT','source_ref':'fixture:negative'}]
    s=build(f,c).to_dict()['snapshot']
    assert not s['local_selections'] and s['unaddressed_blockers']
    assert any(x['context_status']=='EXCLUDED_IN_CONTEXT' for x in s['interpretations'])

def test_context_cannot_erase_event_reference_blocker():
    f=parse_utterance('Paul observe ce lancement.')
    s=build(f).to_dict()['snapshot']
    assert s['unaddressed_semantic_reasons'] and not s['local_meaning_closed']


def test_gerund_projection_retains_actual_source_marker():
    f=parse_utterance('Préparer une réponse en lisant un texte.')
    s=build(f).to_dict()['snapshot']
    readings=[x for x in s['interpretations'] if x['relation_ref'].startswith('gerund:')]
    assert readings and all(x['marker']=='en lisant' for x in readings)
    assert not s['local_selections']

def test_contextual_review_does_not_authenticate_declared_sources():
    f=parse_utterance(TEXT);c=context_for(f,'ASSISTANCE_RESOURCE')
    c['source_ref']='declared:unverified';s=build(f,c).to_dict()['snapshot']
    assert s['local_selections'] and s['boundary']['verified_fact'] is False
    assert s['local_coherence']['corroboration']=='NOT_ESTABLISHED'

@pytest.mark.parametrize('version',['V1','V2'])
def test_internal_pipeline_keeps_original_c273_targets_with_nondependent_contextual_plan(version):
    from tests.integration_cognition.test_brody_operational_composition import BRIEF
    from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
    r=run_brody_real_response_pipeline(BRIEF,editorial_version=version,
        operational_brief=contextual_operational_packet(),require_operational=True)
    s=r['editorial_composition_snapshot']
    assert s['status']=='DRAFT_AVAILABLE',s['hold_reasons']
    assert s['pre_reasoning']==r['pre_reasoning_snapshot']
    directive=r['pre_reasoning_snapshot']['reasoning_directive']
    assert directive['resolution_required'] and directive['resolution_targets']
    assert r['source']=='BRODY_NATIVE_EDITORIAL_'+version
    assert r['editorial_dependency_mapping']['resolved_targets']==[]
    assert r['editorial_dependency_mapping']['can_expose_nondependent_draft'] is True
    assert r['readonly'] is True and r['memory_write'] is False

@pytest.mark.parametrize('value',[None,1,'yes',{},[]])
def test_pipeline_rejects_invalid_operational_requirement(value):
    from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
    with pytest.raises(ValueError):run_brody_real_response_pipeline('Bonjour',require_operational=value)

def test_bare_operational_goal_stays_hold_without_explicit_plan():
    from tests.integration_cognition.test_brody_operational_composition import BRIEF
    from apps.obsidia_api.brody_editorial_composition import compose_native_editorial
    r=compose_native_editorial(BRIEF,require_operational=True)
    assert r['status']=='HOLD' and 'OPERATIONAL_CONTENT_UNAVAILABLE' in r['hold_reasons']

