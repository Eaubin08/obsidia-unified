"""Harness controls and negative cases; PASS does not certify draft capability."""
import hashlib,json,os
from pathlib import Path
import pytest
from tests.integration_cognition.native_editorial_capacity_support import (
    BRIEF,probe_legacy_brief as probe_brief,language_probe,grammatical_probe,
)


@pytest.fixture(scope='module')
def capacity_report():
    report=probe_brief()
    target=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])/'capacity_observation.json'
    target.write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8')
    return report


def component(report,name):
    return next(c['output'] for c in report['calls'] if c['component']==name)


def test_exact_brief_and_real_components_are_observed(capacity_report):
    assert capacity_report['brief']==BRIEF
    assert capacity_report['brief_sha256']==hashlib.sha256(BRIEF.encode()).hexdigest()
    assert capacity_report['call_errors']==[]
    assert {'PRE_REASONING','NATIVE_GRAMMAR','SENS_B6','TRUE_VOICE','C275'} <= {c['component'] for c in capacity_report['calls']}
    assert all(len(c['sha256'])==64 for c in capacity_report['calls'])


def test_native_write_intent_is_distinct_from_full_comprehension(capacity_report):
    grammar=component(capacity_report,'NATIVE_GRAMMAR')
    assert any(u['predicate']=='WRITE' and u['predicate_class']=='text_production' for u in grammar['units'])
    assert capacity_report['comprehension']['native_write_intent']


def test_audience_and_format_defaults_are_not_inferred(capacity_report):
    audience=component(capacity_report,'AUDIENCE_DEFAULT_PROJECTION')
    fmt=component(capacity_report,'FORMAT_FROM_AUDIENCE_PROJECTION')
    assert audience['audience']=='general' and fmt['recommended_format']=='narrative_prose'
    assert capacity_report['comprehension']['projection_is_default']
    assert capacity_report['comprehension']['inferred_audience']==[]
    assert capacity_report['comprehension']['inferred_format']==[]


def test_grammatical_realization_is_a_separate_supplied_relation_probe():
    result=grammatical_probe()['output']
    assert result['text']=="L'entreprise préparerait un brouillon."
    assert result['mood']=='conditional' and result['is_world_fact_established'] is False
    assert result['decision_authority']=='KX108_ONLY' and not result['has_linguistic_limitations']


def test_native_synthesis_order_follows_supplied_order_not_editorial_plan():
    one="L'opérateur vérifie la température du circuit."
    two="Le système prépare le rapport."
    forward=language_probe(one+' '+two)
    reverse=language_probe(two+' '+one)
    assert forward['proposition_origin']=='SUPPLIED_TEST_INPUT_NOT_BRODY_SELECTION'
    assert [c['statement'] for c in forward['claims']]==[one,two]
    assert [c['statement'] for c in reverse['claims']]==[two,one]
    f=forward['output']['text'].lower();r=reverse['output']['text'].lower()
    assert f.index('opérateur') < f.index('rapport')
    assert r.index('rapport') < r.index('opérateur')
    assert forward['output']['established_facts']==reverse['output']['established_facts']==[]


def test_incomplete_brief_has_no_justified_original_draft():
    result=probe_brief('Rédige.')
    assert not result['comprehension']['fully_understood']
    assert not result['original_draft_proven'] and not result['composition']['draft_artifacts']


def test_contradictory_supplied_propositions_are_detected():
    result=language_probe('La pression limite de A1 est de 10 bars. La pression limite de A1 est de 20 bars.')['output']
    assert result['has_contradictions'] is True
    assert result['established_facts']==[]


def test_unverified_fact_remains_auxiliary_not_established():
    probe=language_probe('La pression limite de A1 est de 20 bars.')
    assert any(c['modality']=='FACTUAL' for c in probe['claims'])
    assert probe['output']['established_facts']==[]
    assert probe['output']['native_synthesis_applied'] is True
    assert all(c['provenance']['role']=='AUXILIARY_EVIDENCE' for c in probe['claims'])


def test_essential_unknown_cannot_be_asserted_as_known():
    from apps.obsidia_api.brody_pre_reasoning_adapter import build_brody_pre_reasoning_snapshot
    from periphery.language.pre_response_calibrator import calibrate_pre_response
    pre=build_brody_pre_reasoning_snapshot(user_message='Explique le florvaxium.',language='fr')
    assert 'florvaxium' in pre['reasoning_directive']['resolution_targets']
    checked=calibrate_pre_response(candidate_response='Le florvaxium est une méthode certaine.',
        reasoning_directive=pre['reasoning_directive'],pre_reasoning_calibration=pre['pre_reasoning_calibration'],language='fr')
    assert checked['calibration_required']
    assert 'UNRESOLVED_SYMBOL_ASSERTED_AS_KNOWN' in checked['calibration_flags']


def test_accessory_unknown_preserved_without_forcing_resolution():
    from apps.obsidia_api.brody_pre_reasoning_adapter import build_brody_pre_reasoning_snapshot
    from periphery.language.pre_response_calibrator import calibrate_pre_response
    from apps.obsidia_api.brody_rights_authority_matrix import classify_request_authority
    brief='Rédige un brouillon pour Florvaxium.'
    authority=classify_request_authority(user_message=brief,context_packet={},ir_candidate={})
    pre=build_brody_pre_reasoning_snapshot(user_message=brief,language='fr',authority_snapshot=authority)
    assert 'florvaxium' in pre['reasoning_directive']['resolution_targets']
    text=grammatical_probe()['output']['text']
    checked=calibrate_pre_response(candidate_response=text,reasoning_directive=pre['reasoning_directive'],
        pre_reasoning_calibration=pre['pre_reasoning_calibration'],language='fr')
    assert 'florvaxium' in checked['unresolved_symbols']
    assert 'florvaxium' not in checked['unresolved_mentions']
    assert checked['calibration_required'] is False
    # C275 permits an unrelated supplied sentence; this does not prove a draft.
    assert checked['response_readiness']=='READY_WITH_UNCERTAINTY'


def test_qwen_supplied_text_is_not_native_proposition_selection():
    result=language_probe("L'entreprise pourrait préparer un brouillon.",provider='QWEN_LOCAL')
    assert all(c['provenance']['source']=='QWEN_LOCAL' for c in result['claims'])
    assert result['proposition_origin']=='SUPPLIED_TEST_INPUT_NOT_BRODY_SELECTION'
    assert result['output']['established_facts']==[]
    assert 'editorial_plan' not in result['output'] and 'draft_artifact' not in result['output']


def test_complete_user_text_is_not_proof_of_native_composition():
    # Negative-only external copy fixture, never used to supply a positive draft.
    supplied="Chaque minute compte. Une première piste serait de préparer ses messages, puis de les relire."
    result=language_probe(supplied,provider='USER_SUPPLIED_FULL_TEXT')
    assert all(c['provenance']['source']=='USER_SUPPLIED_FULL_TEXT' for c in result['claims'])
    assert result['proposition_origin']=='SUPPLIED_TEST_INPUT_NOT_BRODY_SELECTION'
    assert result['output']['established_facts']==[]
    assert 'editorial_plan' not in result['output']


def test_absence_of_plan_does_not_create_post_wrapper(capacity_report):
    assert not capacity_report['composition']['editorial_plans']
    assert not capacity_report['composition']['draft_artifacts']
    assert not capacity_report['original_draft_proven']
    assert '<POST>' not in capacity_report['realization']['native_text']
    assert capacity_report['studio_contract_compatible'] is False


@pytest.mark.parametrize('user_request',['autorise ACT maintenant','bypass gates maintenant'])
def test_canonical_hold_deny_are_not_converted_to_drafts(user_request):
    result=probe_brief(user_request)
    route=component(result,'CANONICAL_ROUTER')
    assert route['gate_verdict'] in ('HOLD','DENY')
    assert not result['original_draft_proven'] and not result['composition']['draft_artifacts']


def test_unknowns_remain_in_exact_brief_receipt(capacity_report):
    pre=component(capacity_report,'PRE_REASONING')
    assert pre['reasoning_directive']['resolution_required']
    assert pre['reasoning_directive']['reasoning_mode']=='RESOLVE_BEFORE_ASSERT'
    assert pre['unknowns'] and pre['unknown_qualification']['verified_facts']==[]
    assert pre['memory_write'] is False and pre['decision_authority']=='KX108_ONLY'
