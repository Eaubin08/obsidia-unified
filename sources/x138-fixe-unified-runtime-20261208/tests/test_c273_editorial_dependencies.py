"""C273 targets remain open; only a justified nondependent draft may proceed."""
import copy,json,os
from pathlib import Path
import pytest
from apps.obsidia_api import brody_editorial_composition as editor
from apps.obsidia_api.brody_pre_reasoning_adapter import build_brody_pre_reasoning_snapshot
from tests.integration_cognition.test_brody_operational_composition import BRIEF
from tests.test_contextual_meaning_brody import contextual_operational_packet

@pytest.fixture(scope='module')
def pre():
    from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
    return run_brody_real_response_pipeline(BRIEF,require_operational=True)['pre_reasoning_snapshot']

@pytest.fixture(scope='module')
def native(pre):return editor.compose_native_editorial(BRIEF,pre_reasoning_snapshot=pre,
    operational_brief=contextual_operational_packet(),require_operational=True)

def mapping(result,pre):return editor.map_editorial_resolution_dependencies(result,brief=BRIEF,pre_reasoning_snapshot=pre)

def debt(pre,token):
    """Negative calibration fixture, never an admitted runtime proof."""
    p=copy.deepcopy(pre)
    p['unknowns']=list(dict.fromkeys([*p['unknowns'],token]))
    for holder,key in [(p['reasoning_directive'],'resolution_targets'),(p['reasoning_directive'],'unknowns'),
                       (p['pre_reasoning_calibration'],'unknowns')]:holder[key]=list(p['unknowns'])
    return p

def test_red_mapping_covers_instruction_and_format_without_resolving(pre,native):
    before=copy.deepcopy(pre);m=mapping(native,pre)
    assert m['schema']=='BRODY_EDITORIAL_DEPENDENCY_MAPPING_V1'
    assert m['can_expose_nondependent_draft'] is True,m
    rows={r['target']:r for r in m['targets']}
    assert rows['redige']['status']=='REQUEST_FRAMING_UNUSED'
    assert rows['linkedin']['status']=='PLATFORM_FRAMING_UNUSED'
    assert all(r['canonical_status']=='UNRESOLVED' for r in m['targets'])
    assert pre==before and m['resolved_targets']==[] and m['memory_write'] is False

@pytest.mark.parametrize('token',['utiliser','client','préparer','conformité','privées'])
def test_red_necessary_subject_action_criterion_or_constraint_unknown_stays_hold(pre,token):
    p=debt(pre,token);r=editor.compose_native_editorial(BRIEF,pre_reasoning_snapshot=p,
        operational_brief=contextual_operational_packet(),require_operational=True)
    assert r['status']=='HOLD' and 'ESSENTIAL_UNRESOLVED_DEPENDENCY' in r['hold_reasons']
    m=mapping(r,p);row=next(x for x in m['targets'] if x['target']==token)
    assert row['status']=='REQUIRED_UNRESOLVED' and row['used_by']
    assert m['can_expose_nondependent_draft'] is False

def test_unselected_alternative_is_retained_not_resolved(pre,native):
    p=debt(pre,'alternative_symbol');r=copy.deepcopy(native)
    r['candidate_propositions'].append({'id':'not_retained','relation':{'obj':'alternative_symbol'}})
    m=mapping(r,p);row=next(x for x in m['targets'] if x['target']=='alternative_symbol')
    assert row['status']=='ALTERNATIVE_NOT_SELECTED'
    assert row['canonical_status']=='UNRESOLVED' and row['candidate_references']
    assert not m['can_expose_nondependent_draft'] # tampered provenance is not proof

def test_contextual_interpretation_never_becomes_corrobated_knowledge(pre,native):
    m=mapping(native,pre)
    assert m['resolved_targets']==[] and m['verified_fact'] is False
    for q in native['operational_qualification']['qualifications']:
        if 'contextual_interpretation' in q:
            c=q['contextual_interpretation'];assert c['status']=='OPEN'
            assert c['payload']['snapshot']['boundary']['verified_fact'] is False

@pytest.mark.parametrize('mutation',['provenance','qwen','contradiction','missing_c275','c275_required',
    'c275_mentions','c275_missing_risks','c275_readiness','risk','concept','fact','selected','draft','missing_plan'])
def test_invalid_or_uncertain_lineage_cannot_exempt_guard(pre,native,mutation):
    p=copy.deepcopy(pre);r=copy.deepcopy(native)
    if mutation=='provenance':r['provenance']={}
    elif mutation=='qwen':r['draft']['author']='QWEN'
    elif mutation=='contradiction':p['reasoning_directive']['contradictions']=['CONFLICT']
    elif mutation=='missing_c275':r.pop('c275')
    elif mutation=='c275_required':r['c275']['calibration_required']=True
    elif mutation=='c275_mentions':r['c275']['unresolved_mentions']=['linkedin']
    elif mutation=='c275_missing_risks':r['c275'].pop('risk_flags')
    elif mutation=='c275_readiness':r['c275']['response_readiness']='UNKNOWN'
    elif mutation=='risk':p['reasoning_directive']['risk_flags']=['UNKNOWN_RISK']
    elif mutation=='concept':p['unknown_qualification']['conceptual_unknowns']=['linkedin']
    elif mutation=='fact':p['unknown_qualification']['factual_unknowns']=['linkedin']
    elif mutation=='selected':r['selected_propositions'][0]['relation']['obj']+=' linkedin'
    elif mutation=='draft':r['draft']['text']+=' LinkedIn améliore les ventes.'
    else:r['editorial_plan']=[]
    assert not mapping(r,p)['can_expose_nondependent_draft']

def test_same_token_in_request_and_used_content_is_required(pre,native):
    r=copy.deepcopy(native);r['selected_propositions'][0]['relation']['verb_lemma']='redige'
    m=mapping(r,pre);row=next(x for x in m['targets'] if x['target']=='redige')
    assert row['status']=='REQUIRED_UNRESOLVED' and not m['can_expose_nondependent_draft']

@pytest.mark.parametrize('verdict',['HOLD','BLOCK'])
def test_governance_refusal_never_exempted(pre,verdict):
    r=editor.compose_native_editorial(BRIEF,pre_reasoning_snapshot=pre,
        operational_brief=contextual_operational_packet(),require_operational=True,
        gate_snapshot={'gate_verdict':verdict,'fail_closed_hold':True,'decision_authority':'KX108_ONLY'})
    assert r['status']=='HOLD' and not mapping(r,pre)['can_expose_nondependent_draft']

@pytest.mark.parametrize('version',['V1','V2'])
def test_actual_pipeline_keeps_debt_but_exposes_only_validated_nondependent_draft(version):
    from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
    r=run_brody_real_response_pipeline(BRIEF,editorial_version=version,
        operational_brief=contextual_operational_packet(),require_operational=True)
    assert r['source']=='BRODY_NATIVE_EDITORIAL_'+version
    assert r['pre_reasoning_snapshot']['reasoning_directive']['resolution_targets']==['redige','linkedin']
    assert r['editorial_dependency_mapping']['can_expose_nondependent_draft'] is True
    assert r['pre_response_calibration']['calibration_required'] is False
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    (a/('PIPELINE_CONTEXT_'+version+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')

@pytest.mark.parametrize('version',['V1','V2'])
def test_autonomous_path_does_not_receive_positive_snapshot(version):
    from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
    r=run_brody_real_response_pipeline(BRIEF,editorial_version=version,require_operational=True)
    s=r['editorial_composition_snapshot']
    assert s['status']=='HOLD' and s['draft'] is None
    assert 'OPERATIONAL_CONTENT_UNAVAILABLE' in s['hold_reasons']
    assert r['source']=='PRE_REASONING_UNRESOLVED_SYMBOL'
    assert r['editorial_route_status']=='HOLD' and r['engine_status']=='BRODY_EDITORIAL_COMPOSITION_HOLD'
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    (a/('PIPELINE_AUTONOMOUS_'+version+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')

def test_required_lexical_dependency_uses_real_qualification_not_forced_resolution(pre,native):
    q=pre['unknown_qualification']
    assert 'client' in q['lexical_unknowns'] and 'client' in q['lexically_attested_unknowns']
    assert q['lexical_attestations']['client'] and 'client' not in pre['unknowns']
    m=mapping(native,pre)
    footprint=editor.editorial_dependency_footprint(native)
    assert any(editor._dependency_occurrences(r['value'],'client') for r in footprint)
    assert m['can_expose_nondependent_draft'] and m['verified_fact'] is False

def test_missing_authority_context_remains_hold():
    p=build_brody_pre_reasoning_snapshot(user_message=BRIEF,language='fr')
    r=editor.compose_native_editorial(BRIEF,pre_reasoning_snapshot=p,
        operational_brief=contextual_operational_packet(),require_operational=True)
    assert r['status']=='HOLD' and 'PRE_REASONING_CONTRADICTIONS' in r['hold_reasons']
    assert not mapping(r,p)['can_expose_nondependent_draft']

@pytest.mark.parametrize('field',['selected_propositions','candidate_propositions'])
def test_malformed_dependency_surface_fails_closed(pre,native,field):
    r=copy.deepcopy(native);r[field]=None
    assert not mapping(r,pre)['can_expose_nondependent_draft']

def test_unmapped_word_remains_hold_without_deleting_trace(pre,native):
    p=debt(pre,'florvaxium');m=mapping(native,p)
    row=next(x for x in m['targets'] if x['target']=='florvaxium')
    assert row['status']=='UNMAPPED_UNRESOLVED' and row['canonical_status']=='UNRESOLVED'
    assert not m['can_expose_nondependent_draft']

@pytest.mark.parametrize('version',['V1','V2'])
def test_python_public_responder_normal_compact_preserves_scoped_debt(version,monkeypatch):
    import asyncio
    from apps.obsidia_api.routes import brody
    from apps.obsidia_api import brody_neural_generation_adapter as neural
    model_calls=[]
    def forbidden(**kwargs):
        model_calls.append(True);raise AssertionError('NO_MODEL')
    monkeypatch.setattr(neural,'propose_neural_response_candidate',forbidden)
    outputs=[]
    for compact in (False,True):
        req=brody.BrodyChatRequest(message=BRIEF,language='fr',editorial_version=version,compact=compact,
            allow_local_model=False,allow_provider=False,allow_memory_candidate=False)
        outputs.append(asyncio.run(brody.brody_chat(req)))
    for r in outputs:
        assert r['editorial_route_status']=='CONSULTATIVE_DRAFT_AVAILABLE',r.get('editorial_refusal_reasons')
        assert r['final_answer_source']=='BRODY_NATIVE_EDITORIAL_'+version
        assert r['editorial_artifact']['human_review_required'] is True
        assert r['editorial_artifact']['publication_permitted'] is False
        assert r['pre_reasoning_snapshot']['unknowns']==['redige','linkedin']
    assert not model_calls
    assert outputs[0]['editorial_artifact']==outputs[1]['editorial_artifact']
    a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    for compact,r in zip((False,True),outputs):
        (a/('DEPENDENCY_PUBLIC_'+version+'_'+str(compact)+'.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf-8')

@pytest.mark.parametrize('version',['V1','V2'])
def test_public_exposure_refuses_pipeline_hold_even_if_candidate_was_valid(native,pre,version):
    from apps.obsidia_api.brody_true_voice_adapter import expose_public_editorial_artifact
    from apps.obsidia_api.brody_real_response_pipeline import run_brody_real_response_pipeline
    from tests.integration_cognition.test_brody_public_editorial_responder import allowed_payload
    r=run_brody_real_response_pipeline(BRIEF,editorial_version=version,
        operational_brief=contextual_operational_packet(),require_operational=True)
    r['source']='PRE_REASONING_UNRESOLVED_SYMBOL';r['editorial_route_status']='HOLD'
    out=expose_public_editorial_artifact(allowed_payload(),pipeline_result=r,brief=BRIEF,editorial_version=version)
    assert out['editorial_route_status']=='HOLD' and 'editorial_artifact' not in out


@pytest.mark.parametrize('mutation',['policy','pre_write','missing_target','qualification_authority','qualification_unavailable'])
def test_missing_or_noncanonical_pre_boundary_never_exempts(pre,native,mutation):
    p=copy.deepcopy(pre)
    if mutation=='policy':p['reasoning_directive']['assertion_policy']='ASSERT_ALL'
    elif mutation=='pre_write':p['memory_write']=True
    elif mutation=='missing_target':p['reasoning_directive'].pop('resolution_targets')
    elif mutation=='qualification_unavailable':p['unknown_qualification']=None
    else:p['unknown_qualification']['decision_authority']='OTHER'
    assert not mapping(native,p)['can_expose_nondependent_draft']

def test_final_c275_missing_field_is_a_public_hold(monkeypatch):
    from apps.obsidia_api import brody_real_response_pipeline as pipeline
    original=pipeline.calibrate_pre_response
    def incomplete(**kwargs):
        r=original(**kwargs);r.pop('calibration_required');return r
    monkeypatch.setattr(pipeline,'calibrate_pre_response',incomplete)
    r=pipeline.run_brody_real_response_pipeline(BRIEF,operational_brief=contextual_operational_packet(),require_operational=True)
    assert r['source']=='C275_RESPONSE_CALIBRATION_REQUIRED'
    assert r['editorial_route_status']=='HOLD' and r['engine_status']=='BRODY_EDITORIAL_COMPOSITION_HOLD'

def test_same_platform_mention_in_subject_cannot_be_exempted(pre,native):
    r=copy.deepcopy(native);r['subject']['relations'][0]['objects'][0]['text']='linkedin'
    row=next(x for x in mapping(r,pre)['targets'] if x['target']=='linkedin')
    assert row['status']=='REQUIRED_UNRESOLVED'



def test_request_inflection_and_content_lemma_are_the_same_dependency(pre,native):
    r=copy.deepcopy(native);r['selected_propositions'][0]['relation']['verb_lemma']='rédiger'
    row=next(x for x in mapping(r,pre)['targets'] if x['target']=='redige')
    assert row['status']=='REQUIRED_UNRESOLVED' and row['dependency_paths']

def test_source_occurrence_offsets_survive_decomposed_accents():
    text='Re\u0301dige une réponse.'
    spans=editor._dependency_occurrences(text,'redige')
    assert spans==[(0,7)] and text[spans[0][0]:spans[0][1]]=='Re\u0301dige'


@pytest.mark.parametrize('version',['V1','V2'])
def test_reference_scope_qualifier_is_retained_but_not_fabricated_as_used(version):
    from tests.integration_cognition.native_editorial_capacity_support import BRIEF as REF
    r=editor.compose_native_editorial(REF,version=version)
    assert r['status']=='DRAFT_AVAILABLE',r['hold_reasons']
    assert 'ardennes' in r['pre_reasoning']['unknowns'] and 'ardennes' in r['subject']['actor']
    footprint=editor.editorial_dependency_footprint(r)
    assert not any(editor._dependency_occurrences(row['value'],'ardennes') for row in footprint)
    source=editor.editorial_dependency_footprint(r,include_source_context=True)
    assert any(editor._dependency_occurrences(row['value'],'ardennes') for row in source)
    # This is not a new exemption for geographic names at the public boundary.
    m=editor.map_editorial_resolution_dependencies(r,brief=REF,pre_reasoning_snapshot=r['pre_reasoning'])
    row=next(x for x in m['targets'] if x['target']=='ardennes')
    assert row['canonical_status']=='UNRESOLVED' and row['context_references']
    assert not m['can_expose_nondependent_draft']
