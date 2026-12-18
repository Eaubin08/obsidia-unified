from copy import deepcopy
from dataclasses import replace
import importlib
import pytest
from app.semantic.lattice.french_grammar import parse_utterance

def api():return importlib.import_module('app.semantic.lattice.meaning_modifiers')
def out(text,**kw):return api().project_meaning_modifiers(parse_utterance(text),**kw)
def ops(x,kind):return [r for r in x['operators'] if r['kind']==kind]
def has_relation(x,kind):return any(r['expressed_relation']==kind for r in x['operators'])

@pytest.mark.parametrize('text,relation',[('Tu dois partir.','OBLIGATION'),('Tu ne dois pas partir.','PROHIBITION'),("Il n'est pas obligatoire de lancer P.",'ABSENCE_OF_OBLIGATION')])
def test_deontic_relations_are_not_collapsed(text,relation):
 r=out(text)
 assert has_relation(r,relation)
 assert r['boundary']['execution_authorized'] is False
 if relation=='ABSENCE_OF_OBLIGATION':assert not has_relation(r,'PROHIBITION')

def test_positive_modal_is_never_mislabeled_as_negated():
 r=out('Paul peut partir.')
 assert all(b['negation_scope']=='NONE' for b in r['native_operator_bindings'])
 assert not ops(r,'NEGATION')

@pytest.mark.parametrize('text,scope',[('Paul ne peut pas partir.','MODAL_OPERATOR'),('Paul peut ne pas partir.','CONTENT')])
def test_modal_negation_order_uses_native_draft_scope(text,scope):
 r=out(text);negative=ops(r,'NEGATION')
 assert negative and any(o['scope']['kind']==scope for o in negative)
 assert all(o['source_rule']=='existing_modal_draft_scope' for o in negative)

def test_negative_question_is_not_a_prohibition():
 r=out('Ne peux-tu pas lancer P ?')
 assert ops(r,'QUESTION') and not has_relation(r,'PROHIBITION')
 assert any(c['native_requested_content_positive'] for c in r['contents'])
 assert all(c['world_fact_established'] is False for c in r['contents'])

@pytest.mark.parametrize('text',['Paul arrive-t-il ?','Est-ce que Paul arrive ?','Qui arrive ?','Pourquoi Paul part-il ?'])
def test_questions_have_content_scope_but_no_answer_or_fact(text):
 r=out(text);q=ops(r,'QUESTION')
 assert q and all(o['scope']['unit_refs'] for o in q)
 assert all(c['assertion_status']=='INTERROGATED' for c in r['contents'])
 assert not r['inferred_answers']

def test_wh_subject_target_is_only_selected_from_native_function():
 r=out('Qui arrive ?')
 assert any(t['function']=='SUBJECT' for q in ops(r,'QUESTION') for t in q['question_targets'])

@pytest.mark.parametrize('text',['Paul peut partir.','Paul ne peut pas partir.'])
def test_ability_and_permission_alternatives_are_preserved(text):
 r=out(text);modal=ops(r,'MODALITY')
 assert modal and any(len(o['alternatives'])>=2 for o in modal)
 assert not r['boundary']['permission_granted']

def test_permission_context_is_not_system_authorization():
 r=out('Paul a le droit de partir.')
 assert has_relation(r,'PERMISSION_CONTEXT')
 assert not r['boundary']['permission_granted']

@pytest.mark.parametrize('text',['Si Paul arrive, Nadia partira.','Si Paul arrivait, Nadia partirait.','Si Paul était arrivé, Nadia serait partie.'])
def test_conditions_preserve_endpoints_tenses_and_no_world_fact(text):
 f=parse_utterance(text);r=api().project_meaning_modifiers(f)
 c=ops(r,'CONDITION');assert c
 expected=next(x for x in f.relations if x.kind=='CONDITIONS')
 assert c[0]['source_ref']==expected.source and c[0]['target_ref']==expected.target
 assert c[0]['scope']['unit_refs']
 assert all(x['world_fact_established'] is False for x in r['contents'])
 assert all(x['validated_causal_proof'] is False for x in r['operators'])

def test_subjunctive_is_morphology_not_an_observed_event():
 r=out('Il faut que Paul parte.')
 mood=next(c['morphology'] for c in r['contents'] if c['native']['predicate']=='PARTIR')
 assert 'subjunctive' in mood['mood_candidates']
 assert not r['boundary']['verified_fact']

def test_unresolved_desire_governance_stays_visible():
 r=out('Je souhaite que Marie réussisse.')
 assert any('unresolved_complement_governance' in str(x) for x in r['uncertainties'])
 assert all(c['world_fact_established'] is False for c in r['contents'])

@pytest.mark.parametrize('text,kind',[
 ('Paul part parce que Nadia arrive.','EXPRESSED_CAUSE'),
 ('Paul part donc Nadia reste.','EXPRESSED_CONSEQUENCE'),
 ('Paul part pour que Nadia puisse travailler.','PURPOSE'),
 ('Paul part mais Nadia reste.','OPPOSITION'),
 ('Paul part puis Nadia arrive.','TEMPORAL_PRECEDENCE'),
])
def test_native_relations_are_not_flattened_into_a_single_type(text,kind):
 r=out(text);assert has_relation(r,kind)
 assert all(o['validated_causal_proof'] is False for o in r['operators'])
 if kind=='TEMPORAL_PRECEDENCE':assert not has_relation(r,'EXPRESSED_CAUSE')

def test_quoted_injunction_is_not_an_order_to_brody():
 r=out('Paul dit : « Ferme la porte. »')
 q=[c for c in r['contents'] if c['native']['predicate']=='FERMER']
 assert q and all(c['enunciation_refs'][0].startswith('quote:') for c in q)
 assert all(c['system_order'] is False for c in q)
 assert ops(r,'INJUNCTION')

def test_constituent_negation_does_not_negate_an_invented_event():
 r=out('à Nadia, pas à Paul')
 assert any(o['kind']=='CONSTITUENT_NEGATION' for o in r['operators'])
 assert not r['contents']

def test_exclamative_surface_is_not_an_invented_copular_assertion():
 r=out('Comme cette porte est lourde !')
 assert ops(r,'EXCLAMATION_MARKER') and not r['contents']
 assert r['status']=='PARTIAL'

def test_snapshot_and_all_previous_authority_decisions_are_unchanged():
 f=parse_utterance('Tu ne dois pas partir.');old=deepcopy(f)
 api().project_meaning_modifiers(f)
 assert f==old and f.closure==old.closure
 assert f.constraints==old.constraints

@pytest.mark.parametrize('field,value',[('memory_write',True),('decision_authority','OTHER')])
def test_conflicting_native_authority_is_rejected(field,value):
 f=parse_utterance('Paul arrive.');sa=deepcopy(f.structural_analysis);sa['boundary'][field]=value
 with pytest.raises(ValueError):api().project_meaning_modifiers(replace(f,structural_analysis=sa))

def test_p4_projection_from_another_frame_is_refused():
 from app.semantic.lattice.structural_deciphering import decipher_frame
 with pytest.raises(ValueError):out('Paul arrive.',deciphering=decipher_frame(parse_utterance('Nadia arrive.')))
