from copy import deepcopy
import pytest
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.meaning_modifiers import project_meaning_modifiers

def project(raw):return project_meaning_modifiers(parse_utterance(raw))
def has(r,kind):return any(o['expressed_relation']==kind for o in r['operators'])

@pytest.mark.parametrize('raw',["Elle n'est pas obligée de revenir.","Vous n'étiez pas obligés de répondre."])
def test_inflected_copular_state_is_not_a_prohibition(raw):
 r=project(raw)
 assert has(r,'ABSENCE_OF_OBLIGATION') and not has(r,'PROHIBITION')
 assert all(o['verified_fact'] is False for o in r['operators'])

@pytest.mark.parametrize('raw',['Il sera nécessaire de vérifier le dossier.','Il est nécessaire de ne pas publier.'])
def test_necessity_scope_and_content_negation_remain_distinct(raw):
 r=project(raw)
 assert has(r,'NECESSITY') and not has(r,'ABSENCE_OF_NECESSITY')
 o=next(o for o in r['operators'] if o['expressed_relation']=='NECESSITY')
 assert o['scope']['unit_refs'] and o['scope']['status']=='NATIVE_BOUND'

def test_negative_necessity_is_not_obligation_or_prohibition():
 r=project("Il n'est pas nécessaire de partir.")
 assert has(r,'ABSENCE_OF_NECESSITY')
 assert not has(r,'PROHIBITION') and not has(r,'OBLIGATION')

@pytest.mark.parametrize('raw',["Tu n'es pas fatigué de partir.",'Paul a obligé Nadia à partir.'])
def test_no_deontic_state_from_arbitrary_participle_or_action(raw):
 r=project(raw)
 assert not has(r,'ABSENCE_OF_OBLIGATION') and not has(r,'NECESSITY')

@pytest.mark.parametrize('raw',['Quoique Paul soit fatigué, Nadia continue.','Bien que Nadia soit fatiguée, Paul travaille.'])
def test_concessive_family_keeps_source_and_host_distinct(raw):
 r=project(raw);ops=[o for o in r['operators'] if o['expressed_relation']=='CONCESSION']
 assert ops and all(o['scope']['status']=='NATIVE_BOUND' for o in ops)
 assert not any(o['kind']=='CONDITION' for o in ops)
 assert all(set(o['source_refs']).isdisjoint(o['target_refs']) for o in ops)
 assert all(o['validated_causal_proof'] is False for o in ops)

@pytest.mark.parametrize('raw',['Nadia continue bien que Paul soit fatigué.','Je sais bien que Paul arrive.'])
def test_postposed_adverb_complement_ambiguity_is_not_forced(raw):
 r=project(raw)
 assert not any(o['expressed_relation']=='CONCESSION' and o['scope']['status']=='NATIVE_BOUND' for o in r['operators'])
 assert any(o['expressed_relation']=='CONNECTIVE_SCOPE_OPEN' and o['alternatives'] for o in r['operators'])

@pytest.mark.parametrize('raw,verb',[
 ('Si Paul est arrivé, Marie partira.','PARTIR'),
 ('Paul arrive, Rose prépare le dossier.','PREPARE'),
])
def test_comma_boundary_qualifies_any_attested_nominal_before_finite(raw,verb):
 f=parse_utterance(raw)
 assert all(u.predicate not in {'MARIER','ROSER'} for u in f.units)
 assert any(u.predicate==verb for u in f.units)

@pytest.mark.parametrize('raw',['Paul marie Nadia.','Marie porte le dossier.'])
def test_real_verb_and_ambiguous_nominal_successor_are_preserved(raw):
 f=parse_utterance(raw)
 if raw.startswith('Paul'):assert any(u.predicate=='MARIER' for u in f.units)
 else:assert any(a.startswith('subject_unresolved:bare_nominal_or_verbal:') for a in f.ambiguities)

def test_projection_preserves_native_snapshots_and_sovereign_limits():
 f=parse_utterance("Tu n'es pas obligé de partir.");before=deepcopy(f)
 r=project_meaning_modifiers(f)
 assert f==before and r['native_closure']==before.closure
 assert not r['boundary']['execution_authorized'] and not r['boundary']['memory_write']
 assert not r['boundary']['publication_permitted']


def test_concessive_binding_does_not_cross_quote_level():
 r=project('« Bien que Paul soit fatigué, » Nadia continue.')
 bindings=r['native_relation_bindings']
 assert bindings
 for o in r['operators']:
  if o['expressed_relation']=='CONCESSION':
   assert len(o['scope']['enunciation_refs'])>1 and o['scope']['status']=='OPEN'

def test_copular_question_is_not_absence_asserted_as_fact():
 r=project("Tu n'es pas obligé de partir ?")
 o=next(o for o in r['operators'] if o['expressed_relation']=='ABSENCE_OF_OBLIGATION')
 assert o['assertion_status']=='INTERROGATED'
 target=o['scope']['unit_refs'][0]
 assert next(c for c in r['contents'] if c['unit_ref']==target)['assertion_status']=='INTERROGATED'
 assert not o['verified_fact']
