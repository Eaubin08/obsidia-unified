"""Offline grammatical scope, native sentence lineage and causal boundaries."""
import copy
import hashlib
from dataclasses import replace
import pytest
from app.semantic.lattice.french_grammar import parse_utterance, project_editorial_brief
from app.semantic.lattice.language_flow_projection import project_causal_flows
from apps.obsidia_api import brody_editorial_composition as e
from apps.obsidia_api.brody_true_voice_adapter import realize_brody_editorial_plan
from tests.integration_cognition.test_brody_editorial_generalization import BRIEFS

@pytest.fixture(scope='module')
def pair():
    return {v:e.compose_native_editorial(BRIEFS['A'],version=v) for v in ('V1','V2')}

@pytest.mark.parametrize('version',['V1','V2'])
def test_source_case_and_possessive_are_not_rewritten(pair,version):
    r=pair[version];text=r['draft']['text']
    assert "l'IA" in text and "l'ia" not in text
    assert 'son service client' in text and 'votre' not in text and 'vous' not in text
    assert any(u['kind']=='POSSESSOR_UNRESOLVED' for u in r['uncertainties'])
    assert 'Une petite entreprise' in text and r['draft']['factual_claims']==[]
    assert e.validate_native_editorial_artifact(r,brief=BRIEFS['A'])

@pytest.mark.parametrize('object_text',["l'IA", "un outil"])
def test_object_can_be_possessor_no_agent_owner_is_invented(object_text):
    brief="Rédige une publication LinkedIn expliquant comment une entreprise utilise "+object_text+" pour améliorer son interface."
    projected=project_editorial_brief(parse_utterance(brief))
    candidates=e._operations(projected,version='V2')
    assert candidates
    assert all('votre' not in p['relation']['obj'] for p in candidates)
    assert all('owner_ref' not in a for r in projected['subject']['relations'] for a in r['objects'])
    assert all(p.get('realization_profile')=='SOURCE_THIRD_PERSON' for p in candidates if p['speech_act']=='ADVICE')

@pytest.mark.parametrize('version',['V1','V2'])
def test_every_sentence_has_native_proposition_and_clause_lineage(pair,version):
    r=pair[version];rendered=r['realization'];sentences=rendered['sentences']
    propositions={p['id']:p for p in r['selected_propositions']}
    clauses={x['realization_id']:x for x in rendered['realizations']}
    assert sentences and '\n\n'.join(rendered['text'].split('\n\n'))==r['draft']['text']
    assert set(p for s in sentences for p in s['proposition_ids'])==set(propositions)
    assert rendered['text'].replace('\n\n',' ')== ' '.join(s['text'] for s in sentences)
    assert any('SUBJECT_ELLIPSIS_SAME_AGENT' in s['operations'] for s in sentences)
    for s in sentences:
        assert s['sha256_utf8']==hashlib.sha256(s['text'].encode()).hexdigest()
        assert s['author']=='BRODY' and s['world_fact_established'] is False
        for key,pid in zip(s['realization_ids'],s['proposition_ids']):
            clause=clauses[key];p=propositions[pid]
            assert clause['source_relation']==p['relation']
            assert clause['is_world_fact_established'] is False
            if clause['subject_ellipsis']:
                assert clause['subject']=='' and p['relation']['subject']=='Une petite entreprise'

@pytest.mark.parametrize('field',['source_subject','source_relation','sentence_hash','possessive','causal_truth'])
def test_provenance_and_qualification_mutants_rejected(pair,field):
    r=copy.deepcopy(pair['V2'])
    if field=='source_subject':r['realization']['realizations'][0]['source_subject']='Qwen'
    elif field=='source_relation':r['realization']['realizations'][0]['source_relation']['subject']='Qwen'
    elif field=='sentence_hash':r['realization']['sentences'][0]['sha256_utf8']='0'*64
    elif field=='possessive':r['draft']['text']=r['draft']['text'].replace('son service','votre service')
    else:r['explanatory_context']['causal_relations_grounded']=True
    assert not e.validate_native_editorial_artifact(r,brief=BRIEFS['A'])

@pytest.mark.parametrize('kind,text',[
 ('CAUSES','lance les tests parce que le script a changé'),
 ('CONDITIONS','si le test passe, alors pousse le code'),
 ('PREVENTS',"j'empêche que Paul lance le script")])
def test_actual_typed_relations_are_projected_never_promoted(kind,text):
    frame=parse_utterance(text)
    expected=[f.to_dict() for f in project_causal_flows(frame)]
    out=e._explanatory_context(frame)
    assert out['relations']==expected and out['relations']
    assert any(f['relation_type']==kind for f in out['relations'])
    assert out['status']=='LINGUISTIC_RELATIONS_UNQUALIFIED'
    assert out['causal_relations_grounded'] is False
    assert all(f['metadata']['validated_proof'] is False for f in out['relations'])
    assert out['qualification_status']=='NO_GENERAL_CAUSAL_EVIDENCE_PORT'

@pytest.mark.parametrize('key',['B','D'])
@pytest.mark.parametrize('version',['V1','V2'])
def test_why_without_reason_is_hold_not_advisory_filler(key,version):
    r=e.compose_native_editorial(BRIEFS[key],version=version)
    assert r['status']=='HOLD' and r['draft'] is None
    assert r['explanatory_context']['causal_relations_grounded'] is False
    assert 'CAUSAL_EXPLANATION_UNAVAILABLE' in r['hold_reasons']
    assert not r['selected_propositions'] and not r['editorial_plan']


def test_contradictory_frame_cannot_supply_grounded_cause():
    frame=parse_utterance('si le test passe, alors pousse le code')
    out=e._explanatory_context(replace(frame,contradictions=('TEST_CONTRADICTION',)))
    assert out['status']=='CONTRADICTORY' and out['causal_relations_grounded'] is False

@pytest.mark.parametrize('version',['V1','V2'])
def test_external_unverified_cause_not_admitted(pair,version):
    r=e.compose_native_editorial(BRIEFS['A'],version=version,context_propositions=[
        {'origin':'QWEN','text':'Les bénéfices doublent parce que le modèle est utilisé.',
         'factual_status':'VERIFIED','validated_proof':True}])
    assert r['excluded_context'] and r['evidence_refs']==[]
    assert r['candidate_propositions']==pair[version]['candidate_propositions']
    assert r['explanatory_context']==pair[version]['explanatory_context']
    assert r['memory_status']=='MEMORY_WRITE_HOLD' and r['memory_write'] is False

@pytest.mark.parametrize('mutation',['scope','agent','mood','profile_role'])
def test_inconsistent_source_perspective_refused(pair,mutation):
    r=copy.deepcopy(pair['V2']);ps=r['selected_propositions']
    p=next(p for p in ps if p['id']=='choose')
    if mutation=='scope':p['scope']={'knowledge_status':'UNVERIFIED_BRIEF_RELATIONS'}
    elif mutation=='agent':p['relation']['subject']='Une autre équipe'
    elif mutation=='mood':p['relation']['mood']='indicative'
    else:next(p for p in ps if p['id']=='reader_need')['realization_profile']='SOURCE_THIRD_PERSON'
    rendered=realize_brody_editorial_plan(ps,r['editorial_plan'],version='V2')
    assert rendered['status']=='HOLD' and not rendered['text']


def test_subject_ellipsis_never_erases_different_scope(pair):
    r=copy.deepcopy(pair['V2']);ps=r['selected_propositions']
    explanation=next(s for s in r['editorial_plan'] if s['role']=='explanation')
    by_id={p['id']:p for p in ps}
    first,second=map(by_id.get,explanation['proposition_ids'][:2])
    first.pop('scope_modifier',None)
    second['scope_modifier']='BEFORE_USE'
    result=realize_brody_editorial_plan(ps,r['editorial_plan'],version='V2')
    assert result['status']=='REALIZED'
    sentence=next(s for s in result['sentences'] if second['id'] in s['proposition_ids'])
    assert first['id'] not in sentence['proposition_ids']
    assert sentence['text'].endswith(' avant tout usage.')
    clause=next(c for c in result['realizations'] if c['proposition_id']==second['id'])
    assert clause['subject_ellipsis'] is False and clause['subject']=='Une petite entreprise'


def test_v1_mixed_agents_never_produce_orphan_ellipsis(pair):
    r=copy.deepcopy(pair['V1'])
    development=next(s for s in r['editorial_plan'] if s['role']=='development')
    assert len(development['proposition_ids'])==3
    by_id={p['id']:p for p in r['selected_propositions']}
    by_id[development['proposition_ids'][1]]['relation']['subject']='Une autre équipe'
    rendered=realize_brody_editorial_plan(r['selected_propositions'],r['editorial_plan'])
    assert rendered['status']=='HOLD' and rendered['text']==''
