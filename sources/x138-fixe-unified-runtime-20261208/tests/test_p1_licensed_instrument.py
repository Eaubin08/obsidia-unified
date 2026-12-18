"""Existing licensed instrumental construction; no forced SOURCE reading."""
import pytest
from app.semantic.lattice.french_grammar import parse_utterance


@pytest.mark.parametrize('text,object_text',[
    ('Explique Obsidia en utilisant ta mémoire.','ta mémoire'),
    ('Prépare le dossier en utilisant le clavier.','le clavier'),
    ('Explique-moi Obsidia en utilisant ta mémoire.','ta mémoire'),
])
def test_licensed_instrument_belongs_to_its_written_host_not_to_an_invented_subject(text,object_text):
    frame=parse_utterance(text)
    instruments=[o for o in frame.oblique_arguments if o.role=='INSTRUMENT' and o.marker=='en utilisant']
    assert len(instruments)==1
    assert instruments[0].argument.text==object_text
    host=next(u for u in frame.units if u.id==instruments[0].unit)
    assert host.lemma in {'expliquer','préparer'}
    assert all(u.lemma!='utiliser' for u in frame.units)
    assert text[slice(*instruments[0].span)].casefold().endswith(object_text)
    assert frame.structural_analysis['boundary']['memory_write'] is False


def test_actual_utiliser_predicate_outside_licensed_marker_is_preserved():
    frame=parse_utterance('Paul utilise le clavier.')
    assert any(u.lemma=='utiliser' and u.subject=='paul' for u in frame.units)


def test_actual_partir_predicate_is_not_a_source_marker_by_word_identity():
    frame=parse_utterance('Paul doit partir demain.')
    assert any(u.lemma=='partir' and u.subject=='paul' for u in frame.units)


def test_ambiguous_infinitive_after_help_is_not_forced_to_documentary_source():
    frame=parse_utterance("J'aide Paul à partir de Paris.")
    assert any(u.lemma=='partir' for u in frame.units)
    assert not any(o.role=='SOURCE' for o in frame.oblique_arguments)
    assert frame.structural_analysis['boundary']['semantic_resolution'] is False
