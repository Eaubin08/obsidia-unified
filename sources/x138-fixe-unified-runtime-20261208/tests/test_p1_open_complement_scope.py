"""A lexical entry is not an admitted complement-governance contract."""
import pytest
from app.semantic.lattice.french_grammar import parse_utterance


@pytest.mark.parametrize('text,governor',[
    ('Paul aime lancer P.','aimer'),
    ("Paul n'aime pas lancer P.",'aimer'),
    ('Paul adore exécuter le test.','adorer'),
    ('Je déteste lancer P.','détester'),
    ('Tu préfères lancer P ?','préférer'),
    ('Paul apprécie préparer le dossier.','apprécier'),
    ('Paul aime lancer P et ne pas exécuter Q.','aimer'),
])
def test_known_lexeme_never_licenses_an_unsupported_bare_infinitive_as_a_request(text,governor):
    frame=parse_utterance(text)
    host=next(u for u in frame.units if u.lemma==governor)
    contents=[u for u in frame.units if u.lemma in {'lancer','exécuter','préparer'}]
    assert contents
    for item in contents:
        assert item.pragmatic=='EMBEDDED'
        assert item.embedded_under==host.id
        assert 'infinitive_under_unrecognized_governor:'+item.id in frame.ambiguities
    assert not frame.closure
    assert frame.constraints==()


@pytest.mark.parametrize('text',[
    'Paul ne veut plus lancer P et exécuter Q.',
    'Paul ne veut plus lancer P mais exécuter Q.',
    'Je ne veux plus préparer le dossier et exécuter Q.',
])
def test_written_negative_modifier_does_not_become_a_lexical_verb_in_a_modal_chain(text):
    frame=parse_utterance(text)
    assert all(u.lemma!='plaire' for u in frame.units)
    host=next(u for u in frame.units if u.lemma in {'lancer','préparer'})
    assert host.modality=='DESIRE' and host.polarity=='negative'
    assert any(u.lemma=='exécuter' and u.pragmatic=='EMBEDDED' and u.embedded_under==host.id for u in frame.units)
    assert not frame.closure


@pytest.mark.parametrize('text,predicate,pragmatic',[
    ('Paul veut lancer P.','lancer','ASSERTED'),
    ('Il faut lancer P.','lancer','REQUESTED'),
    ('Lance P et exécute Q.','lancer','REQUESTED'),
    ('N’oublie pas de lancer P.','lancer','REQUESTED'),
])
def test_existing_admitted_modal_and_directive_constructions_are_preserved(text,predicate,pragmatic):
    frame=parse_utterance(text)
    assert next(u for u in frame.units if u.lemma==predicate).pragmatic==pragmatic


def test_actual_plaire_verb_outside_the_skipped_modal_slot_is_preserved():
    frame=parse_utterance('Paul plaît au client.')
    assert any(u.lemma=='plaire' for u in frame.units)
