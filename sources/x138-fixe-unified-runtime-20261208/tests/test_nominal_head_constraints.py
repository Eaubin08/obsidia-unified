"""Nominal construction evidence is grammar, never conceptual resolution."""
import pytest
from app.semantic.lattice.french_grammar import parse_utterance

def nominal(frame,raw):
    return next(g for g in frame.structural_analysis['groups'] if g['kind']=='NP' and g['raw']==raw)

@pytest.mark.parametrize('text,raw,head,adjectives',[
 ('Le grand chien noir regarde la maison.','Le grand chien noir','chien',{'grand','noir'}),
 ('Le vieux jardinier prépare une lettre.','Le vieux jardinier','jardinier',{'vieux'}),
 ('Un petit chat blanc attend une réponse.','Un petit chat blanc','chat',{'petit','blanc'}),
 ('Le livre rouge arrive.','Le livre rouge','livre',{'rouge'}),
 ('La petite machine prépare une réponse.','La petite machine','machine',{'petite'}),
])
def test_definition_categories_constrain_whole_np(text,raw,head,adjectives):
    frame=parse_utterance(text);s=frame.structural_analysis;g=nominal(frame,raw)
    assert g['head']==head
    ids={a['id']:a for a in s['groups']}
    actual={ids[c]['head'] for c in g['children'] if ids[c]['kind']=='ADJP'}
    assert adjectives<=actual
    assert g['head_selection']['rule']=='DETERMINER_ADJECTIVES_NOUN_ADJECTIVES'
    assert g['head_selection']['evidence_refs']
    assert g['head_selection']['semantic_resolution'] is False
    assert g['head_selection']['morphological_alternatives_preserved'] is True
    assert g['head_candidates']
    assert s['boundary']['memory_write'] is False and s['boundary']['verified_fact'] is False

def test_unknown_nominal_slot_keeps_unknown_lexeme_and_meaning():
    f=parse_utterance('Une grande vélune noire traverse le maridon.')
    g=nominal(f,'Une grande vélune noire')
    assert g['head']=='vélune'
    assert g['status']=='SYNTACTIC_SLOT_ONLY'
    token=next(t for t in f.structural_analysis['tokens'] if t['id']==g['head_token_ref'])
    assert token['lexical_status']=='UNATTESTED' and token['semantic_status']=='UNKNOWN'
    assert token['selected_nature']=='UNKNOWN'

def test_single_substantivized_adjective_is_not_erased():
    f=parse_utterance('Le rouge attire le client.')
    assert nominal(f,'Le rouge')['head']=='rouge'

def test_lexicographic_noun_and_adjective_competitors_remain_open():
    f=parse_utterance('Le blanc rouge arrive.')
    g=nominal(f,'Le blanc rouge')
    assert g['head']=='UNKNOWN'
    assert len(g['head_candidates'])>=2
    assert g['status']=='UNRESOLVED'

def test_coordinated_np_keeps_separate_member_heads():
    f=parse_utterance('Le grand chien et le petit chat préparent une réponse.')
    s=f.structural_analysis
    collective=next(g for g in s['groups'] if g.get('coordination_ref') and g['function']=='SUBJECT')
    members=[g for g in s['groups'] if g['id'] in collective['member_refs']]
    assert {g['head'] for g in members}=={'chien','chat'}
    assert len(members)==2 and collective['head']=='COORDINATED'

@pytest.mark.parametrize('mode',['absent','non_definition','truncated'])
def test_missing_or_incomplete_definition_evidence_cannot_select(mode,monkeypatch):
    from periphery.language import lexical_corpus as corpus
    from dataclasses import replace
    original=corpus.get_senses_and_synonyms
    def changed(lemma,lang='fr'):
        senses=original(lemma,lang)
        if mode=='absent':return ()
        if mode=='non_definition':return tuple(replace(s,kind='synonym_group') for s in senses)
        return tuple(senses[:1])*20
    monkeypatch.setattr(corpus,'get_senses_and_synonyms',changed)
    g=nominal(parse_utterance('Le grand chien noir regarde la maison.'),'Le grand chien noir')
    assert g['head']=='UNKNOWN' and g['status']=='UNRESOLVED'

def test_incompatible_agreement_is_not_a_successful_construction():
    f=parse_utterance('Le grande chien noire regarde la maison.')
    g=next(g for g in f.structural_analysis['groups'] if g['function']=='SUBJECT')
    assert not g.get('head_selection')
    assert g['head']=='UNKNOWN' or any(a['status']=='INCOMPATIBLE' for a in f.structural_analysis['agreements'])


def test_neutral_de_does_not_impose_singular_on_plural_np():
    f=parse_utterance('Il prépare de grandes machines noires.')
    g=nominal(f,'de grandes machines noires')
    assert g['head']=='machines'
    assert not any(a['kind']=='DETERMINER_NOUN' and a.get('dependent')==g['head_token_ref']
                   and a['status']=='INCOMPATIBLE' for a in f.structural_analysis['agreements'])


def test_definition_of_another_lemma_is_not_category_evidence(monkeypatch):
    from periphery.language import lexical_corpus as corpus
    from dataclasses import replace
    original=corpus.get_senses_and_synonyms
    monkeypatch.setattr(corpus,'get_senses_and_synonyms',lambda lemma,lang='fr':
        tuple(replace(s,lemma='unrelated-lemma') for s in original(lemma,lang)))
    g=nominal(parse_utterance('Le grand chien noir regarde la maison.'),'Le grand chien noir')
    assert g['head']=='UNKNOWN' and not g.get('head_selection')


def test_category_evidence_and_agreement_must_share_the_same_lemma(monkeypatch):
    from app.semantic.lattice import lexical_corpus as corpus
    from dataclasses import replace
    original=corpus.lookup_surface_form
    def changed(form,lang=None):
        rows=original(form,lang)
        if form!='chien':return rows
        nouns=[r for r in rows if r.pos in {'noun','NOM','nom'}]
        assert nouns
        return tuple(r for r in rows if r not in nouns)+(replace(nouns[0],lemma='unattested-qx',number='sg'),
                                                        replace(nouns[0],lemma='chien',number='pl'))
    monkeypatch.setattr(corpus,'lookup_surface_form',changed)
    g=nominal(parse_utterance('Le grand chien noir regarde la maison.'),'Le grand chien noir')
    assert g['head']=='UNKNOWN' and not g.get('head_selection')
