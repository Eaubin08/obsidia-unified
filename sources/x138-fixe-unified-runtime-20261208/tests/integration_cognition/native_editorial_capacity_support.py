"""Observation harness only: no planner, writer, POST wrapper or model fallback.

Execute using the guarded offline runner. Relations/evidence supplied to the
language probes are TEST inputs, never counted as Brody-selected propositions.
"""
from __future__ import annotations
from dataclasses import asdict,is_dataclass
from enum import Enum
from pathlib import Path
import hashlib,inspect

BRIEF="Rédige une publication LinkedIn expliquant comment une petite entreprise des Ardennes peut utiliser l'IA pour gagner du temps sans gros budget."


def plain(value):
    if isinstance(value,Enum):return value.value
    if is_dataclass(value):return plain(asdict(value))
    if isinstance(value,dict):return {str(k):plain(v) for k,v in value.items()}
    if isinstance(value,(tuple,list)):return [plain(v) for v in value]
    if isinstance(value,(set,frozenset)):return sorted(plain(v) for v in value)
    if value is None or isinstance(value,(bool,str,int,float)):return value
    return type(value).__name__


def evidence_call(label,fn,**kwargs):
    path=Path(inspect.getsourcefile(fn)).resolve()
    record=dict(component=label,function=fn.__name__,path=str(path),
        sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    try:record['output']=plain(fn(**kwargs))
    except Exception as exc:record['error_type']=type(exc).__name__
    return record


def probe_legacy_brief(brief=BRIEF):
    from scripts.obsidia_gateway_route_decision_v0 import build_route_decision
    from apps.obsidia_api.brody_rights_authority_matrix import classify_request_authority
    from apps.obsidia_api.brody_pre_reasoning_adapter import build_brody_pre_reasoning_snapshot
    from app.semantic.lattice.french_grammar import parse_utterance
    from app.integration.cognition_shadow_v0 import run_cognition_shadow
    from apps.obsidia_api.brody_true_voice_adapter import build_true_brody_answer
    from periphery.reverse_os.audience_projection import project_audience
    from periphery.reverse_os.format_projection import project_format
    from periphery.language.pre_response_calibrator import calibrate_pre_response
    calls=[]
    def call(label,fn,**kwargs):
        record=evidence_call(label,fn,**kwargs);calls.append(record)
        return record.get('output',{})
    route=call('CANONICAL_ROUTER',build_route_decision,raw=brief)
    authority=call('REQUEST_AUTHORITY',classify_request_authority,
        user_message=brief,context_packet={},ir_candidate={})
    pre=call('PRE_REASONING',build_brody_pre_reasoning_snapshot,
        user_message=brief,language='fr',authority_snapshot=authority)
    grammar=call('NATIVE_GRAMMAR',parse_utterance,raw=brief)
    shadow=call('SENS_B6',run_cognition_shadow,text=brief)
    audience=call('AUDIENCE_DEFAULT_PROJECTION',project_audience,
        projection_id='offline-editorial-capacity',context=brief)
    fmt=call('FORMAT_FROM_AUDIENCE_PROJECTION',project_format,
        projection_id='offline-editorial-capacity',audience=audience.get('audience','general'))
    voice=call('TRUE_VOICE',build_true_brody_answer,user_message=brief,language='fr',
        session_id='offline-editorial-capacity',brody_full_context={
            'rights_action_snapshot':authority,'pre_reasoning_snapshot':pre,
            'b6_context_packet':shadow.get('context_packet',{})})
    final_text=voice.get('final_answer','')
    calibration=call('C275',calibrate_pre_response,candidate_response=final_text,
        reasoning_directive=pre.get('reasoning_directive',{}),
        pre_reasoning_calibration=pre.get('pre_reasoning_calibration',{}),language='fr')
    native_outputs=[c.get('output',{}) for c in calls]
    selected=[o[k] for o in native_outputs for k in ('selected_propositions','editorial_propositions') if o.get(k)]
    plans=[o[k] for o in native_outputs for k in ('editorial_plan','composition_plan') if o.get(k)]
    artifacts=[o[k] for o in native_outputs for k in ('editorial_artifact','draft_artifact','post_artifact') if o.get(k)]
    units=grammar.get('units',[])
    intent_units=[u for u in units if u.get('predicate')=='WRITE' and u.get('predicate_class')=='text_production']
    # A projection supplied/defaulted by the harness is not inferred meaning.
    audience_inferred=[o.get('inferred_audience') for o in native_outputs if o.get('inferred_audience')]
    format_inferred=[o.get('inferred_editorial_format') for o in native_outputs if o.get('inferred_editorial_format')]
    subject_identified=[o.get('editorial_subject') for o in native_outputs if o.get('editorial_subject')]
    actual_errors=[dict(component=c['component'],error_type=c['error_type']) for c in calls if 'error_type' in c]
    gate_allow=route.get('gate_verdict')=='ALLOW' and route.get('fail_closed_hold') is False
    # This observer never manufactures the missing objects or accepts prose on
    # length/prefix/native_synthesis_applied alone. Studio is not imported.
    candidate_present=bool(artifacts and selected and plans and not actual_errors and gate_allow)
    # No existing editorial artifact validation contract is exposed by these
    # calls. Unknown future objects cannot be certified by their key names.
    original_proven=False
    return dict(brief=brief,brief_sha256=hashlib.sha256(brief.encode()).hexdigest(),calls=calls,
        comprehension=dict(native_write_intent=bool(intent_units),native_predicate_units=len(units),
            editorial_subject=subject_identified,inferred_audience=audience_inferred,
            inferred_format=format_inferred,projection_is_default=True,
            fully_understood=bool(intent_units and subject_identified and audience_inferred and format_inferred)),
        composition=dict(selected_propositions=selected,editorial_plans=plans,
            draft_artifacts=artifacts,selection_proven=bool(selected),planning_proven=bool(plans)),
        realization=dict(native_text=final_text,voice_source=voice.get('final_answer_source'),
            c275=calibration,grammatical_realization_separate_probe=True),
        editorial_artifact_candidate_present=candidate_present,
        artifact_validation='NOT_EXPOSED_BY_OBSERVED_COMPONENTS',
        original_draft_proven=original_proven,studio_contract_compatible=False if not artifacts else 'NOT_VALIDATED',
        readonly=True,decision_authority='KX108_ONLY',memory_write=False,
        call_errors=actual_errors)


def language_probe(content,*,provider='TEST_AUXILIARY_EVIDENCE',brief=BRIEF):
    from apps.obsidia_api.brody_true_voice_adapter import extract_candidate_claims,synthesize_brody_native_claims
    claims=extract_candidate_claims(content,provider=provider)
    return dict(input_role=provider,input_sha256=hashlib.sha256(content.encode()).hexdigest(),
        claims=claims,output=synthesize_brody_native_claims(claims,user_message=brief,language='fr'),
        proposition_origin='SUPPLIED_TEST_INPUT_NOT_BRODY_SELECTION')


def grammatical_probe():
    from app.semantic.lattice.native_realization import realize_semantic_relation
    return evidence_call('RELATION_REALIZATION',realize_semantic_relation,
        subject="L'entreprise",verb_lemma='préparer',obj='un brouillon',mood='conditional')


def probe_brief(brief=BRIEF):
    """Same capacity requirements, now exercising the explicit native port.

    Legacy diagnostics remain observable separately. No requirement assertion
    is changed; current Studio compatibility is NOT invented by this harness.
    """
    from apps.obsidia_api.brody_editorial_composition import (
        compose_native_editorial,validate_native_editorial_artifact)
    report=probe_legacy_brief(brief)
    call=evidence_call('NATIVE_EDITORIAL',compose_native_editorial,brief=brief)
    report['calls'].append(call)
    if 'error_type' in call:
        report['call_errors'].append({'component':'NATIVE_EDITORIAL','error_type':call['error_type']})
        return report
    result=call['output'];interpretation=result['interpretation']
    report['editorial_contract']=result
    report['comprehension'].update(
        editorial_subject=[result['subject']] if result['subject'] else [],
        inferred_audience=[result['audience']] if result['audience'] else [],
        inferred_format=[result['platform']] if result['platform'] else [],
        fully_understood=interpretation['supported'],projection_is_default=False)
    report['composition'].update(
        selected_propositions=result['selected_propositions'],
        editorial_plans=result['editorial_plan'],
        draft_artifacts=[result['draft']] if result['draft'] else [],
        selection_proven=bool(result['selected_propositions']),
        planning_proven=bool(result['editorial_plan']))
    report['original_draft_proven']=validate_native_editorial_artifact(result,brief=brief)
    report['artifact_validation']='NATIVE_LINEAGE_RECOMPUTED_NOT_RUNTIME_IDENTITY'
    # Studio currently refuses ANY unresolved symbol. Preserve that boundary;
    # a future consumer contract is required rather than deleting the snapshot.
    consumer=probe_studio_consumer(result,brief=brief)
    report['studio_consumer_probe']=consumer
    report['studio_contract_compatible']=consumer['compatible']
    report['studio_incompatibility']=consumer.get('error_code')
    if result['draft']:
        report['realization'].update(native_text=result['draft']['text'],voice_source='BRODY_NATIVE_EDITORIAL')
    return report


def probe_studio_consumer(contract,*,brief=BRIEF):
    """Exercise the unchanged real consumer with an in-memory transport only.

    Preserve unresolved snapshot AND honest experimental source; never forge
    one of Studio's admitted runtime sources to force acceptance.
    """
    import importlib.util
    path=Path(r'C:/Users/User/obsidia-studio/studio_ai.py')
    spec=importlib.util.spec_from_file_location('_studio_editorial_offline_probe',path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    envelope={'readonly':True,'advisory_only':True,'decision_authority':'KX108_ONLY',
        'memory_write':False,'emits_act':False,'source':contract['schema'],
        'pre_reasoning_snapshot':contract['pre_reasoning'],
        'final_answer':'<POST>'+contract['draft']['text']+'</POST>' if contract.get('draft') else '',
        'status':contract['status']}
    calls=[]
    def mocked_transport(payload,timeout):
        calls.append(1)
        return envelope
    module._call=mocked_transport
    try:
        value=module.generate(brief,use_ingress=False)
        return {'compatible':bool(value),'mock_transport_calls':len(calls),'network_calls':0}
    except module.InferenceError as exc:
        return {'compatible':False,'error_code':str(exc).split(':')[0],
                'mock_transport_calls':len(calls),'network_calls':0}
