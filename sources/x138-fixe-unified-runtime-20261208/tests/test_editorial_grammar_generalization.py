"""Grammar controls independent of editorial composition."""
from unittest.mock import patch
import pytest
from app.semantic.lattice import french_grammar as g

C="Rédige une publication LinkedIn expliquant Présenter Obsidia comme une architecture qui sépare les décisions, les preuves et les actions, sans prétendre que ses capacités expérimentales sont déjà toutes opérationnelles."

def test_coordinated_nominal_actions_no_longer_acter():
    f=g.parse_utterance(C)
    assert not any(u.lemma=='acter' for u in f.units)
    separate=next(u for u in f.units if u.lemma=='séparer')
    assert [a.head for a in separate.objects]==['décisions','preuves','actions']

@pytest.mark.parametrize('text,lemma',[('Paul les lance.','lancer'),('nous les actions','acter')])
def test_true_clitic_verb_retained(text,lemma):
    assert any(u.lemma==lemma for u in g.parse_utterance(text).units)

def test_comme_nominal_complement_preserved_not_certified():
    f=g.parse_utterance(C)
    u=next(u for u in f.units if u.lemma=='présenter')
    assert [a.head for a in u.objects]==['obsidia']
    oblique=next(b for b in f.oblique_arguments if b.marker=='comme')
    assert oblique.argument.head=='architecture' and oblique.unit==u.id
    assert oblique.role=='UNRESOLVED'
    assert not any('unattached_nominal' in m for m in f.missing)
    assert any(x.startswith('UNRESOLVED_OBLIQUE:') for x in g.project_editorial_brief(f)['unknowns'])

def test_unrepresented_copula_is_not_promoted_or_deleted():
    f=g.parse_utterance(C)
    assert any('embedded_under=' in m for m in f.missing)
    forbid=next(u for u in f.units if u.lemma=='prétendre')
    assert forbid.polarity=='negative' and forbid.pragmatic=='FORBIDDEN'
    assert not any(u.predicate=='BE_PRESENT' for u in f.units)
    assert not g.project_editorial_brief(f)['supported']

def test_no_corpus_means_no_nominal_certification():
    toks,_,_=g._tokenize('les décisions, les preuves et les actions')
    target=next(t for t in toks if t.low=='actions')
    # Refill ambiguous analyses from the canonical lexicon; never fabricate noun evidence.
    from app.semantic.lattice.lexicon import lookup
    target.analyses=lookup('actions')[0]
    before=list(target.analyses)
    with patch('app.semantic.lattice.lexical_corpus.lookup_surface_form',return_value=[]):
        proof=g._disambiguate_nominal_context(toks)
    assert target.analyses==before
    assert 'corpus_coordinated_nominal:actions' not in proof

@pytest.mark.parametrize('text',["Une architecture qui sépare les décisions et les preuves.","sans prétendre que ses capacités sont totalement Zorblax."])
def test_other_unresolved_content_remains_explicit(text):
    assert g.parse_utterance(text).missing


def test_native_question_reuses_elision():
    from app.semantic.lattice.native_realization import realize_semantic_relation
    r=realize_semantic_relation('un premier essai','pouvoir','aider à construire une technologie',mood='interrogative')
    assert r['text'].startswith("Est-ce qu'un")
    assert not r['has_linguistic_limitations']
