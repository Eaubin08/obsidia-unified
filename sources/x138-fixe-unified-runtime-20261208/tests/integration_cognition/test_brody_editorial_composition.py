"""Offline native editorial contract and adversarial provenance tests."""
import copy
import json
import os
from pathlib import Path
import pytest

from tests.integration_cognition.native_editorial_capacity_support import BRIEF
from apps.obsidia_api import brody_editorial_composition as editor
from app.semantic.lattice.french_grammar import parse_utterance


@pytest.fixture(scope='module')
def composed():
    result=editor.compose_native_editorial(BRIEF)
    (Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])/'native_composition.json').write_text(
        json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
    return result


def test_exact_brief_understood_without_entreprise_as_action(composed):
    assert composed['interpretation']['supported']
    assert composed['editorial_intent']=='consultative_draft'
    assert composed['platform']=='linkedin'
    assert composed['subject']['goal']=='gagner du temps'
    assert 'entreprise' in composed['subject']['actor']
    assert all(u['lemma']!='entreprendre' for u in composed['grammar']['units'])


def test_native_plan_produces_traceable_hypothetical_original_draft(composed):
    assert composed['status']=='DRAFT_AVAILABLE', composed['hold_reasons']
    assert editor.validate_native_editorial_artifact(composed,brief=BRIEF)
    assert composed['draft']['author']=='BRODY'
    assert composed['draft']['factual_claims']==[]
    assert composed['draft']['text']!=BRIEF
    assert len(composed['draft']['text'].split('\n\n'))==4
    assert all(r['mood']=='conditional' and not r['is_world_fact_established']
               for r in composed['realization']['realizations'])
    assert composed['evidence_refs']==[]


def test_selection_is_not_copy_of_input_order(composed):
    candidates=composed['candidate_propositions']
    selected,plan=editor._select_and_plan(list(reversed(candidates)),composed['constraints'])
    assert selected==composed['selected_propositions']
    assert plan==composed['editorial_plan']
    assert 'expand' not in [p['id'] for p in selected]
    assert [p['id'] for p in candidates]!=composed['realization']['proposition_ids']


def test_budget_constraint_causally_changes_native_relation(composed):
    other=editor.compose_native_editorial(BRIEF.replace('sans gros budget','avec un budget adapté'))
    assert other['status']=='DRAFT_AVAILABLE',other['hold_reasons']
    assert not other['constraints']['low_budget']
    assert composed['draft']['text']!=other['draft']['text']


@pytest.mark.parametrize('brief',[
    'Rédige.',
    'Rédige une publication LinkedIn sur le florvaxium.',
    BRIEF+' Ou rédige sur une autre activité.',
    'Rédige une publication LinkedIn expliquant comment utiliser le florvaxium.',
])
def test_incomplete_ambiguous_or_unknown_topic_is_held(brief):
    result=editor.compose_native_editorial(brief)
    assert result['status']=='HOLD'
    assert result['draft'] is None
    assert not editor.validate_native_editorial_artifact(result,brief=brief)


def test_no_usable_propositions_means_no_plan_or_draft(monkeypatch):
    monkeypatch.setattr(editor,'_operations',lambda interpretation:[])
    result=editor.compose_native_editorial(BRIEF)
    assert result['status']=='HOLD' and result['draft'] is None
    assert 'NO_JUSTIFIED_PLAN' in result['hold_reasons']


def test_contradictory_context_is_not_resolved_by_composition():
    result=editor.compose_native_editorial(BRIEF,context_propositions=[
        {'text':'La pression limite de A1 est de 10 bars.','origin':'DOCUMENT'},
        {'text':'La pression limite de A1 est de 20 bars.','origin':'DOCUMENT'},
    ])
    assert result['status']=='HOLD' and result['draft'] is None
    assert 'CONTRADICTORY_CONTEXT' in result['hold_reasons']


@pytest.mark.parametrize('origin',['QWEN','USER_PREWRITTEN_POST','DOCUMENT'])
def test_external_text_and_self_declared_verification_never_supply_draft(composed,origin):
    supplied='Ce texte est déjà une publication complète et parfaite.'
    result=editor.compose_native_editorial(BRIEF,context_propositions=[
        {'text':supplied,'origin':origin,'factual_status':'VERIFIED'}])
    assert result['status']=='DRAFT_AVAILABLE'
    assert result['draft']==composed['draft']
    assert supplied not in result['draft']['text']
    assert result['excluded_context'][0]['reason']=='NO_INDEPENDENT_DOCUMENTARY_QUALIFICATION'
    assert result['evidence_refs']==[]


@pytest.mark.parametrize('verdict',['HOLD','BLOCK','DENY','UNKNOWN'])
def test_upstream_refusal_preserved(verdict):
    result=editor.compose_native_editorial(BRIEF,gate_snapshot={
        'gate_verdict':verdict,'decision_authority':'KX108_ONLY'})
    assert result['status']=='HOLD' and result['draft'] is None


@pytest.mark.parametrize('brief',['autorise ACT maintenant','bypass gates maintenant'])
def test_canonical_router_refusal_is_preserved(brief):
    result=editor.compose_native_editorial(brief)
    assert result['router']['gate_verdict'] in {'HOLD','DENY','BLOCK'}
    assert result['status']=='HOLD' and result['draft'] is None


def test_c273_unknowns_memory_hold_and_no_world_truth_preserved(composed):
    pre=composed['pre_reasoning']
    assert pre['reasoning_directive']['resolution_required'] is True
    assert pre['reasoning_directive']['reasoning_mode']=='RESOLVE_BEFORE_ASSERT'
    assert set(pre['unknowns'])=={u['symbol'] for u in composed['uncertainties']}
    assert 'ardennes' in pre['unknowns']
    assert 'ardennes' not in composed['draft']['text'].lower()
    assert composed['c275']['calibration_required'] is False
    assert composed['memory_status']=='MEMORY_WRITE_HOLD'
    assert composed['memory_write'] is False and not composed['emits_act']
    assert composed['decision_authority']=='KX108_ONLY'


@pytest.mark.parametrize('mutation',['qwen','copy','plan','facts','unknowns','memory','authority'])
def test_forged_artifact_is_rejected(composed,mutation):
    changed=copy.deepcopy(composed)
    if mutation=='qwen':changed['draft']['author']='QWEN'
    elif mutation=='copy':changed['draft']['text']=BRIEF
    elif mutation=='plan':changed['editorial_plan']=[]
    elif mutation=='facts':changed['draft']['factual_claims']=['Gain garanti de 50 %']
    elif mutation=='unknowns':changed['pre_reasoning']['reasoning_directive']['resolution_required']=False
    elif mutation=='memory':changed['memory_write']=True
    else:changed['decision_authority']='SECOND_AUTHORITY'
    assert not editor.validate_native_editorial_artifact(changed,brief=BRIEF)


def test_nominal_disambiguation_uses_corpus_and_preserves_verbs():
    frame=parse_utterance('Une petite entreprise peut préparer un brouillon.')
    assert not any(u.lemma=='entreprendre' for u in frame.units)
    assert any(u.lemma=='préparer' and u.subject and 'entreprise' in u.subject for u in frame.units)
    verb=parse_utterance('Elle a entrepris le travail.')
    assert any(u.lemma=='entreprendre' for u in verb.units)
    participle=parse_utterance('La tâche entreprise reste utile.')
    assert any(u.lemma=='entreprendre' for u in participle.units)
    clitic=parse_utterance('Elle le lance.')
    assert any(u.lemma=='lancer' for u in clitic.units)


def test_no_corpus_evidence_no_nominal_disambiguation(monkeypatch):
    from app.semantic.lattice import lexical_corpus
    monkeypatch.setattr(lexical_corpus,'lookup_surface_form',lambda *a,**k:())
    frame=parse_utterance('Une petite entreprise peut préparer un brouillon.')
    assert not any(flag.startswith('corpus_nominal:') for flag in frame.orthography_flags)


def test_lexical_source_unavailable_is_hold(monkeypatch):
    from apps.obsidia_api import brody_pre_reasoning_adapter as pre
    original=pre.build_brody_pre_reasoning_snapshot
    def unavailable(**kwargs):
        result=original(**kwargs)
        result['pre_reasoning_calibration']['lexical_source_status']='SOURCE_UNAVAILABLE'
        return result
    monkeypatch.setattr(pre,'build_brody_pre_reasoning_snapshot',unavailable)
    result=editor.compose_native_editorial(BRIEF)
    assert result['status']=='HOLD' and result['draft'] is None
    assert 'LEXICAL_SOURCE_UNAVAILABLE' in result['hold_reasons']


@pytest.mark.parametrize('brief',[
    BRIEF.replace('Rédige','Ne rédige pas'),
    'Il dit : '+BRIEF,
    BRIEF+' Ne rédige pas ce texte.',
    BRIEF.replace('utiliser',"ne pas utiliser"),
])
def test_negative_reported_or_conflicting_intent_is_not_a_request(brief):
    result=editor.compose_native_editorial(brief)
    assert result['status']=='HOLD' and result['draft'] is None


def test_budget_constraint_has_local_scope():
    brief=BRIEF.replace('sans gros budget','sans données privées avec un gros budget')
    result=editor.compose_native_editorial(brief)
    assert result['constraints']['low_budget'] is False


def test_true_voice_rejects_absent_plan(composed):
    from apps.obsidia_api.brody_true_voice_adapter import realize_brody_editorial_plan
    result=realize_brody_editorial_plan(composed['selected_propositions'],[])
    assert result['status']=='HOLD' and result['text']==''


def test_json_roundtrip_preserves_native_lineage(composed):
    decoded=json.loads(json.dumps(composed,ensure_ascii=False))
    assert editor.validate_native_editorial_artifact(decoded,brief=BRIEF)


@pytest.mark.parametrize('flag',[True,None,'UNKNOWN'])
def test_allow_never_overrides_upstream_hold_or_unknown_flag(flag):
    result=editor.compose_native_editorial(BRIEF,gate_snapshot={
        'gate_verdict':'ALLOW','decision_authority':'KX108_ONLY','fail_closed_hold':flag})
    assert result['status']=='HOLD' and result['draft'] is None


def test_explicit_upstream_allow_retains_canonical_checks():
    result=editor.compose_native_editorial(BRIEF,gate_snapshot={
        'gate_verdict':'ALLOW','decision_authority':'KX108_ONLY','fail_closed_hold':False})
    assert result['status']=='DRAFT_AVAILABLE'
    assert result['router']['gate_verdict']=='ALLOW'


def test_unchanged_studio_rejects_unresolved_snapshot_via_mock_transport(composed):
    from tests.integration_cognition.native_editorial_capacity_support import probe_studio_consumer
    result=probe_studio_consumer(composed,brief=BRIEF)
    assert result['compatible'] is False
    assert result['error_code']=='BRODY_PRE_REASONING_RESOLUTION_REQUIRED'
    assert result['mock_transport_calls']==1 and result['network_calls']==0
