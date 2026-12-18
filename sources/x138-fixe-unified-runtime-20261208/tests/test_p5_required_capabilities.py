"""Required contract capabilities: remain FAIL if native inputs cannot justify them."""
from app.semantic.lattice.french_grammar import parse_utterance
from app.semantic.lattice.meaning_modifiers import project_meaning_modifiers

def test_required_passive_absence_of_obligation():
 r=project_meaning_modifiers(parse_utterance("Tu n'es pas obligé de partir."))
 assert any(o['expressed_relation']=='ABSENCE_OF_OBLIGATION' for o in r['operators'])
 assert not any(o['expressed_relation']=='PROHIBITION' for o in r['operators'])

def test_required_necessity_has_justified_content_scope():
 r=project_meaning_modifiers(parse_utterance('Il est nécessaire de lancer P.'))
 assert any(o['expressed_relation']=='NECESSITY' and o['scope']['status']=='NATIVE_BOUND' for o in r['operators'])

def test_required_concession_is_distinct_from_opposition():
 r=project_meaning_modifiers(parse_utterance('Bien que Paul soit fatigué, il continue.'))
 assert any(o['expressed_relation']=='CONCESSION' and o['scope']['status']=='NATIVE_BOUND' for o in r['operators'])

def test_required_condition_targets_the_expressed_departure():
 f=parse_utterance('Si Paul arrive, Marie partira.');r=project_meaning_modifiers(f)
 by_id={u.id:u for u in f.units}
 assert any(o['kind']=='CONDITION' and by_id[o['target_ref']].predicate=='PARTIR' for o in r['operators'])
