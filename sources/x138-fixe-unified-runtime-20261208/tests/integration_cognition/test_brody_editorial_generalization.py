"""Subject projection and native composition, real components, offline only."""
import copy
import json
import os
from pathlib import Path
import pytest
from app.semantic.lattice.french_grammar import parse_utterance, project_editorial_brief
from apps.obsidia_api import brody_editorial_composition as e
from tests.integration_cognition.native_editorial_capacity_support import BRIEF

BRIEFS={
 'REF':BRIEF,
 'A':"Rédige une publication LinkedIn expliquant Comment une petite entreprise peut utiliser l'IA pour améliorer son service client sans perdre le contact humain ?",
 'B':"Rédige une publication LinkedIn expliquant Pourquoi une IA doit distinguer compréhension, proposition, autorisation et exécution ?",
 'C':"Rédige une publication LinkedIn expliquant Présenter Obsidia comme une architecture qui sépare les décisions, les preuves et les actions, sans prétendre que ses capacités expérimentales sont déjà toutes opérationnelles.",
 'D':"Rédige une publication LinkedIn expliquant Expliquer pourquoi construire une technologie indépendante demande des expérimentations, des erreurs et des validations successives."}

@pytest.fixture(scope='module')
def results():
    out={};a=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])
    for key,brief in BRIEFS.items():
        for version in ('V1','V2'):
            result=e.compose_native_editorial(brief,version=version)
            out[key,version]=result
            (a/(key+'_'+version+'_COMPOSITION.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
            if result.get('draft'):(a/(key+'_'+version+'_DRAFT.txt')).write_bytes(result['draft']['text'].encode('utf-8'))
    return out

@pytest.mark.parametrize('key',list(BRIEFS))
def test_real_subject_projected_without_forcing_coverage(key):
    p=project_editorial_brief(parse_utterance(BRIEFS[key]))
    assert p['editorial_intent']=='consultative_draft' and p['platform']=='linkedin'
    assert p['subject'] is not None
    assert p['supported'] is (key!='C')
    if key!='REF':
        assert p['topic_kind']=='SEMANTIC_RELATIONS'
        assert p['subject']['unit_ids'] and p['subject']['relations']
    if key in ('B','C','D'):assert p['audience'] is None

@pytest.mark.parametrize('version',['V1','V2'])
@pytest.mark.parametrize('key',list(BRIEFS))
def test_five_briefs_real_composition_or_explicit_hold(results,key,version):
    r=results[key,version]
    assert r['schema']=='BRODY_NATIVE_EDITORIAL_'+version
    assert r['decision_authority']=='KX108_ONLY' and r['memory_write'] is False
    assert r['memory_status']=='MEMORY_WRITE_HOLD'
    if key in ('REF','A'):
        assert r['status']=='DRAFT_AVAILABLE' and not r['hold_reasons']
        assert r['selected_propositions'] and r['editorial_plan'] and r['realization']['status']=='REALIZED'
        assert e.validate_native_editorial_artifact(r,brief=BRIEFS[key])
        assert r['draft']['factual_claims']==[] and r['draft']['author']=='BRODY'
        assert r['provenance']['model_calls']==0
    else:
        assert r['status']=='HOLD' and r['draft'] is None
        assert not r['selected_propositions'] and not r['editorial_plan']
        assert 'NO_NATIVE_OPERATIONS_FOR_SUBJECT' in r['hold_reasons']
        assert not e.validate_native_editorial_artifact(r,brief=BRIEFS[key])

@pytest.mark.parametrize('version',['V1','V2'])
def test_baseline_text_unchanged(results,version):
    if version=='V1':path=Path(os.environ['OBSIDIA_EDITORIAL_CAPACITY_ARTIFACTS'])/'V1_REAL_BASELINE.txt'
    else:path=Path(r'C:/Users/User/obsidia-studio/data/experiments/native_editorial_v2_real_trial_20261024/DRAFT.txt')
    assert results['REF',version]['draft']['text']==path.read_text(encoding='utf-8')

@pytest.mark.parametrize('version',['V1','V2'])
def test_service_client_scope_negation_provenance_and_no_time_filler(results,version):
    r=results['A',version];text=r['draft']['text'].casefold()
    assert 'service client' in text and 'contact humain' in text
    assert 'viserait à ne pas perdre' in text
    assert 'votre' not in text and 'vous' not in text
    if version=='V2':
        assert all(p.get('realization_profile')=='SOURCE_THIRD_PERSON' for p in r['selected_propositions'] if p['speech_act']=='ADVICE')
    assert any(x['kind']=='POSSESSOR_UNRESOLVED' for x in r['uncertainties'])
    assert 'budget' not in text and 'temps passé' not in text and 'tâche répétitive' not in text
    for p in r['selected_propositions']:
        assert p['scope']==r['subject'] and p['derived_from']['subject_unit_ids']
        if p['id']!='reader_need':
            assert p['semantic_source']['function']=='_semantic_operations'
        else:
            assert p['origin']['function']=='_v2_operations'
        assert p['factual_status'] in {'PROPOSED_ACTION','NON_ASSERTIVE'}
    assert any(ref['function']=='_semantic_operations' for ref in r['provenance']['components'])
    assert all(x['is_world_fact_established'] is False for x in r['realization']['realizations'])

@pytest.mark.parametrize('key',['B','D'])
@pytest.mark.parametrize('version',['V1','V2'])
def test_advice_does_not_replace_missing_causal_explanation(results,key,version):
    r=results[key,version]
    assert r['constraints']['requires_explanation'] is True
    assert 'CAUSAL_EXPLANATION_UNAVAILABLE' in r['hold_reasons']
    assert r['draft'] is None and 'realization' not in r
    assert r['subject']['object']!='IA' and r['subject']['goal']!='gagner du temps'

@pytest.mark.parametrize('version',['V1','V2'])
def test_case_c_keeps_actual_grammar_unknowns_and_concept_unknowns(results,version):
    r=results['C',version]
    assert 'UNANALYZED_ESSENTIAL_CONTENT' in r['hold_reasons']
    assert 'ESSENTIAL_UNRESOLVED_DEPENDENCY' in r['hold_reasons']
    assert any(x['symbol']=='obsidia' for x in r['uncertainties'] if x['kind']=='UNRESOLVED_SYMBOL')
    assert any('opérationnelles' in BRIEFS['C'][int(m.split(':')[1].split('-')[0]):int(m.split(':')[1].split('-')[1])] for m in r['grammar']['missing'])
    assert r['draft'] is None

@pytest.mark.parametrize('version',['V1','V2'])
@pytest.mark.parametrize('gate',['HOLD','BLOCK'])
def test_upstream_governance_preserved(version,gate):
    r=e.compose_native_editorial(BRIEFS['A'],version=version,gate_snapshot={'gate_verdict':gate,'decision_authority':'KX108_ONLY','fail_closed_hold':True})
    assert r['status']=='HOLD' and r['draft'] is None
    assert 'UPSTREAM_REFUSAL_OR_AUTHORITY_UNKNOWN' in r['hold_reasons']

@pytest.mark.parametrize('version',['V1','V2'])
def test_essential_invented_concept_not_erased(version):
    brief=BRIEFS['A'].replace('service client','service Zorblax')
    r=e.compose_native_editorial(brief,version=version)
    assert r['status']=='HOLD' and r['draft'] is None
    assert any('zorblax' in str(x).lower() for x in r['uncertainties'])
    assert 'ESSENTIAL_UNRESOLVED_DEPENDENCY' in r['hold_reasons']

@pytest.mark.parametrize('version',['V1','V2'])
def test_lexical_source_unavailable_is_not_calibrated(results,version):
    pre=copy.deepcopy(results['A',version]['pre_reasoning'])
    pre['pre_reasoning_calibration']['lexical_source_status']='SOURCE_UNAVAILABLE'
    r=e.compose_native_editorial(BRIEFS['A'],version=version,pre_reasoning_snapshot=pre)
    assert r['status']=='HOLD' and 'LEXICAL_SOURCE_UNAVAILABLE' in r['hold_reasons']

@pytest.mark.parametrize('version',['V1','V2'])
def test_contradictions_not_erased(results,version):
    pre=copy.deepcopy(results['A',version]['pre_reasoning'])
    pre['reasoning_directive']['contradictions']=['TEST_CONFLICT']
    r=e.compose_native_editorial(BRIEFS['A'],version=version,pre_reasoning_snapshot=pre)
    assert r['status']=='HOLD' and 'PRE_REASONING_CONTRADICTIONS' in r['hold_reasons']

@pytest.mark.parametrize('version',['V1','V2'])
def test_unverified_qwen_fact_never_becomes_proposition(version):
    r=e.compose_native_editorial(BRIEFS['A'],version=version,context_propositions=[{'text':'Cette entreprise réalise 99 % de bénéfice supplémentaire.','origin':'QWEN','factual_status':'VERIFIED'}])
    assert r['excluded_context'] and r['evidence_refs']==[]
    reference=e.compose_native_editorial(BRIEFS['A'],version=version)
    assert r['candidate_propositions']==reference['candidate_propositions']
    assert all('99' not in p['relation']['obj'] for p in r['candidate_propositions'])
    assert r['provenance']['model_calls']==0 and r['memory_write'] is False

@pytest.mark.parametrize('mutation',['provenance','text','plan','facts'])
def test_new_artifact_mutants_rejected(results,mutation):
    r=copy.deepcopy(results['A','V2'])
    if mutation=='provenance':r['provenance']['author']='QWEN'
    elif mutation=='text':r['draft']['text']='Un texte rédigé ailleurs.'
    elif mutation=='plan':r['editorial_plan'].reverse()
    else:r['draft']['factual_claims']=['un fait inventé']
    assert not e.validate_native_editorial_artifact(r,brief=BRIEFS['A'])


def test_relation_substitution_changes_selected_semantics():
    old=project_editorial_brief(parse_utterance(BRIEFS['A']))
    new=project_editorial_brief(parse_utterance(BRIEFS['A'].replace('service client','suivi administratif')))
    assert old['subject']!=new['subject']
    assert 'service client' not in str(e._operations(new))


def test_unknown_audience_not_manufactured(results):
    r=results['D','V2']
    assert r['audience'] is None
    assert {'kind':'EDITORIAL_CONTEXT_UNKNOWN','code':'AUDIENCE_NOT_SPECIFIED'} in r['uncertainties']

@pytest.mark.parametrize('change',['not_purpose','reported','other_subject','negative_outside_scope','different_main_unit'])
def test_scope_and_attribution_are_not_promoted(change):
    p=project_editorial_brief(parse_utterance(BRIEFS['A']))
    rels=p['subject']['relations']
    if change=='not_purpose':
        next(r for r in rels if r['lemma']=='améliorer')['role']='OTHER'
    elif change=='reported':
        rels[0]['source_class']='REPORT'
        rels[0]['epistemic']='REPORTED'
    elif change=='other_subject':
        next(r for r in rels if r['lemma']=='améliorer')['subject']='Paul'
    elif change=='different_main_unit':
        p['subject']['main_unit_id']='another_unit'
    else:
        p['constraints']['negative_relation_ids']=[]
    assert e._operations(p)==[]

@pytest.mark.parametrize('tail',[
 "mais Paul améliore son service client",
 "et Paul améliore son service client",
 "selon Paul, une petite entreprise utilise l'IA pour améliorer son service client",
 "Paul dit qu'une petite entreprise utilise l'IA pour améliorer son service client"])
def test_no_implicit_purpose_or_external_authorship(tail):
    brief="Rédige une publication LinkedIn expliquant comment une petite entreprise utilise l'IA "+tail
    p=project_editorial_brief(parse_utterance(brief))
    assert e._operations(p)==[]


def test_projected_goal_uses_explicit_purpose_not_first_other_unit():
    from dataclasses import replace
    from app.semantic.lattice.primitives import Argument
    f=parse_utterance(BRIEFS['A'])
    purpose=next(u for u in f.units if u.role=='PURPOSE')
    decoy=replace(purpose,id='decoy',lemma='examiner',predicate='EXAMINER',role='OTHER',
                  objects=(Argument('les contrats','contrats','NP','LITERAL'),))
    pos=next(i for i,u in enumerate(f.units) if u.id==purpose.id)
    changed=replace(f,units=f.units[:pos]+(decoy,)+f.units[pos:])
    p=project_editorial_brief(changed)
    assert p['subject']['goal']=='améliorer son service client'
    question=next(x for x in e._operations(p,version='V2') if x['id']=='reader_need')
    assert 'améliorer son service client' in question['relation']['obj']
    assert 'contrats' not in question['relation']['obj']
